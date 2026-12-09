"""Etapas 5 e 6: embeddings locais e ChromaDB. `python -m src.rag.embed` indexa."""

from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from src import config
from src.rag.load import carregar_politicas
from src.rag.split import dividir


def criar_embeddings() -> Embeddings:
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODELO,
        model_kwargs={"revision": config.EMBEDDING_REVISAO},
        encode_kwargs={"prompt": "passage: ", "normalize_embeddings": True},
        query_encode_kwargs={"prompt": "query: ", "normalize_embeddings": True},
    )


def _assinatura() -> str:
    return f"{config.EMBEDDING_MODELO}@{config.EMBEDDING_REVISAO}"


def _colecao(embeddings: Embeddings, diretorio: Path) -> Chroma:
    from chromadb.config import Settings

    return Chroma(
        collection_name=config.COLECAO,
        embedding_function=embeddings,
        persist_directory=str(diretorio),
        client_settings=Settings(anonymized_telemetry=False, is_persistent=True, persist_directory=str(diretorio)),
        collection_metadata={"hnsw:space": "cosine", "modelo_embeddings": _assinatura()},
    )


def indexar(embeddings: Embeddings, diretorio: Path = config.DIR_CHROMA, csv: Path = config.CSV_POLITICAS) -> int:
    """Recria a coleção inteira, para não sobrar trecho removido ou com nível antigo."""
    trechos = dividir(carregar_politicas(csv))  # valida antes de apagar o índice atual
    _colecao(embeddings, diretorio).delete_collection()
    _colecao(embeddings, diretorio).add_documents(trechos, ids=[t.metadata["chunk_id"] for t in trechos])
    return len(trechos)


def abrir_indice(embeddings: Embeddings, diretorio: Path = config.DIR_CHROMA) -> Chroma:
    """Falha se o índice estiver vazio ou tiver sido criado com outro modelo."""
    indice = _colecao(embeddings, diretorio)
    modelo = (indice._collection.metadata or {}).get("modelo_embeddings")
    if indice._collection.count() == 0:
        raise RuntimeError("Índice vazio. Rode: python -m src.rag.embed")
    if modelo != _assinatura():
        raise RuntimeError(f"Índice criado com {modelo!r}. Rode: python -m src.rag.embed")
    return indice


if __name__ == "__main__":
    print(f"{indexar(criar_embeddings())} trechos indexados em {config.DIR_CHROMA}")
