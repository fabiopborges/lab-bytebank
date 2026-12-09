"""A rotina de avaliação roda igual pelo caminho distribuído (LLM falso)."""

from src.avaliacao.distribuido import montar
from src.avaliacao.rodar import acesso, sensiveis


def test_acesso_e_sensiveis_pelo_bfa(indice, llm):
    llm.classificacao = ("cartao_credito", "nenhuma")
    with montar(llm, indice) as atendimento:
        assert "Violações: **0**" in acesso(atendimento)
        assert "Pedidos sensíveis não reconhecidos: **" in sensiveis(atendimento)
        assert atendimento.atender("Quero o cartão Platinum", "publico")["protocolo"]
