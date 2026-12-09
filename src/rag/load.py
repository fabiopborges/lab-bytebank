"""Etapas 1 e 2: fonte (CSV) e carga, uma linha por documento."""

import csv
from pathlib import Path

from langchain_core.documents import Document

from src import config
from src.rag.acesso import NIVEIS

COLUNAS = ("id", "dominio", "secao", "conteudo", "nivel_acesso")


def carregar_politicas(caminho: Path = config.CSV_POLITICAS) -> list[Document]:
    """Qualquer linha inválida aborta a carga inteira."""
    documentos: list[Document] = []
    vistos: set[int] = set()
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        for numero, linha in enumerate(csv.DictReader(arquivo), start=2):
            faltando = [c for c in COLUNAS if not (linha.get(c) or "").strip()]
            if faltando:
                raise ValueError(f"Linha {numero}: campos vazios {faltando}")
            if linha["nivel_acesso"] not in NIVEIS:
                raise ValueError(f"Linha {numero}: nivel_acesso inválido {linha['nivel_acesso']!r}")
            identificador = int(linha["id"])
            if identificador in vistos:
                raise ValueError(f"Linha {numero}: id repetido {identificador}")
            vistos.add(identificador)
            documentos.append(
                Document(
                    page_content=linha["conteudo"],
                    metadata={
                        "id": identificador,
                        "origem": Path(caminho).name,
                        "dominio": linha["dominio"],
                        "secao": linha["secao"],
                        "nivel_acesso": linha["nivel_acesso"],
                    },
                )
            )
    if not documentos:
        raise ValueError("CSV sem linhas")
    return documentos
