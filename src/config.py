"""Ponto único de configuração (modelos, caminhos e limites)."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

# Nada sai do ambiente além das chamadas ao LLM (seguranca.md, K4).
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

CSV_POLITICAS = RAIZ / "data" / "politicas_bytebank.csv"
DIR_CHROMA = RAIZ / "chroma_db"
COLECAO = "politicas"

LLM_MODELO = "gemini-3.5-flash-lite"
LLM_TIMEOUT_S = 30
LLM_NOVAS_TENTATIVAS = 1

EMBEDDING_MODELO = "intfloat/multilingual-e5-small"
EMBEDDING_REVISAO = "614241f622f53c4eeff9890bdc4f31cfecc418b3"

CHUNK_TAMANHO = 500
CHUNK_OVERLAP = 100
K_CANDIDATOS = 8
K_FINAL = 4
CORTE_RELEVANCIA = 5  # score do re-ranking (0 a 10); ainda não calibrado


def configurar_log() -> None:
    """Log estruturado por etapa, sem texto de pergunta, trecho ou resposta."""
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(name)s %(message)s")
    logging.getLogger("bytebank").setLevel(logging.INFO)
