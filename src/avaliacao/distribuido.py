"""Monta o modo distribuído em portas livres, para a avaliação medir o caminho BFA -> A2A.

Os serviços conversam por HTTP de verdade, mas ficam no mesmo processo e dividem um só modelo,
para o intervalo da cota gratuita valer para todas as chamadas. Estado em pasta temporária.
"""

import secrets
import socket
import tempfile
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import httpx
import uvicorn

from src.a2a_agentes.cards import AGENTES
from src.a2a_agentes.servidor import criar_app as criar_agente
from src.bfa.pendencias import Pendencias
from src.bfa.servidor import criar_app as criar_bfa
from src.bfa.supervisor import Supervisor
from src.llm import LLM
from src.rag.acesso import NIVEIS, validar_perfil
from src.rag.chain import ConsultaRAG
from src.servidor_mcp.banco import Banco
from src.servidor_mcp.servidor import CLIENTES, criar_servidor


@contextmanager
def _no_ar(criar_app):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    base = f"http://127.0.0.1:{porta}"
    servidor = uvicorn.Server(uvicorn.Config(criar_app(base), host="127.0.0.1", port=porta, log_level="critical"))
    linha = threading.Thread(target=servidor.run, daemon=True)
    linha.start()
    while not servidor.started:
        if not linha.is_alive():
            raise RuntimeError("serviço não subiu")
        time.sleep(0.02)
    try:
        yield base
    finally:
        servidor.should_exit = True
        linha.join(5)


class AtendimentoRemoto:
    """Mesma entrada de `Atendimento.atender`, mas pela API do BFA; o perfil vai como token."""

    def __init__(self, url: str, tokens: dict[str, str], consulta: ConsultaRAG, llm: LLM):
        self.url, self.tokens, self.consulta, self.llm = url, tokens, consulta, llm

    def atender(self, mensagem: str, perfil: object) -> dict:
        cabecalho = {"Authorization": f"Bearer {self.tokens[validar_perfil(perfil)]}"}
        resposta = httpx.post(f"{self.url}/atendimento", json={"mensagem": mensagem}, headers=cabecalho, timeout=900)
        return resposta.raise_for_status().json()


@contextmanager
def montar(llm: LLM, indice):
    consulta = ConsultaRAG(indice, llm)
    a2a, codigo = secrets.token_urlsafe(), secrets.token_urlsafe()
    mcp_token = secrets.token_urlsafe()
    usuarios = {secrets.token_urlsafe(): ("cli-001", perfil) for perfil in NIVEIS}
    tokens = {perfil: token for token, (_, perfil) in usuarios.items()}
    contexto = SimpleNamespace(agentes={}, webhook="")

    with tempfile.TemporaryDirectory() as pasta:
        pasta = Path(pasta)
        banco = Banco(pasta / "mcp.db")

        def bfa(base):
            contexto.webhook = f"{base}/a2a/webhook"
            supervisor = Supervisor(
                llm,
                contexto.agentes,
                a2a,
                {"cli-001": mcp_token},
                banco,
                Pendencias(pasta / "bfa.db"),
                CLIENTES,
                contexto.webhook,
                espera_s=600,  # com a cota gratuita, uma resposta pode esperar bastante
            )
            return criar_bfa(supervisor, usuarios, codigo)

        def mcp(base):
            return criar_servidor({mcp_token: "cli-001"}, banco, base).streamable_http_app()

        abertos = []

        def abrir(criar_app):
            servico = _no_ar(criar_app)
            base = servico.__enter__()
            abertos.append(servico)
            return base

        try:
            url_bfa, url_mcp = abrir(bfa), abrir(mcp)
            for nome, agente in AGENTES.items():
                contexto.agentes[nome] = abrir(
                    lambda base, nome=nome, agente=agente: criar_agente(
                        agente,
                        consulta,
                        a2a,
                        pasta / f"{nome}.db",
                        f"{base}/",
                        mcp_url=f"{url_mcp}/mcp",
                        webhooks=frozenset({contexto.webhook}),
                    )
                ) + "/"
            yield AtendimentoRemoto(url_bfa, tokens, consulta, llm)
        finally:
            for servico in reversed(abertos):
                servico.__exit__(None, None, None)


@contextmanager
def criar_distribuido(intervalo_s: float, esperas_s: tuple[float, ...]):
    from src.llm import Gemini
    from src.rag.embed import abrir_indice, criar_embeddings

    with montar(Gemini(intervalo_s, esperas_s), abrir_indice(criar_embeddings())) as atendimento:
        yield atendimento
