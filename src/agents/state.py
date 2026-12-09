from typing import TypedDict


class AgentState(TypedDict, total=False):
    mensagem: str
    classificacao: str  # conta_corrente | cartao_credito | suporte
    resposta_agente: str
    resposta_final: str
    perfil: str
    fontes: list[dict]
    candidatos: list[dict]
    acao_sensivel: str  # nenhuma | aprovacao_credito | contestacao_fraude
    erro: str
    erro_tecnico: str  # só para a tela, já sem segredos
