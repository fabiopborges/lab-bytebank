from src.agents.graph import Classificacao
from src.llm import LLMIndisponivel, detalhe
from src.modal import mensagem_amigavel


def test_erro_tecnico_nao_leva_segredos(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "chave-secreta")
    monkeypatch.setenv("BYTEBANK_MCP_TOKENS", "token-ana=cli-001;token-bia=cli-002")
    texto = detalhe(RuntimeError("429 key=outra chave-secreta token-ana token-bia Bearer abc.def"))
    assert "429 key=[oculto] [oculto] [oculto] [oculto] Bearer [oculto]" in texto
    assert detalhe(LLMIndisponivel(texto)) == texto


def test_mensagem_segue_o_codigo():
    assert "limite de uso" in mensagem_amigavel("GoogleRateLimitError codigo=429: cota")
    assert "instável" in mensagem_amigavel("ReadTimeout codigo=None: demorou")
    assert "Algo deu errado" in mensagem_amigavel("ValueError codigo=None: x")


def test_atendimento_devolve_o_erro_so_quando_falha(atendimento):
    assert atendimento.atender("Qual a anuidade do cartão Gold?", "publico")["erro_tecnico"] == ""
    atendimento.llm.falhar = {Classificacao}
    assert "simulado" in atendimento.atender("Qual a anuidade do cartão Gold?", "publico")["erro_tecnico"]
