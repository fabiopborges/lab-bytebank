"""Sobe uma aplicação ASGI real em uma porta livre de localhost."""

import socket
import threading
import time
from contextlib import contextmanager

import uvicorn


@contextmanager
def no_ar(criar_app):
    """`criar_app(base)` recebe a URL já com a porta escolhida."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    base = f"http://127.0.0.1:{porta}"
    servidor = uvicorn.Server(uvicorn.Config(criar_app(base), host="127.0.0.1", port=porta, log_level="critical"))
    linha = threading.Thread(target=servidor.run, daemon=True)
    linha.start()
    while not servidor.started:
        assert linha.is_alive(), "servidor não subiu"
        time.sleep(0.02)
    try:
        yield base
    finally:
        servidor.should_exit = True
        linha.join(5)
