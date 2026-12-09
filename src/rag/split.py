"""Etapas 3 e 4: chunking, overlap e categoria semântica por palavra-chave."""

import re

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src import config
from src.texto import normalizar

# A primeira categoria que casar vence; a ordem é fixa. Não participa do controle de acesso.
CATEGORIAS = (
    ("rh", ("colaborador", "home office", "ferias", "trabalho remoto")),
    ("seguranca", ("fraude", "lgpd", "senha", "autenticacao", "criptografia", "incidente", "vazamento", "dados pessoais")),
    ("abertura", ("abrir", "abertura", "portabilidade")),
    ("tarifas", ("tarifa", "anuidade", "taxa", "juros", "iof")),
    ("cartao", ("cartao", "fatura", "limite", "rewards")),
    ("suporte", ("atendimento", "reclamac", "ouvidoria", "chamado", "suporte")),
)


def categorizar(texto: str) -> str:
    alvo = normalizar(texto)
    for categoria, termos in CATEGORIAS:
        if any(re.search(rf"\b{termo}", alvo) for termo in termos):
            return categoria
    return "geral"


def dividir(
    documentos: list[Document],
    tamanho: int = config.CHUNK_TAMANHO,
    overlap: int = config.CHUNK_OVERLAP,
) -> list[Document]:
    divisor = RecursiveCharacterTextSplitter(chunk_size=tamanho, chunk_overlap=overlap)
    trechos: list[Document] = []
    for documento in documentos:
        for n, trecho in enumerate(divisor.split_documents([documento])):
            trecho.metadata["chunk_id"] = f"{trecho.metadata['id']}-{n}"
            trecho.metadata["categoria"] = categorizar(trecho.page_content)
            trechos.append(trecho)
    return trechos
