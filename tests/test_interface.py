import urllib.request

from app import codigo_valido, criar_interface


def test_codigo_do_aprovador(monkeypatch):
    monkeypatch.setenv("APPROVER_CODE", "")
    assert not codigo_valido("")  # sem código configurado, o painel fica fechado
    monkeypatch.setenv("APPROVER_CODE", "abc")
    assert codigo_valido("abc") and not codigo_valido("abd") and not codigo_valido(None)


def test_interface_sobe_so_em_localhost(atendimento):
    interface = criar_interface(atendimento)
    interface.launch(server_name="127.0.0.1", share=False, prevent_thread_lock=True, quiet=True)
    try:
        assert interface.share_url is None
        assert urllib.request.urlopen(interface.local_url, timeout=10).status == 200
    finally:
        interface.close()
