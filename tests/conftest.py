import pytest

from src.agents.graph import Atendimento, Classificacao
from src.llm import LLMIndisponivel
from src.rag.chain import ConsultaRAG, Geracao, Nota, Ranking
from src.rag.embed import abrir_indice, criar_embeddings, indexar


class LLMFalso:
    """Responde sem rede. Guarda tudo o que recebeu, para checar vazamento."""

    def __init__(self):
        self.recebido: list[str] = []
        self.classificacao = ("suporte", "nenhuma")
        self.score = 8
        self.encontrado = True
        self.falhar: set[type] = set()

    def estruturado(self, instrucao, dados, formato):
        self.recebido.append(dados)
        if formato in self.falhar:
            raise LLMIndisponivel("simulado")
        if formato is Classificacao:
            return Classificacao(classificacao=self.classificacao[0], acao_sensivel=self.classificacao[1])
        if formato is Ranking:
            import json

            return Ranking(notas=[Nota(id=t["id"], score=self.score) for t in json.loads(dados)["trechos"]])
        return Geracao(encontrado=self.encontrado, resposta="resposta simulada")


@pytest.fixture(scope="session")
def indice(tmp_path_factory):
    embeddings = criar_embeddings()
    diretorio = tmp_path_factory.mktemp("chroma")
    indexar(embeddings, diretorio)
    return abrir_indice(embeddings, diretorio)


@pytest.fixture
def llm():
    return LLMFalso()


@pytest.fixture
def atendimento(indice, llm):
    return Atendimento(ConsultaRAG(indice, llm), llm)
