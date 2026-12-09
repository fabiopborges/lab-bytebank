"""Pedidos que esperam uma pessoa, em SQLite: sobrevivem a reinício e são decididos uma vez.

Estados: pendente -> aprovando | recusando (decisão tomada, agente ainda não confirmou) -> aprovada | recusada.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

ABERTOS = ("pendente", "aprovando", "recusando")


class Pendencias:
    def __init__(self, caminho: Path):
        self.caminho = Path(caminho)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self._escrever(
            "CREATE TABLE IF NOT EXISTS pendencias (protocolo TEXT PRIMARY KEY, tipo TEXT NOT NULL, "
            "mensagem TEXT NOT NULL, criada_em TEXT NOT NULL, titular TEXT, agente TEXT NOT NULL, "
            "tarefa_id TEXT, contexto_id TEXT, estado TEXT NOT NULL DEFAULT 'pendente', "
            "acao TEXT, argumentos TEXT, avisado INTEGER NOT NULL DEFAULT 0)"
        )

    def _escrever(self, sql: str, valores: tuple = ()) -> int:
        with closing(sqlite3.connect(self.caminho, timeout=10)) as con, con:
            return con.execute(sql, valores).rowcount

    def _ler(self, sql: str, valores: tuple = ()) -> list[dict]:
        with closing(sqlite3.connect(self.caminho, timeout=10)) as con:
            con.row_factory = sqlite3.Row
            return [dict(linha) for linha in con.execute(sql, valores)]

    def registrar(self, protocolo, tipo, mensagem, titular, agente, tarefa_id=None, contexto_id=None) -> None:
        agora = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._escrever(
            "INSERT INTO pendencias (protocolo, tipo, mensagem, criada_em, titular, agente, tarefa_id, contexto_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (protocolo, tipo, mensagem, agora, titular, agente, tarefa_id, contexto_id),
        )

    def obter(self, protocolo: str) -> dict | None:
        achados = self._ler("SELECT * FROM pendencias WHERE protocolo = ?", (protocolo,))
        return achados[0] if achados else None

    def abertas(self) -> list[dict]:
        return self._ler("SELECT * FROM pendencias WHERE estado IN (?, ?, ?) ORDER BY rowid", ABERTOS)

    def mudar(self, protocolo: str, de: str, para: str, acao: str | None = None, argumentos: str | None = None) -> bool:
        """Troca de estado atômica: False se outra decisão chegou antes."""
        return self._escrever(
            "UPDATE pendencias SET estado = ?, acao = COALESCE(?, acao), argumentos = COALESCE(?, argumentos) "
            "WHERE protocolo = ? AND estado = ?",
            (para, acao, argumentos, protocolo, de),
        ) == 1

    def avisar(self, tarefa_id: str, de: str, para: str) -> None:
        """Webhook: só confirma uma decisão que o BFA já tomou, nunca decide."""
        self._escrever(
            "UPDATE pendencias SET avisado = 1, estado = CASE WHEN estado = ? THEN ? ELSE estado END "
            "WHERE tarefa_id = ?",
            (de, para, tarefa_id),
        )
