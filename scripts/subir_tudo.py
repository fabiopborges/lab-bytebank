"""Sobe o modo distribuído inteiro e derruba tudo junto (Ctrl+C). Rodar: python scripts/subir_tudo.py"""

import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import config  # noqa: E402,F401  (carrega o .env)

OBRIGATORIAS = ("GOOGLE_API_KEY", "APPROVER_CODE", "BYTEBANK_MCP_TOKENS", "BYTEBANK_A2A_TOKEN", "BYTEBANK_USUARIOS")


def servicos(porta_interface: int) -> list[tuple[str, int, list[str]]]:
    """Na ordem de subida: nome, porta e argumentos do Python."""
    agentes = [
        (f"agente {nome}", porta, ["-m", "src.a2a_agentes.servidor", nome])
        for nome, porta in (("conta", 8101), ("cartao", 8102), ("suporte", 8103))
    ]
    return [
        ("servidor MCP", 8100, ["-m", "src.servidor_mcp.servidor"]),
        *agentes,
        ("BFA", 8200, ["-m", "src.bfa.servidor"]),
        ("interface", porta_interface, ["app.py"]),
    ]


def faltando(ambiente) -> list[str]:
    return [nome for nome in OBRIGATORIAS if not ambiente.get(nome)]


def ocupadas(portas: list[int]) -> list[int]:
    """Porta tomada por outro programa receberia mensagens e tokens destinados a nós."""
    tomadas = []
    for porta in portas:
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", porta))
            except OSError:
                tomadas.append(porta)
    return tomadas


def esperar(porta: int, processo: subprocess.Popen, limite_s: float = 180) -> bool:
    fim = time.monotonic() + limite_s
    while time.monotonic() < fim and processo.poll() is None:
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=1):
                return True
        except OSError:
            time.sleep(0.3)
    return False


def main() -> int:
    if ausentes := faltando(os.environ):
        print(f"Preencha no .env (veja .env.example): {', '.join(ausentes)}")
        return 1
    lista = servicos(int(os.getenv("GRADIO_SERVER_PORT") or 7860))
    if tomadas := ocupadas([porta for _, porta, _ in lista]):
        print(f"Porta(s) já em uso: {tomadas}. Nada foi iniciado.")
        return 1

    ambiente = {**os.environ, "BYTEBANK_MODO": "distribuido", "GRADIO_SERVER_PORT": str(lista[-1][1])}
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    processos: list[tuple[str, subprocess.Popen]] = []
    try:
        for nome, porta, argumentos in lista:
            processo = subprocess.Popen([sys.executable, *argumentos], cwd=RAIZ, env=ambiente)
            processos.append((nome, processo))
            if not esperar(porta, processo):
                print(f"{nome} não subiu na porta {porta}. Encerrando.")
                return 1
            print(f"{nome} no ar ({porta})", flush=True)
        print(f"Pronto: http://127.0.0.1:{lista[-1][1]}  (Ctrl+C encerra)", flush=True)
        while all(p.poll() is None for _, p in processos):
            time.sleep(1)
        print(f"{next(n for n, p in processos if p.poll() is not None)} parou. Encerrando.")
        return 1
    except KeyboardInterrupt:
        return 0
    finally:
        for _, processo in reversed(processos):
            processo.terminate()
        for _, processo in processos:
            try:
                processo.wait(10)
            except subprocess.TimeoutExpired:
                processo.kill()


if __name__ == "__main__":
    sys.exit(main())
