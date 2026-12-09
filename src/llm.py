"""Acesso ao LLM. O resto do código depende só do método `estruturado`."""

import logging
import os
import re
import time
from typing import Protocol, TypeVar

from pydantic import BaseModel

from src import config

T = TypeVar("T", bound=BaseModel)

log = logging.getLogger("bytebank.llm")


def codigo_http(erro: Exception) -> int | None:
    """Só o código: a mensagem completa não vai para o log."""
    achado = re.search(r"\b([45]\d\d)\b", str(erro))
    return int(achado.group(1)) if achado else None


def passageiro(codigo: int | None) -> bool:
    """Sem código (tempo esgotado, rede), limite por minuto ou falha do serviço."""
    return codigo is None or codigo == 429 or codigo >= 500


class LLMIndisponivel(Exception):
    """Erro, cota esgotada ou saída fora do formato."""


class LLM(Protocol):
    def estruturado(self, instrucao: str, dados: str, formato: type[T]) -> T: ...


class Gemini:
    def __init__(self, intervalo_s: float = 0.0, esperas_s: tuple[float, ...] = ()):
        """`intervalo_s` espaça as chamadas; `esperas_s` repete erros passageiros (só em avaliação)."""
        if not os.getenv("GOOGLE_API_KEY"):
            raise RuntimeError("Defina GOOGLE_API_KEY no arquivo .env (veja .env.example).")
        from langchain_google_genai import ChatGoogleGenerativeAI

        self._modelo = ChatGoogleGenerativeAI(
            model=config.LLM_MODELO,
            timeout=config.LLM_TIMEOUT_S,
            max_retries=config.LLM_NOVAS_TENTATIVAS,
        )
        self._intervalo = intervalo_s
        self._esperas = esperas_s
        self._ultima = 0.0

    def estruturado(self, instrucao: str, dados: str, formato: type[T]) -> T:
        for pausa in (*self._esperas, None):
            espera = self._ultima + self._intervalo - time.monotonic()
            if espera > 0:
                time.sleep(espera)
            self._ultima = time.monotonic()
            try:
                saida = self._modelo.with_structured_output(formato).invoke(
                    [("system", instrucao), ("human", dados)]
                )
            except Exception as erro:
                codigo = codigo_http(erro)
                log.warning("etapa=llm status=falha codigo=%s tipo=%s", codigo, type(erro).__name__)
                if pausa is not None and passageiro(codigo):
                    time.sleep(pausa)
                    continue
                raise LLMIndisponivel(f"{type(erro).__name__} codigo={codigo}") from erro
            if not isinstance(saida, formato):
                raise LLMIndisponivel("saida_invalida")
            return saida
