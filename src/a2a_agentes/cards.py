"""Agent Cards dos três agentes e o que cada um pode executar."""

from dataclasses import dataclass

from a2a.types import a2a_pb2 as pb
from google.protobuf.json_format import ParseDict


@dataclass(frozen=True)
class Agente:
    nome: str
    porta: int
    descricao: str
    dominio: str
    skill_consulta: tuple[str, str, str]
    skill_acao: tuple[str, str, str]
    ferramentas: frozenset[str]  # ferramentas MCP que este agente pode chamar


AGENTES = {
    "conta": Agente(
        "agente-conta-corrente",
        8101,
        "Conta, tarifas, Pix e empréstimo",
        "conta_corrente",
        ("politicas_conta", "Políticas de conta", "Responde sobre conta corrente citando a fonte"),
        ("solicitar_credito", "Empréstimo", "Abre pedido de empréstimo, sempre com decisão humana"),
        frozenset({"solicitar_credito", "criar_conta"}),
    ),
    "cartao": Agente(
        "agente-cartao-credito",
        8102,
        "Cartões, fatura e limite",
        "cartao_credito",
        ("politicas_cartao", "Políticas de cartão", "Responde sobre cartões citando a fonte"),
        ("solicitar_cartao", "Solicitar cartão", "Abre pedido de cartão, sempre com decisão humana"),
        frozenset({"solicitar_cartao"}),
    ),
    "suporte": Agente(
        "agente-suporte",
        8103,
        "Canais, segurança, LGPD e demais temas",
        "suporte",
        ("politicas_suporte", "Políticas de suporte", "Responde sobre atendimento e segurança citando a fonte"),
        ("registrar_contestacao", "Contestar transação", "Abre contestação, sempre com decisão humana"),
        frozenset({"registrar_contestacao"}),
    ),
}


def criar_card(agente: Agente, url: str) -> pb.AgentCard:
    skills = [
        {"id": i, "name": n, "description": d, "tags": [agente.dominio]}
        for i, n, d in (agente.skill_consulta, agente.skill_acao)
    ]
    return ParseDict(
        {
            "name": agente.nome,
            "description": agente.descricao,
            "version": "1.0.0",
            "supportedInterfaces": [{"url": url, "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
            "capabilities": {"streaming": True, "pushNotifications": True},
            "defaultInputModes": ["text/plain"],
            "defaultOutputModes": ["text/plain", "application/json"],
            "skills": skills,
        },
        pb.AgentCard(),
    )
