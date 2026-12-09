"""Escolhe o LLM dos notebooks: Gemini se houver chave; senão, um simulado."""

import json
import os
import re

from src.agents.graph import Classificacao
from src.agents.sensivel import detectar_por_termos
from src.llm import Gemini
from src.rag.chain import Geracao, Nota, Ranking
from src.texto import normalizar


class LLMSimulado:
    """Imita o formato das respostas por sobreposição de palavras. NÃO mede qualidade."""

    def estruturado(self, instrucao, dados, formato):
        if formato is Classificacao:
            texto = normalizar(dados)
            if re.search(r"cartao|fatura|anuidade|platinum|gold|silver", texto):
                intencao = "cartao_credito"
            elif re.search(r"conta|pix|\bted|emprest", texto):
                intencao = "conta_corrente"
            else:
                intencao = "suporte"
            return Classificacao(classificacao=intencao, acao_sensivel=detectar_por_termos(dados))
        entrada = json.loads(dados)
        palavras = set(re.findall(r"\w{4,}", normalizar(entrada["pergunta"])))
        pontos = lambda t: len(palavras & set(re.findall(r"\w{4,}", normalizar(t["texto"]))))
        if formato is Ranking:
            return Ranking(notas=[Nota(id=t["id"], score=min(10, 4 * pontos(t))) for t in entrada["trechos"]])
        if formato is Geracao:
            melhor = max(entrada["trechos"], key=pontos)
            return Geracao(encontrado=True, resposta=f"[SIMULADO] {melhor['texto']}")
        raise ValueError(f"formato não simulado: {formato.__name__}")


def obter_llm():
    """Devolve (llm, real)."""
    if os.getenv("GOOGLE_API_KEY"):
        print("LLM: Gemini (real)")
        return Gemini(intervalo_s=4.5, esperas_s=(20, 60)), True
    print("LLM: SIMULADO (sem GOOGLE_API_KEY). Respostas e notas não medem qualidade.")
    return LLMSimulado(), False
