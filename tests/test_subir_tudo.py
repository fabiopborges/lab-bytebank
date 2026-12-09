import socket

from scripts import subir_tudo


def test_recusa_porta_ocupada():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        porta = s.getsockname()[1]
        assert subir_tudo.ocupadas([porta]) == [porta]
    assert subir_tudo.ocupadas([porta]) == []


def test_exige_as_variaveis(monkeypatch, capsys):
    for nome in subir_tudo.OBRIGATORIAS:
        monkeypatch.delenv(nome, raising=False)
    assert subir_tudo.main() == 1
    assert "BYTEBANK_A2A_TOKEN" in capsys.readouterr().out
