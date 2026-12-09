import pytest
from pydantic import BaseModel

from src.llm import Gemini, LLMIndisponivel


class R(BaseModel):
    ok: bool


class ModeloFalso:
    def __init__(self, *erros):
        self.erros, self.chamadas = list(erros), 0

    def with_structured_output(self, formato):
        return self

    def invoke(self, mensagens):
        self.chamadas += 1
        if self.erros:
            raise RuntimeError(self.erros.pop(0))
        return R(ok=True)


def cliente(modelo, esperas):
    llm = Gemini.__new__(Gemini)  # sem chave nem rede
    llm._modelo, llm._intervalo, llm._ultima, llm._esperas = modelo, 0, 0.0, esperas
    return llm


def test_repete_erro_passageiro():
    modelo = ModeloFalso("429 RESOURCE_EXHAUSTED", "503 UNAVAILABLE")
    assert cliente(modelo, (0, 0)).estruturado("i", "d", R).ok and modelo.chamadas == 3


@pytest.mark.parametrize("erro,esperas", [("402 sem credito", (0, 0)), ("429", ())])
def test_nao_repete(erro, esperas):
    modelo = ModeloFalso(erro)
    with pytest.raises(LLMIndisponivel):
        cliente(modelo, esperas).estruturado("i", "d", R)
    assert modelo.chamadas == 1
