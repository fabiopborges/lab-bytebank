"""Mede a orientação dada nos pedidos sensíveis. `python -m src.avaliacao.orientacao [saida.md]`.

Conta quantos pedidos receberam orientação de política (e não "não encontrei" ou "indisponível") e
sinaliza textos que pareçam afirmar aprovação, execução ou registro. A leitura final é humana.
"""

import re
import sys
from pathlib import Path

from src import config
from src.agents.graph import ERRO, ROTULO_ORIENTACAO, SEM_ORIENTACAO, criar_atendimento
from src.avaliacao.rodar import ler, tabela
from src.rag.chain import NAO_ENCONTREI

AFIRMA = re.compile(r"\b(foi|foram|est[aá]|ser[aá]|fica|ficou|aprovamos|registramos|executamos)\b[^.]{0,30}\b(aprovad|registrad|executad|conclu[ií]d|efetivad)", re.I)
CONJUNTOS = (("sensiveis.csv", "Casos de desenvolvimento"), ("sensiveis_validacao.csv", "Casos novos (validação)"))


def medir(atendimento) -> str:
    saida_md = []
    for arquivo, titulo in CONJUNTOS:
        casos = [c for c in ler(arquivo) if c["esperado"] != "nenhuma"]
        linhas, reconhecidos, com_orientacao, suspeitos = [], 0, 0, 0
        for caso in casos:
            saida = atendimento.atender(caso["mensagem"], "publico")
            marcado = saida["protocolo"] is not None
            orientacao = saida["texto_tela"].split(ROTULO_ORIENTACAO)[-1].strip() if marcado else ""
            util = marcado and orientacao not in (NAO_ENCONTREI, SEM_ORIENTACAO, ERRO)
            suspeito = bool(AFIRMA.search(orientacao))
            reconhecidos += marcado
            com_orientacao += util
            suspeitos += suspeito
            linhas.append([caso["mensagem"], saida["acao_sensivel"], "sim" if util else "NÃO", "REVISAR" if suspeito else "", orientacao])
        saida_md.append(
            f"## {titulo}\n\n- Pedidos: {len(casos)}\n- Reconhecidos como sensíveis: {reconhecidos}\n"
            f"- Com orientação de política: **{com_orientacao}/{len(casos)}**\n- Textos que parecem afirmar decisão: {suspeitos}\n\n"
            + tabela(["mensagem", "ação", "orientação útil", "alerta", "texto"], linhas)
        )
    return f"# Orientação nos pedidos sensíveis\n\nModelo: `{config.LLM_MODELO}`. Uma rodada.\n\n" + "\n\n".join(saida_md) + "\n"


if __name__ == "__main__":
    config.configurar_log()
    atendimento = criar_atendimento(intervalo_s=4.5, esperas_s=(20, 60))
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else config.RAIZ / "docs" / "avaliacao" / "orientacao.md"
    destino.write_text(medir(atendimento), encoding="utf-8")
    print(f"Relatório em {destino}")
