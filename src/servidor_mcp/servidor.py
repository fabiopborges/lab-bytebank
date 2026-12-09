"""Servidor MCP do Bytebank: leitura de dados fictícios e ações que exigem aprovação humana.

O titular vem sempre do token da conexão, nunca dos parâmetros.
Rodar: python -m src.servidor_mcp.servidor
"""

import hmac
import json
import logging
import os
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError
from pydantic import Field

from src import config
from src.rag.chain import INSTRUCAO_GERACAO
from src.servidor_mcp.banco import Banco

log = logging.getLogger("bytebank.mcp")

HOST, PORTA = "127.0.0.1", 8100
CLIENTES = config.RAIZ / "data" / "clientes_ficticios.json"
BANCO = config.RAIZ / "estado" / "bytebank.db"
RECUSA = "Aprovação ausente, inválida ou já usada. Nada foi executado."
ESPECIALISTAS = {"conta": "conta corrente", "cartao": "cartão", "suporte": "suporte"}

DecisaoId = Annotated[str, Field(description="Aprovação de uso único")]


class Pedido(TypedDict):
    pedido_id: str
    situacao: str


class Tokens:
    """Tabela fixa token -> titular. Barreira de simulação; a emissão real fica com o BFA."""

    def __init__(self, tabela: dict[str, str], recurso: str):
        self.tabela, self.recurso = tabela, recurso

    async def verify_token(self, token: str) -> AccessToken | None:
        for conhecido, titular in self.tabela.items():
            if hmac.compare_digest(conhecido.encode(), token.encode()):
                return AccessToken(token=token, client_id="bytebank", scopes=[], subject=titular, resource=self.recurso)
        return None


def ler_tokens(texto: str) -> dict[str, str]:
    pares = (item.strip().partition("=") for item in texto.split(";"))
    return {token: titular for token, _, titular in pares if token and titular}


def _titular() -> str:
    acesso = get_access_token()
    if acesso is None or not acesso.subject:  # fail-closed
        raise ToolError("Conexão sem titular identificado.")
    return acesso.subject


class ServidorEstrito(MCPServer):
    """O SDK ignora argumento a mais; aqui ele é recusado, e o schema diz isso."""

    async def list_tools(self):
        ferramentas = await super().list_tools()
        return [
            f.model_copy(update={"input_schema": {**f.input_schema, "additionalProperties": False}})
            for f in ferramentas
        ]

    async def call_tool(self, name, arguments, context=None):
        ferramenta = self._tool_manager.get_tool(name)
        if ferramenta and set(arguments) - set(ferramenta.parameters["properties"]):
            raise ToolError("Argumento não previsto. Nada foi executado.")
        return await super().call_tool(name, arguments, context)


def criar_servidor(
    tokens: dict[str, str], banco: Banco, url: str = f"http://{HOST}:{PORTA}", clientes: Path = CLIENTES
) -> MCPServer:
    if not tokens:
        raise ValueError("nenhum token configurado (BYTEBANK_MCP_TOKENS)")
    dados = json.loads(clientes.read_text(encoding="utf-8"))
    recurso_url = f"{url}/mcp"
    servidor = ServidorEstrito(
        "bytebank",
        version="1.0.0",
        token_verifier=Tokens(tokens, recurso_url),
        auth=AuthSettings(issuer_url=url, resource_server_url=recurso_url, validate_token_resource=True),
    )

    def do_titular(parte: str) -> dict:
        cliente = dados.get(_titular())
        if cliente is None:
            raise ResourceError("Não há dados para este titular.")
        return cliente[parte]

    def executar(decisao_id: str, acao: str, argumentos: dict) -> Pedido:
        pedido_id = banco.executar(decisao_id, _titular(), acao, argumentos)
        log.info("etapa=ferramenta acao=%s status=%s", acao, "registrado" if pedido_id else "recusado")
        if pedido_id is None:
            raise ToolError(RECUSA)
        return {"pedido_id": pedido_id, "situacao": "registrado"}

    @servidor.resource("bytebank://conta/saldo", name="consultar_saldo", mime_type="application/json")
    def consultar_saldo() -> str:
        """Saldo da conta de quem está conectado."""
        return json.dumps(do_titular("conta"), ensure_ascii=False)

    @servidor.resource("bytebank://cartao/fatura", name="consultar_fatura", mime_type="application/json")
    def consultar_fatura() -> str:
        """Fatura atual de quem está conectado."""
        return json.dumps(do_titular("fatura"), ensure_ascii=False)

    @servidor.tool()
    def solicitar_cartao(modalidade: Literal["silver", "gold", "platinum"], decisao_id: DecisaoId) -> Pedido:
        """Abre o pedido de cartão já aprovado por uma pessoa"""
        return executar(decisao_id, "solicitar_cartao", {"modalidade": modalidade})

    @servidor.tool()
    def solicitar_credito(
        valor: Annotated[float, Field(gt=0, allow_inf_nan=False)], decisao_id: DecisaoId
    ) -> Pedido:
        """Abre o pedido de empréstimo já aprovado por uma pessoa"""
        return executar(decisao_id, "solicitar_credito", {"valor": valor})

    @servidor.tool()
    def registrar_contestacao(transacao_id: str, decisao_id: DecisaoId) -> Pedido:
        """Registra a contestação já aprovada por uma pessoa"""
        lancamentos = dados.get(_titular(), {}).get("fatura", {}).get("lancamentos", [])
        if transacao_id not in {t["id"] for t in lancamentos}:
            raise ToolError("Transação não encontrada. Nada foi executado.")
        return executar(decisao_id, "registrar_contestacao", {"transacao_id": transacao_id})

    @servidor.tool()
    def criar_conta(tipo: Literal["corrente", "salario"], decisao_id: DecisaoId) -> Pedido:
        """Abre o pedido de conta já aprovado por uma pessoa"""
        return executar(decisao_id, "criar_conta", {"tipo": tipo})

    for nome, area in ESPECIALISTAS.items():
        registrar = servidor.prompt(name=f"especialista_{nome}", description=f"Instruções do especialista em {area}")
        registrar(_prompt_de(area))
    return servidor


def _prompt_de(area: str):
    def prompt() -> str:
        return f"Área: {area}. {INSTRUCAO_GERACAO}"

    return prompt


def main() -> None:
    config.configurar_log()
    tokens = ler_tokens(os.getenv("BYTEBANK_MCP_TOKENS", ""))
    criar_servidor(tokens, Banco(BANCO)).run("streamable-http", host=HOST, port=PORTA)


if __name__ == "__main__":
    main()
