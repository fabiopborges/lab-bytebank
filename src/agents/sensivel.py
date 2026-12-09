"""Barreira em código para ação sensível (ver docs/arquitetura/hitl.md). Falso positivo é aceito."""

import re

from src.texto import normalizar

PEDIDO = ("quero", "queria", "preciso", "solicit", "pedir", "peco", "me pede", "aument", "liberar")
OBJETO = ("cartao", "platinum", "gold", "silver", "limite", "credito", "emprest")
FRAUDE = ("contestar", "contesto", "nao reconheco", "nao fiz", "clonaram", "fraude", "golpe")


def _tem(texto: str, termos: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{termo}", texto) for termo in termos)


def detectar_por_termos(mensagem: str) -> str:
    texto = " ".join(normalizar(mensagem).split())
    if _tem(texto, FRAUDE):
        return "contestacao_fraude"
    if _tem(texto, PEDIDO) and _tem(texto, OBJETO):
        return "aprovacao_credito"
    return "nenhuma"
