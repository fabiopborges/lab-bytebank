"""Supervisor: classifica, escolhe o agente pelo Agent Card, despacha por A2A e guarda a decisão humana."""

import hashlib
import hmac
import json
import logging
import math
import sqlite3
import threading
import uuid
from pathlib import Path

import httpx
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH

from src.a2a_agentes.cards import AGENTES
from src.a2a_agentes.executor import CABECALHO_TITULAR, FERRAMENTAS_POR_TIPO
from src.agents.graph import ERRO, ROTULO_ORIENTACAO, SEM_ORIENTACAO, SITUACOES, TEXTO_ANALISE, classificar
from src.bfa.pendencias import Pendencias
from src.llm import LLM, detalhe
from src.texto import normalizar
from src.servidor_mcp.banco import Banco

log = logging.getLogger("bytebank.bfa")

JA_DECIDIDO = "Protocolo inexistente ou já decidido."
AGUARDANDO = "Decisão registrada; o agente ainda não confirmou. Repita a decisão para tentar de novo."
JA_EXECUTADA = "A operação já tinha sido executada; não é possível recusar."
INVALIDA = "Operação ou parâmetro não permitido para este pedido. Nada foi decidido."
PARAMETROS = {  # cada ferramenta tem um único parâmetro
    "solicitar_cartao": "modalidade",
    "solicitar_credito": "valor",
    "registrar_contestacao": "transacao_id",
    "criar_conta": "tipo",
}


def segredo_do_webhook(token_a2a: str) -> str:
    """Estável entre reinícios, porque o agente guarda a configuração do aviso."""
    return hmac.new(token_a2a.encode(), b"webhook", hashlib.sha256).hexdigest()


class Supervisor:
    def __init__(
        self,
        llm: LLM,
        agentes: dict[str, str],  # nome -> URL base; o token só vai para estes endereços
        token_a2a: str,
        tokens_titular: dict[str, str],  # titular -> token do servidor MCP
        banco: Banco,
        pendencias: Pendencias,
        clientes: Path,
        webhook: str,
        espera_s: float = 120,
    ):
        if not token_a2a:
            raise ValueError("nenhum token configurado (BYTEBANK_A2A_TOKEN)")
        self.llm, self.agentes, self.tokens_titular = llm, agentes, tokens_titular
        self.espera_s = espera_s
        self.banco, self.pendencias, self.webhook = banco, pendencias, webhook
        self.clientes = json.loads(clientes.read_text(encoding="utf-8"))
        self.segredo_webhook = segredo_do_webhook(token_a2a)
        self._autorizacao = {"Authorization": f"Bearer {token_a2a}", "A2A-Version": "1.0"}
        self._catalogo: dict[str, dict] = {}
        self._falha = threading.local()  # última falha de A2A desta requisição, para a tela
        # Uma decisão por vez: aprovar e recusar juntos poderiam gravar a aprovação depois da revogação.
        self._trava_decisao = threading.Lock()

    # --- A2A ---
    def _agente_do_dominio(self, dominio: str) -> str | None:
        for nome, base in self.agentes.items():
            if nome not in self._catalogo:
                try:
                    resposta = httpx.get(base.rstrip("/") + AGENT_CARD_WELL_KNOWN_PATH, timeout=5)
                    self._catalogo[nome] = resposta.raise_for_status().json()
                except (httpx.HTTPError, ValueError):
                    log.warning("etapa=catalogo status=falha agente=%s", nome)
                    continue
            if any(dominio in s.get("tags", []) for s in self._catalogo[nome].get("skills", [])):
                return nome
        return None

    def _rpc(self, agente: str, metodo: str, parametros: dict, titular: str | None = None) -> dict | None:
        """Resultado do JSON-RPC, ou None em qualquer falha."""
        cabecalhos = dict(self._autorizacao)
        if titular:
            cabecalhos[CABECALHO_TITULAR] = self.tokens_titular[titular]
        corpo = {"jsonrpc": "2.0", "id": 1, "method": metodo, "params": parametros}
        try:
            resposta = httpx.post(self.agentes[agente], json=corpo, headers=cabecalhos, timeout=self.espera_s)
            return resposta.raise_for_status().json()["result"]
        except (httpx.HTTPError, KeyError, ValueError) as erro:
            self._falha.texto = f"A2A {metodo} em {agente}: {detalhe(erro)}"
            log.warning("etapa=a2a status=falha agente=%s metodo=%s", agente, metodo)
            return None

    def _enviar(self, agente, partes, titular=None, configuracao=None, **extra) -> dict | None:
        mensagem = {"messageId": uuid.uuid4().hex, "role": "ROLE_USER", "parts": partes, **extra}
        parametros = {"message": mensagem, **({"configuration": configuracao} if configuracao else {})}
        resultado = self._rpc(agente, "SendMessage", parametros, titular)
        return resultado.get("task") if resultado else None

    # --- atendimento ---
    def atender(self, mensagem: str, perfil: str, titular: str | None) -> dict:
        saida = classificar(self.llm, mensagem)
        intencao, tipo = saida["classificacao"], saida["acao_sensivel"]
        base = {"classificacao": intencao, "acao_sensivel": tipo, "fontes": [], "protocolo": None, "erro_tecnico": ""}
        if saida.get("erro"):
            return {**base, "texto_tela": ERRO, "erro_tecnico": saida.get("erro_tecnico", "")}
        sensivel = tipo != "nenhuma"
        # Só o agente de suporte registra contestação, mesmo quando o assunto é cartão.
        dominio = "suporte" if tipo == "contestacao_fraude" else intencao
        if tipo == "aprovacao_credito" and dominio == "suporte":
            dominio = _dominio_do_credito(mensagem)
        agente = self._agente_do_dominio(dominio)
        configuracao = None
        if sensivel:
            aviso = {"scheme": "Bearer", "credentials": self.segredo_webhook}
            configuracao = {"taskPushNotificationConfig": {"url": self.webhook, "authentication": aviso}}
        tarefa, self._falha.texto = None, ""
        if agente:
            metadata = {"perfil": perfil, "acao_sensivel": tipo}
            tarefa = self._enviar(agente, [{"text": mensagem}], configuracao=configuracao, metadata=metadata)

        texto, fontes = _artefatos(tarefa)
        if agente is None:
            base["erro_tecnico"] = f"Nenhum agente disponível para o domínio {dominio} (catálogo A2A)."
        else:
            base["erro_tecnico"] = _erro(tarefa) or self._falha.texto
        if not sensivel:
            concluida = tarefa and tarefa["status"]["state"] == "TASK_STATE_COMPLETED" and texto
            if concluida:
                return {**base, "texto_tela": texto, "fontes": fontes}
            falha = base["erro_tecnico"] or "O agente não concluiu a tarefa."
            return {**base, "texto_tela": ERRO, "erro_tecnico": falha}

        protocolo = _protocolo(tarefa)
        if protocolo is None:  # sem tarefa no agente, o pedido ainda chega a uma pessoa, sem execução
            protocolo, tarefa = f"dec-{uuid.uuid4().hex}", None
        self.pendencias.registrar(
            protocolo,
            tipo,
            mensagem,
            titular,
            agente or dominio,
            tarefa and tarefa["id"],
            tarefa and tarefa["contextId"],
        )
        tela = f"{TEXTO_ANALISE.format(protocolo=protocolo)}\n\n{ROTULO_ORIENTACAO}\n{texto or SEM_ORIENTACAO}"
        return {**base, "texto_tela": tela, "fontes": fontes, "protocolo": protocolo}

    # --- decisão humana ---
    def operacoes(self, item: dict) -> list[str]:
        if not item["tarefa_id"] or item["titular"] not in self.tokens_titular:
            return []
        agente = AGENTES.get(item["agente"])
        return sorted(agente.ferramentas & FERRAMENTAS_POR_TIPO.get(item["tipo"], set())) if agente else []

    def _argumentos(self, item: dict, acao: str, parametro: str) -> dict | None:
        """Confere antes de gravar a aprovação, para a decisão única não ficar presa a um erro."""
        if acao not in self.operacoes(item):
            return None
        valor: object = (parametro or "").strip()
        if acao == "solicitar_credito":
            try:
                valor = float(str(valor).replace(",", "."))
            except ValueError:
                return None
            if not (math.isfinite(valor) and valor > 0):
                return None
        elif acao == "registrar_contestacao":
            lancamentos = self.clientes.get(item["titular"], {}).get("fatura", {}).get("lancamentos", [])
            if valor not in {t["id"] for t in lancamentos}:
                return None
        elif valor not in {"solicitar_cartao": ("silver", "gold", "platinum"), "criar_conta": ("corrente", "salario")}[acao]:
            return None
        return {PARAMETROS[acao]: valor}

    def decidir(self, protocolo: str, decisao: str, acao: str | None = None, parametro: str = "") -> str:
        if decisao not in ("aprovada", "recusada"):
            raise ValueError("decisão inválida")
        with self._trava_decisao:
            return self._decidir(protocolo, decisao, acao, parametro)

    def _decidir(self, protocolo: str, decisao: str, acao: str | None, parametro: str) -> str:
        item = self.pendencias.obter(protocolo)
        if item is None or item["estado"] in ("aprovada", "recusada"):
            return JA_DECIDIDO
        if decisao == "recusada":
            return self._recusar(item)
        if item["estado"] == "recusando":
            return JA_DECIDIDO
        if item["estado"] == "pendente":
            argumentos = self._argumentos(item, acao, parametro) if acao else {}
            if argumentos is None:
                return INVALIDA
            guardados = json.dumps(argumentos) if acao else None
            if not self.pendencias.mudar(protocolo, "pendente", "aprovando", acao, guardados):
                return JA_DECIDIDO
            item = self.pendencias.obter(protocolo)
        # Daqui em diante vale a decisão gravada, mesmo que a repetição mande outra coisa.
        if item["acao"]:
            try:
                self.banco.aprovar(protocolo, item["titular"], item["acao"], json.loads(item["argumentos"]))
            except sqlite3.IntegrityError:
                pass  # já gravada numa tentativa anterior
        return self._concluir(item, "aprovada")

    def _recusar(self, item: dict) -> str:
        if item["estado"] != "recusando":
            if not self.banco.revogar(item["protocolo"]):
                return JA_EXECUTADA
            if not self.pendencias.mudar(item["protocolo"], item["estado"], "recusando"):
                return JA_DECIDIDO
            item = self.pendencias.obter(item["protocolo"])
        return self._concluir(item, "recusada")

    def _concluir(self, item: dict, final: str) -> str:
        protocolo, andamento = item["protocolo"], item["estado"]
        if item["tarefa_id"] and not self._confirmar_no_agente(item, final):
            return AGUARDANDO
        self.pendencias.mudar(protocolo, andamento, final)
        log.info("etapa=decisao_humana decisao=%s", final)
        return SITUACOES[final]

    def _confirmar_no_agente(self, item: dict, final: str) -> bool:
        dados = {"decisao": final, "decisao_id": item["protocolo"]}
        titular = None
        if final == "aprovada" and item["acao"]:
            dados |= {"acao": item["acao"], "argumentos": json.loads(item["argumentos"])}
            titular = item["titular"]
        esperado = "TASK_STATE_COMPLETED" if final == "aprovada" else "TASK_STATE_REJECTED"
        tarefa = self._enviar(
            item["agente"], [{"data": dados}], titular, taskId=item["tarefa_id"], contextId=item["contexto_id"]
        )
        if tarefa is None:  # tarefa já terminada recusa mensagem: pergunta o estado
            tarefa = self._rpc(item["agente"], "GetTask", {"id": item["tarefa_id"]})
        return bool(tarefa) and tarefa["status"]["state"] == esperado

    def aviso(self, evento: dict) -> None:
        atualizacao = evento.get("statusUpdate") or {}
        final = atualizacao.get("status", {}).get("state")
        transicao = {
            "TASK_STATE_COMPLETED": ("aprovando", "aprovada"),
            "TASK_STATE_REJECTED": ("recusando", "recusada"),
        }.get(final)
        if transicao and atualizacao.get("taskId"):
            self.pendencias.avisar(atualizacao["taskId"], *transicao)

    # --- consultas ---
    def pendentes(self) -> list[dict]:
        campos = ("protocolo", "tipo", "mensagem", "criada_em", "estado")
        return [{c: i[c] for c in campos} | {"operacoes": self.operacoes(i)} for i in self.pendencias.abertas()]

    def situacao(self, protocolo: str, titular: str | None) -> str:
        item = self.pendencias.obter(protocolo)
        if item is None or (item["titular"] and item["titular"] != titular):
            return SITUACOES[None]  # protocolo de outra pessoa não se distingue de inexistente
        return SITUACOES.get(item["estado"], SITUACOES["pendente"])


def _dominio_do_credito(mensagem: str) -> str:
    """O suporte não executa crédito. Sem classificação (modelo fora do ar), os termos escolhem o agente."""
    texto = normalizar(mensagem)
    if any(t in texto for t in ("cartao", "platinum", "gold", "silver", "limite")):
        return "cartao_credito"
    return "conta_corrente" if any(t in texto for t in ("emprest", "credito")) else "suporte"


def _artefatos(tarefa: dict | None) -> tuple[str, list[dict]]:
    texto, fontes = "", []
    for artefato in (tarefa or {}).get("artifacts", []):
        if artefato.get("name") in ("resposta", "orientacao"):
            for parte in artefato["parts"]:
                texto = parte.get("text", texto)
                fontes = parte.get("data", {}).get("fontes", fontes)
    for fonte in fontes:  # o protobuf devolve inteiros como float
        fonte["id"] = int(fonte["id"])
    return texto, fontes


def _erro(tarefa: dict | None) -> str:
    partes = (tarefa or {}).get("status", {}).get("message", {}).get("parts", [])
    return next((p["data"]["erro"] for p in partes if "erro" in p.get("data", {})), "")


def _protocolo(tarefa: dict | None) -> str | None:
    if not tarefa or tarefa["status"]["state"] != "TASK_STATE_WORKING":
        return None
    for parte in tarefa["status"].get("message", {}).get("parts", []):
        if "protocolo" in parte.get("data", {}):
            return parte["data"]["protocolo"]
    return None
