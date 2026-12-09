"""Aprovações de uso único e pedidos, em SQLite, para sobreviver a reinício."""

import json
import sqlite3
import uuid
from contextlib import closing
from pathlib import Path


def _canonico(argumentos: dict) -> str:
    """Mesma forma na aprovação e no uso: 500 e 500.0 são o mesmo valor."""
    normalizados = {c: float(v) if type(v) is int else v for c, v in argumentos.items()}
    return json.dumps(normalizados, sort_keys=True, ensure_ascii=False)


class Banco:
    def __init__(self, caminho: Path):
        self.caminho = Path(caminho)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._conectar()) as con, con:
            con.execute(
                "CREATE TABLE IF NOT EXISTS aprovacoes (decisao_id TEXT PRIMARY KEY, titular TEXT NOT NULL, "
                "acao TEXT NOT NULL, argumentos TEXT NOT NULL, usada INTEGER NOT NULL DEFAULT 0)"
            )
            con.execute(
                "CREATE TABLE IF NOT EXISTS pedidos (pedido_id TEXT PRIMARY KEY, decisao_id TEXT UNIQUE NOT NULL, "
                "titular TEXT NOT NULL, acao TEXT NOT NULL, argumentos TEXT NOT NULL)"
            )

    def _conectar(self) -> sqlite3.Connection:
        return sqlite3.connect(self.caminho, timeout=10)

    def aprovar(self, decisao_id: str, titular: str, acao: str, argumentos: dict) -> None:
        """Só o lado do aprovador humano chama isto. Não é exposto pelo MCP."""
        with closing(self._conectar()) as con, con:
            con.execute(
                "INSERT INTO aprovacoes (decisao_id, titular, acao, argumentos) VALUES (?, ?, ?, ?)",
                (decisao_id, titular, acao, _canonico(argumentos)),
            )

    def executar(self, decisao_id: str, titular: str, acao: str, argumentos: dict) -> str | None:
        """Consome a aprovação e registra o pedido na mesma transação. None se não há aprovação válida."""
        dados = _canonico(argumentos)
        with closing(self._conectar()) as con, con:
            consumida = con.execute(
                "UPDATE aprovacoes SET usada = 1 WHERE decisao_id = ? AND titular = ? AND acao = ? "
                "AND argumentos = ? AND usada = 0",
                (decisao_id, titular, acao, dados),
            ).rowcount
            if consumida != 1:
                return None
            pedido_id = f"ped-{uuid.uuid4().hex[:12]}"
            con.execute("INSERT INTO pedidos VALUES (?, ?, ?, ?, ?)", (pedido_id, decisao_id, titular, acao, dados))
            return pedido_id

    def pedido_de(self, decisao_id: str) -> str | None:
        with closing(self._conectar()) as con:
            achado = con.execute("SELECT pedido_id FROM pedidos WHERE decisao_id = ?", (decisao_id,)).fetchone()
        return achado[0] if achado else None

    def revogar(self, decisao_id: str) -> bool:
        """Apaga uma aprovação ainda não usada. False se ela já foi executada."""
        with closing(self._conectar()) as con, con:
            con.execute("DELETE FROM aprovacoes WHERE decisao_id = ? AND usada = 0", (decisao_id,))
        return self.pedido_de(decisao_id) is None

    def pedidos(self) -> list[tuple[str, str, str]]:
        with closing(self._conectar()) as con:
            return con.execute("SELECT decisao_id, titular, acao FROM pedidos").fetchall()
