"""Etapa 7: a única função que consulta o índice, sempre com o filtro de acesso."""

from langchain_chroma import Chroma
from langchain_core.documents import Document

from src import config
from src.rag.acesso import niveis_visiveis


class ViolacaoDeAcesso(Exception):
    """Checagem redundante: trecho acima do perfil nunca segue adiante."""


def recuperar(indice: Chroma, pergunta: str, perfil: object, k: int = config.K_FINAL) -> list[Document]:
    permitidos = niveis_visiveis(perfil)
    retriever = indice.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k, "filter": {"nivel_acesso": {"$in": permitidos}}},
    )
    trechos = retriever.invoke(pergunta)
    if any(t.metadata.get("nivel_acesso") not in permitidos for t in trechos):
        raise ViolacaoDeAcesso()
    return trechos
