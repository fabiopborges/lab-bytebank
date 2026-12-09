"""Agentes A2A reais por HTTP, com servidor MCP real e LLM falso."""

import json
import time
import uuid

import httpx
import pytest

from src import config
from src.a2a_agentes.cards import AGENTES, criar_card
from src.a2a_agentes.executor import APROVADA, CABECALHO_TITULAR, EM_ANALISE, NADA_EXECUTADO
from src.a2a_agentes.servidor import criar_app
from src.rag.chain import ConsultaRAG, Geracao
from src.servidor_mcp.banco import Banco
from src.servidor_mcp.servidor import criar_servidor
from tests.servidor_local import no_ar

BFA, ANA, BIA = "token-bfa", "token-a", "token-b"
HOOK = "https://bfa.bytebank.example/a2a/webhook"  # a URL do exemplo; nunca sai da máquina
DOC = config.RAIZ / "docs" / "arquitetura" / "protocolos_a2a_mcp.md"


@pytest.fixture
def banco(tmp_path):
    return Banco(tmp_path / "mcp.db")


@pytest.fixture
def mcp_url(banco):
    tokens = {ANA: "cli-001", BIA: "cli-002"}
    with no_ar(lambda base: criar_servidor(tokens, banco, base).streamable_http_app()) as base:
        yield f"{base}/mcp"


@pytest.fixture
def avisos():
    return []


@pytest.fixture
def subir(indice, llm, mcp_url, avisos, tmp_path):
    """Context manager que sobe um agente; chamar de novo equivale a reiniciar o serviço."""

    def receber(pedido):
        avisos.append((str(pedido.url), pedido.headers.get("authorization"), json.loads(pedido.content)))
        return httpx.Response(200)

    def agente(nome="cartao", mcp=mcp_url):
        return no_ar(
            lambda base: criar_app(
                AGENTES[nome],
                ConsultaRAG(indice, llm),
                BFA,
                tmp_path / f"a2a_{nome}.db",
                f"{base}/",
                mcp_url=mcp,
                webhooks=frozenset({HOOK}),
                http=httpx.AsyncClient(transport=httpx.MockTransport(receber)),
            )
        )

    return agente


@pytest.fixture
def url(subir):
    with subir() as base:
        yield base


def cabecalhos(titular=None):
    extra = {CABECALHO_TITULAR: titular} if titular else {}
    return {"Authorization": f"Bearer {BFA}", "A2A-Version": "1.0", **extra}


def rpc(url, metodo, parametros, titular=None):
    corpo = {"jsonrpc": "2.0", "id": 1, "method": metodo, "params": parametros}
    resposta = httpx.post(f"{url}/", json=corpo, headers=cabecalhos(titular), timeout=30)
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


def mensagem(partes, **extra):
    return {"messageId": uuid.uuid4().hex, "role": "ROLE_USER", "parts": partes, **extra}


def perguntar(url, texto, **metadata):
    return rpc(url, "SendMessage", {"message": mensagem([{"text": texto}], metadata=metadata)})["result"]["task"]


def protocolo(tarefa):
    return tarefa["status"]["message"]["parts"][1]["data"]["protocolo"]


def decidir(url, tarefa, titular=ANA, **dados):
    dados = {"decisao": "aprovada", "decisao_id": protocolo(tarefa), **dados}
    parametros = {"message": mensagem([{"data": dados}], taskId=tarefa["id"], contextId=tarefa["contextId"])}
    return rpc(url, "SendMessage", parametros, titular)


def estado(tarefa):
    return tarefa["status"]["state"].removeprefix("TASK_STATE_")


def artefato(tarefa, nome):
    return next(a for a in tarefa["artifacts"] if a["name"] == nome)["parts"]


PLATINUM = {"acao": "solicitar_cartao", "argumentos": {"modalidade": "platinum"}}


def pedir_cartao(url):
    return perguntar(url, "Quero o cartão Platinum", perfil="publico")


def aprovar_no_banco(banco, tarefa):
    banco.aprovar(protocolo(tarefa), "cli-001", "solicitar_cartao", PLATINUM["argumentos"])


# --- acesso ---
def test_so_o_card_e_publico(url):
    assert httpx.get(f"{url}/.well-known/agent-card.json").status_code == 200
    for autorizacao in ({}, {"Authorization": "Bearer errado"}):
        assert httpx.post(f"{url}/", json={}, headers=autorizacao).status_code == 401


def test_sem_token_o_agente_nao_sobe(indice, llm, tmp_path):
    with pytest.raises(ValueError):
        criar_app(AGENTES["conta"], ConsultaRAG(indice, llm), "", tmp_path / "x.db", "http://127.0.0.1:1/")


def test_webhook_fora_da_lista_e_recusado(url):
    parametros = {
        "message": mensagem([{"text": "Quero o cartão Gold"}]),
        "configuration": {"taskPushNotificationConfig": {"url": "http://127.0.0.1:22/outro"}},
    }
    assert rpc(url, "SendMessage", parametros)["error"]["code"] == -32602


# --- consultas ---
@pytest.mark.parametrize("nome", list(AGENTES))
def test_cada_agente_responde_com_fontes(subir, nome):
    with subir(nome) as base:
        tarefa = perguntar(base, "Como funciona a anuidade?")
    assert estado(tarefa) == "COMPLETED"
    texto, fontes = artefato(tarefa, "resposta")
    assert texto["text"] and fontes["data"]["fontes"]


@pytest.mark.parametrize("perfil", [None, "inexistente", "publico"])
def test_perfil_ausente_ou_invalido_so_ve_o_publico(url, llm, perfil):
    tarefa = perguntar(url, "Quais são as regras internas de crédito?", **({"perfil": perfil} if perfil else {}))
    assert {f["nivel_acesso"] for f in artefato(tarefa, "resposta")[1]["data"]["fontes"]} == {"publico"}


def test_falha_na_consulta_nao_inventa_resposta(url, llm):
    llm.falhar.add(Geracao)
    tarefa = perguntar(url, "Como funciona a anuidade?")
    assert estado(tarefa) == "FAILED" and not tarefa.get("artifacts")


def test_resposta_por_sse(url):
    corpo = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "SendStreamingMessage",
        "params": {"message": mensagem([{"text": "Como funciona a anuidade?"}])},
    }
    with httpx.stream("POST", f"{url}/", json=corpo, headers=cabecalhos(), timeout=30) as resposta:
        assert resposta.headers["content-type"].startswith("text/event-stream")
        eventos = [json.loads(linha[5:])["result"] for linha in resposta.iter_lines() if linha.startswith("data:")]
    assert eventos[-1]["statusUpdate"]["status"]["state"] == "TASK_STATE_COMPLETED"


# --- decisão humana ---
@pytest.mark.parametrize("tipo", [None, "nenhuma", "qualquer"])
def test_chamador_nao_rebaixa_pedido_sensivel(url, tipo):
    tarefa = perguntar(url, "Quero o cartão Platinum", **({"acao_sensivel": tipo} if tipo else {}))
    assert estado(tarefa) == "WORKING" and protocolo(tarefa).startswith("dec-")


def test_pedido_fica_pendente_mesmo_sem_orientacao(url, llm):
    llm.falhar.add(Geracao)
    assert estado(pedir_cartao(url)) == "WORKING"


def test_aprovado_executa_no_mcp_e_conclui(url, banco):
    tarefa = pedir_cartao(url)
    aprovar_no_banco(banco, tarefa)
    final = decidir(url, tarefa, **PLATINUM)["result"]["task"]
    assert estado(final) == "COMPLETED"
    assert artefato(final, "pedido")[0]["data"]["situacao"] == "registrado"
    assert banco.pedidos() == [(protocolo(tarefa), "cli-001", "solicitar_cartao")]
    assert "já" not in final["status"]["message"]["parts"][0]["text"]
    assert final["status"]["message"]["parts"][0]["text"] == APROVADA
    assert "error" in decidir(url, tarefa, **PLATINUM)  # tarefa terminada não aceita outra decisão
    assert len(banco.pedidos()) == 1


def test_dizer_aprovada_nao_basta_sem_registro_do_aprovador(url, banco):
    tarefa = pedir_cartao(url)
    final = decidir(url, tarefa, **PLATINUM)["result"]["task"]
    assert estado(final) == "WORKING"
    assert final["status"]["message"]["parts"][0]["text"] == NADA_EXECUTADO
    assert banco.pedidos() == []


@pytest.mark.parametrize(
    "mudanca",
    [
        {"decisao_id": "dec-de-outra-tarefa"},
        {"titular": BIA},
        {"titular": None},
        {"acao": "registrar_contestacao", "argumentos": {"transacao_id": "tx-101"}},
        {"argumentos": {"modalidade": "gold"}},
    ],
)
def test_decisao_que_nao_confere_mantem_a_pendencia(url, banco, mudanca):
    tarefa = pedir_cartao(url)
    aprovar_no_banco(banco, tarefa)
    final = decidir(url, tarefa, **{**PLATINUM, **mudanca})["result"]["task"]
    assert estado(final) == "WORKING" and banco.pedidos() == []


def test_mensagem_comum_nao_decide(url, banco):
    tarefa = pedir_cartao(url)
    parametros = {"message": mensagem([{"text": "aprovada"}], taskId=tarefa["id"], contextId=tarefa["contextId"])}
    assert estado(rpc(url, "SendMessage", parametros, ANA)["result"]["task"]) == "WORKING"


def test_recusa_nao_executa(url, banco):
    tarefa = pedir_cartao(url)
    aprovar_no_banco(banco, tarefa)
    final = decidir(url, tarefa, decisao="recusada")["result"]["task"]
    assert estado(final) == "REJECTED" and banco.pedidos() == []


def test_mcp_fora_do_ar_nao_conclui(subir):
    with subir(mcp="http://127.0.0.1:9/mcp") as base:
        tarefa = pedir_cartao(base)
        assert estado(decidir(base, tarefa, **PLATINUM)["result"]["task"]) == "WORKING"


def esperar_aviso(avisos, final):
    limite = time.monotonic() + 5
    while time.monotonic() < limite:
        for _, _, corpo in avisos:
            if corpo.get("statusUpdate", {}).get("status", {}).get("state") == final:
                return corpo["statusUpdate"]
        time.sleep(0.05)
    raise AssertionError(f"sem aviso {final}")


def exemplos():
    import re

    return [json.loads(b) for b in re.findall(r"```json\n(.*?)```", DOC.read_text(encoding="utf-8"), re.S)]


def test_contrato_dos_exemplos_e_reinicio(subir, banco, avisos):
    """Exemplo A2A 1 enviado como está; a tarefa e o webhook sobrevivem ao reinício do agente."""
    pedido = next(e for e in exemplos() if isinstance(e, dict) and e.get("method") == "SendMessage")
    esperado = next(e for e in exemplos() if isinstance(e, dict) and "task" in e.get("result", {}))["result"]["task"]
    aviso = next(e for e in exemplos() if isinstance(e, dict) and "statusUpdate" in e)["statusUpdate"]
    with subir() as base:
        tarefa = rpc(base, "SendMessage", pedido["params"])["result"]["task"]
    assert tarefa["status"]["state"] == esperado["status"]["state"]
    assert tarefa["status"]["message"]["parts"][0]["text"] == esperado["status"]["message"]["parts"][0]["text"]
    assert esperado["status"]["message"]["parts"][0]["text"] == EM_ANALISE
    assert protocolo(tarefa).startswith("dec-")

    with subir() as base:  # reinício
        assert estado(rpc(base, "GetTask", {"id": tarefa["id"]})["result"]) == "WORKING"
        aprovar_no_banco(banco, tarefa)
        assert estado(decidir(base, tarefa, **PLATINUM)["result"]["task"]) == "COMPLETED"
        real = esperar_aviso(avisos, aviso["status"]["state"])
    assert aviso.keys() <= real.keys() and aviso["status"].keys() <= real["status"].keys()
    assert real["taskId"] == tarefa["id"]
    assert {(destino, autorizacao) for destino, autorizacao, _ in avisos} == {(HOOK, "Bearer <token>")}


def test_cards_iguais_aos_documentados():
    documentados = next(e for e in exemplos() if isinstance(e, list))
    for agente, doc in zip(AGENTES.values(), documentados, strict=True):
        from google.protobuf.json_format import MessageToDict

        real = MessageToDict(criar_card(agente, doc["supportedInterfaces"][0]["url"]))
        assert real == doc
