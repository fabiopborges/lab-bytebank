"""Registro de pendências em memória. Cada solicitação é decidida uma única vez."""

import threading
from dataclasses import dataclass
from datetime import datetime

DECISOES = ("aprovada", "recusada")


@dataclass
class Solicitacao:
    protocolo: str
    tipo: str
    mensagem: str
    criada_em: str
    estado: str = "pendente"


class RegistroDecisoes:
    def __init__(self):
        self._itens: dict[str, Solicitacao] = {}
        self._trava = threading.Lock()

    def registrar(self, protocolo: str, tipo: str, mensagem: str) -> None:
        with self._trava:
            if protocolo in self._itens:
                raise ValueError("protocolo repetido")
            agora = datetime.now().strftime("%Y-%m-%d %H:%M")
            self._itens[protocolo] = Solicitacao(protocolo, tipo, mensagem, agora)

    def pendentes(self) -> list[dict]:
        """Só o mínimo para decidir: sem perfil, trechos ou resposta do RAG."""
        with self._trava:
            return [
                {"protocolo": s.protocolo, "tipo": s.tipo, "mensagem": s.mensagem, "criada_em": s.criada_em}
                for s in self._itens.values()
                if s.estado == "pendente"
            ]

    def decidir(self, protocolo: str, decisao: str) -> bool:
        """False se o protocolo não existe ou já foi decidido."""
        if decisao not in DECISOES:
            raise ValueError("decisão inválida")
        with self._trava:
            item = self._itens.get(protocolo)
            if item is None or item.estado != "pendente":
                return False
            item.estado = decisao
            return True

    def estado(self, protocolo: str) -> str | None:
        with self._trava:
            item = self._itens.get(protocolo)
            return item.estado if item else None
