"""Um agente especialista como tarefa A2A.

Pergunta comum: responde com as fontes e conclui. Pedido sensível: fica em andamento até chegar a decisão
de uma pessoa. O agente nunca grava aprovações; quem confere é o servidor MCP.
"""

import asyncio
import logging
import uuid

import httpx2
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import a2a_pb2 as pb
from google.protobuf.json_format import MessageToDict, ParseDict
from google.protobuf.struct_pb2 import Value
from mcp.client import Client
from mcp.client.streamable_http import streamable_http_client

from src.a2a_agentes.cards import Agente
from src.agents.graph import ASSUNTOS, ERRO, SEM_ORIENTACAO
from src.agents.sensivel import detectar_por_termos
from src.llm import detalhe
from src.rag.acesso import validar_perfil
from src.rag.chain import ConsultaRAG

log = logging.getLogger("bytebank.a2a")

CABECALHO_TITULAR = "x-bytebank-titular-token"
LIMITE_MENSAGEM = 1000
EM_ANALISE = "Em análise humana. Nada foi aprovado."
NADA_EXECUTADO = "Nada foi executado. A solicitação continua em análise."
APROVADA = "Sua solicitação foi aprovada (simulação)."
RECUSADA = "Sua solicitação foi recusada."
FERRAMENTAS_POR_TIPO = {
    "aprovacao_credito": {"solicitar_cartao", "solicitar_credito", "criar_conta"},
    "contestacao_fraude": {"registrar_contestacao"},
}


def _texto(texto: str) -> pb.Part:
    return pb.Part(text=texto)


def _dados(dados: dict) -> pb.Part:
    return pb.Part(data=ParseDict(dados, Value()))


def _decisao(mensagem: pb.Message) -> dict | None:
    for parte in mensagem.parts:
        if parte.HasField("data"):
            dados = MessageToDict(parte.data)
            if isinstance(dados, dict) and dados.get("decisao") in ("aprovada", "recusada"):
                return dados
    return None


class Especialista(AgentExecutor):
    def __init__(self, agente: Agente, consulta: ConsultaRAG, mcp_url: str):
        self.agente = agente
        self.consulta = consulta
        self.mcp_url = mcp_url

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        tarefa = TaskUpdater(event_queue, context.task_id, context.context_id)
        if context.current_task:
            await self._decidir(context, tarefa)
        else:
            await self._atender(context, event_queue, tarefa)

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()

    async def _atender(self, context: RequestContext, fila: EventQueue, tarefa: TaskUpdater) -> None:
        mensagem = context.get_user_input().strip()
        pedido = MessageToDict(context.message.metadata)
        # O que o chamador diz só pode tornar o pedido mais sensível, nunca menos.
        tipo = pedido.get("acao_sensivel")
        if tipo not in ASSUNTOS:
            tipo = detectar_por_termos(mensagem)
        sensivel = tipo in ASSUNTOS
        inicial = pb.Task(
            id=context.task_id,
            context_id=context.context_id,
            status=pb.TaskStatus(state=pb.TASK_STATE_SUBMITTED),
            history=[context.message],
        )
        protocolo = f"dec-{uuid.uuid4().hex}"
        if sensivel:
            inicial.metadata.update({"tipo": tipo, "protocolo": protocolo})
        await fila.enqueue_event(inicial)

        if not mensagem or len(mensagem) > LIMITE_MENSAGEM:
            await tarefa.reject(tarefa.new_agent_message([_texto("Mensagem vazia ou longa demais.")]))
            return
        try:
            resultado = await asyncio.to_thread(
                self.consulta.consultar, mensagem, validar_perfil(pedido.get("perfil")), ASSUNTOS.get(tipo)
            )
        except Exception as erro:  # fail-closed: nenhuma resposta sem fonte
            log.error("etapa=especialista status=falha tipo=%s", type(erro).__name__)
            resultado, falha = None, detalhe(erro)

        if resultado is not None:
            await tarefa.add_artifact(
                [_texto(resultado.resposta), _dados({"fontes": resultado.source_documents})],
                name="orientacao" if sensivel else "resposta",
            )
        if sensivel:  # mesmo sem orientação, o pedido segue para uma pessoa
            partes = [_texto(EM_ANALISE), _dados({"protocolo": protocolo})]
            if resultado is None:
                partes += [_texto(SEM_ORIENTACAO), _dados({"erro": falha})]
            await tarefa.start_work(tarefa.new_agent_message(partes))
        elif resultado is None:
            await tarefa.failed(tarefa.new_agent_message([_texto(ERRO), _dados({"erro": falha})]))
        else:
            await tarefa.complete()

    async def _decidir(self, context: RequestContext, tarefa: TaskUpdater) -> None:
        guardado = MessageToDict(context.current_task.metadata)
        decisao = _decisao(context.message)
        protocolo = guardado.get("protocolo")

        async def continua(texto: str) -> None:
            partes = [_texto(texto), _dados({"protocolo": protocolo})]
            await tarefa.start_work(tarefa.new_agent_message(partes))

        if decisao is None or not protocolo or decisao.get("decisao_id") != protocolo:
            await continua(NADA_EXECUTADO)
            return
        if decisao["decisao"] == "recusada":
            await tarefa.reject(tarefa.new_agent_message([_texto(RECUSADA)]))
            return

        ferramenta = decisao.get("acao")
        if ferramenta is None:  # aprovação sem operação correspondente (ex.: aumento de limite)
            await tarefa.complete(tarefa.new_agent_message([_texto(APROVADA)]))
            return
        permitidas = self.agente.ferramentas & FERRAMENTAS_POR_TIPO.get(guardado.get("tipo"), set())
        token = context.call_context.state.get("headers", {}).get(CABECALHO_TITULAR)
        argumentos = decisao.get("argumentos")
        if ferramenta not in permitidas or not token or not isinstance(argumentos, dict):
            await continua(NADA_EXECUTADO)
            return
        pedido = await self._chamar_mcp(token, ferramenta, {**argumentos, "decisao_id": protocolo})
        if pedido is None:
            await continua(NADA_EXECUTADO)
            return
        await tarefa.add_artifact([_dados(pedido)], name="pedido")
        await tarefa.complete(tarefa.new_agent_message([_texto(APROVADA)]))

    async def _chamar_mcp(self, token: str, ferramenta: str, argumentos: dict) -> dict | None:
        try:
            async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}, timeout=30) as http:
                async with Client(streamable_http_client(self.mcp_url, http_client=http)) as mcp:
                    saida = await mcp.call_tool(ferramenta, argumentos)
        except Exception as erro:
            log.error("etapa=mcp status=falha tipo=%s", type(erro).__name__)
            return None
        return None if saida.is_error else saida.structured_content
