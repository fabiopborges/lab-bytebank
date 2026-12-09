"""BFA em HTTP, só em localhost. Rodar: python -m src.bfa.servidor (com MCP e agentes no ar)."""

import hmac
import os
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from src import config
from src.a2a_agentes.cards import AGENTES
from src.a2a_agentes.servidor import WEBHOOK
from src.bfa.pendencias import Pendencias
from src.bfa.supervisor import Supervisor
from src.rag.acesso import validar_perfil
from src.servidor_mcp.banco import Banco
from src.servidor_mcp.servidor import BANCO, CLIENTES, ler_tokens

HOST, PORTA = "127.0.0.1", 8200


class Pergunta(BaseModel):
    mensagem: str = Field(min_length=1, max_length=1000)


class Decisao(BaseModel):
    decisao: Literal["aprovada", "recusada"]
    acao: str | None = None
    parametro: str = Field(default="", max_length=100)


def ler_usuarios(texto: str) -> dict[str, tuple[str, str]]:
    """token=titular:perfil -> {token: (titular, perfil)}."""
    usuarios = {}
    for token, valor in ler_tokens(texto).items():
        titular, _, perfil = valor.partition(":")
        usuarios[token] = (titular, validar_perfil(perfil))
    return usuarios


def _igual(recebido: str, esperado: str) -> bool:
    return bool(esperado) and hmac.compare_digest(recebido.encode(), esperado.encode())


def criar_app(supervisor: Supervisor, usuarios: dict[str, tuple[str, str]], codigo_aprovador: str) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    def usuario(authorization: Annotated[str, Header()] = "") -> tuple[str | None, str]:
        """(titular, perfil). Sem token é visitante; token errado não vira visitante."""
        if not authorization:
            return None, "publico"
        for token, dados in usuarios.items():
            if _igual(authorization, f"Bearer {token}"):
                return dados
        raise HTTPException(401, "token inválido")

    def aprovador(x_codigo_aprovador: Annotated[str, Header()] = "") -> None:
        if not _igual(x_codigo_aprovador, codigo_aprovador):
            raise HTTPException(401, "código inválido")

    Quem = Annotated[tuple, Depends(usuario)]

    @app.post("/atendimento")
    def atendimento(pergunta: Pergunta, quem: Quem):
        titular, perfil = quem
        return supervisor.atender(pergunta.mensagem.strip(), perfil, titular)

    @app.get("/protocolos/{protocolo}")
    def protocolo(protocolo: str, quem: Quem):
        return {"situacao": supervisor.situacao(protocolo, quem[0])}

    @app.get("/aprovacoes", dependencies=[Depends(aprovador)])
    def pendentes():
        return supervisor.pendentes()

    @app.post("/aprovacoes/{protocolo}", dependencies=[Depends(aprovador)])
    def decidir(protocolo: str, decisao: Decisao):
        return {"resultado": supervisor.decidir(protocolo, decisao.decisao, decisao.acao, decisao.parametro)}

    @app.post("/a2a/webhook")
    def webhook(evento: dict, authorization: Annotated[str, Header()] = ""):
        if not _igual(authorization, f"Bearer {supervisor.segredo_webhook}"):
            raise HTTPException(401, "não autorizado")
        supervisor.aviso(evento)
        return {}

    return app


def main() -> None:
    import uvicorn

    from src.llm import Gemini

    config.configurar_log()
    titulares = {titular: token for token, titular in ler_tokens(os.getenv("BYTEBANK_MCP_TOKENS", "")).items()}
    supervisor = Supervisor(
        Gemini(),
        {nome: f"http://{HOST}:{a.porta}/" for nome, a in AGENTES.items()},
        os.getenv("BYTEBANK_A2A_TOKEN", ""),
        titulares,
        Banco(BANCO),
        Pendencias(config.RAIZ / "estado" / "bfa.db"),
        CLIENTES,
        os.getenv("BYTEBANK_WEBHOOK_URL") or WEBHOOK,
    )
    app = criar_app(supervisor, ler_usuarios(os.getenv("BYTEBANK_USUARIOS", "")), os.getenv("APPROVER_CODE", ""))
    uvicorn.run(app, host=HOST, port=PORTA)


if __name__ == "__main__":
    main()
