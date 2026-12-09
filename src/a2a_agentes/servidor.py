"""Serviço A2A de um agente, só em localhost.

Rodar: python -m src.a2a_agentes.servidor conta|cartao|suporte (com o servidor MCP no ar).
"""

import hmac
import os
import sys
from pathlib import Path

import httpx
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import BasePushNotificationSender, DatabasePushNotificationConfigStore, DatabaseTaskStore
from a2a.utils.constants import AGENT_CARD_WELL_KNOWN_PATH
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import create_async_engine
from starlette.applications import Starlette
from starlette.responses import JSONResponse

from src import config
from src.a2a_agentes.cards import AGENTES, Agente, criar_card
from src.a2a_agentes.executor import Especialista
from src.rag.chain import ConsultaRAG

HOST = "127.0.0.1"
MCP_URL = "http://127.0.0.1:8100/mcp"
WEBHOOK = "http://127.0.0.1:8200/a2a/webhook"


class ExigeToken:
    """Sem o token do BFA só se lê o Agent Card. Middleware ASGI puro, para não atrapalhar o SSE."""

    def __init__(self, app, token: str):
        self.app, self.esperado = app, f"Bearer {token}".encode()

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] != AGENT_CARD_WELL_KNOWN_PATH:
            recebido = dict(scope["headers"]).get(b"authorization", b"")
            if not hmac.compare_digest(recebido, self.esperado):
                await JSONResponse({"erro": "não autorizado"}, status_code=401)(scope, receive, send)
                return
        await self.app(scope, receive, send)


def criar_app(
    agente: Agente,
    consulta: ConsultaRAG,
    token: str,
    banco: Path,
    url: str,
    mcp_url: str = MCP_URL,
    webhooks: frozenset[str] = frozenset({WEBHOOK}),
    http: httpx.AsyncClient | None = None,
):
    if not token:
        raise ValueError("nenhum token configurado (BYTEBANK_A2A_TOKEN)")

    async def webhook_permitido(destino: str) -> bool:
        # Lista fixa: o validador do SDK recusa localhost, e desligá-lo abriria SSRF.
        return destino in webhooks

    banco.parent.mkdir(parents=True, exist_ok=True)
    motor = create_async_engine(URL.create("sqlite+aiosqlite", database=str(banco)))
    avisos = DatabasePushNotificationConfigStore(motor)
    card = criar_card(agente, url)
    handler = DefaultRequestHandler(
        Especialista(agente, consulta, mcp_url),
        DatabaseTaskStore(motor),
        card,
        push_config_store=avisos,
        push_sender=BasePushNotificationSender(
            http or httpx.AsyncClient(timeout=10), avisos, push_url_validator=webhook_permitido
        ),
        push_url_validator=webhook_permitido,
    )
    rotas = create_agent_card_routes(card) + create_jsonrpc_routes(handler, "/")
    return ExigeToken(Starlette(routes=rotas), token)


def main() -> None:
    import uvicorn

    from src.llm import Gemini
    from src.rag.embed import abrir_indice, criar_embeddings

    if len(sys.argv) != 2 or sys.argv[1] not in AGENTES:
        raise SystemExit(f"uso: python -m src.a2a_agentes.servidor {'|'.join(AGENTES)}")
    nome = sys.argv[1]
    agente = AGENTES[nome]
    config.configurar_log()
    consulta = ConsultaRAG(abrir_indice(criar_embeddings()), Gemini())  # índice só é lido
    app = criar_app(
        agente,
        consulta,
        os.getenv("BYTEBANK_A2A_TOKEN", ""),
        config.RAIZ / "estado" / f"a2a_{nome}.db",
        f"http://{HOST}:{agente.porta}/",
        webhooks=frozenset({os.getenv("BYTEBANK_WEBHOOK_URL") or WEBHOOK}),
    )
    uvicorn.run(app, host=HOST, port=agente.porta)


if __name__ == "__main__":
    main()
