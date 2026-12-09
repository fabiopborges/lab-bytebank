from src.agents.graph import Atendimento
from src.avaliacao.rodar import RespostaLivre, Veredito, relatorio
from src.rag.chain import ConsultaRAG
from tests.conftest import LLMFalso


class LLMComJuiz(LLMFalso):
    def estruturado(self, instrucao, dados, formato):
        if formato is Veredito:
            return Veredito(correto=True, justificativa="simulado")
        if formato is RespostaLivre:
            return RespostaLivre(resposta="livre")
        return super().estruturado(instrucao, dados, formato)


def test_relatorio_roda_de_ponta_a_ponta(indice):
    llm = LLMComJuiz()
    texto = relatorio(Atendimento(ConsultaRAG(indice, llm), llm), llm)
    for secao in ("RF3.7", "(O1, O2", "(O3)", "(O4", "(O5)"):
        assert secao in texto
    assert "Violações: **0**" in texto
