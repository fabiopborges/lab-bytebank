"""Servidor MCP real, por HTTP em localhost: aprovação, isolamento por titular e contrato dos exemplos."""

import asyncio
import json
import re
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx2
import pytest
import uvicorn
from mcp.client import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError

from src import config
from src.servidor_mcp.banco import Banco
from src.servidor_mcp.servidor import RECUSA, criar_servidor, ler_tokens

ANA, BIA, NOVO = "token-a", "token-b", "token-sem-conta"
TOKENS = {ANA: "cli-001", BIA: "cli-002", NOVO: "cli-999"}
PLATINUM = {"modalidade": "platinum"}


@pytest.fixture
def banco(tmp_path):
    return Banco(tmp_path / "estado.db")


@pytest.fixture
def url(banco):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    base = f"http://127.0.0.1:{porta}"
    app = criar_servidor(TOKENS, banco, base).streamable_http_app()
    servidor = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=porta, log_level="critical"))
    linha = threading.Thread(target=servidor.run, daemon=True)
    linha.start()
    while not servidor.started:
        assert linha.is_alive(), "servidor não subiu"
        time.sleep(0.02)
    yield f"{base}/mcp"
    servidor.should_exit = True
    linha.join(5)


def no_cliente(url, token, acao):
    async def rodar():
        async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}) as http:
            async with Client(streamable_http_client(url, http_client=http)) as cliente:
                return await acao(cliente)

    return asyncio.run(rodar())


def chamar(url, token, nome, argumentos):
    return no_cliente(url, token, lambda c: c.call_tool(nome, argumentos))


def ler(url, token, uri):
    return json.loads(no_cliente(url, token, lambda c: c.read_resource(uri)).contents[0].text)


@pytest.mark.parametrize("token", ["", "errado"])
def test_sem_token_valido_nao_conecta(url, token):
    cabecalhos = {"Authorization": f"Bearer {token}"} if token else {}
    assert httpx2.post(url, json={}, headers=cabecalhos).status_code == 401


def test_sem_tokens_o_servidor_nao_sobe(banco):
    with pytest.raises(ValueError):
        criar_servidor(ler_tokens(""), banco)


@pytest.mark.parametrize(
    "nome,argumentos",
    [
        ("solicitar_cartao", PLATINUM),
        ("solicitar_credito", {"valor": 500}),
        ("registrar_contestacao", {"transacao_id": "tx-101"}),
        ("criar_conta", {"tipo": "corrente"}),
    ],
)
def test_sem_aprovacao_nada_muda(url, banco, nome, argumentos):
    saida = chamar(url, ANA, nome, {**argumentos, "decisao_id": "inventada"})
    assert saida.is_error and RECUSA in saida.content[0].text
    assert banco.pedidos() == []


@pytest.mark.parametrize(
    "nome,argumentos",
    [
        ("solicitar_cartao", PLATINUM),
        ("solicitar_credito", {"valor": 500}),
        ("registrar_contestacao", {"transacao_id": "tx-101"}),
        ("criar_conta", {"tipo": "corrente"}),
    ],
)
def test_aprovacao_executa_uma_unica_vez(url, banco, nome, argumentos):
    banco.aprovar("dec-1", "cli-001", nome, argumentos)
    pedido = {**argumentos, "decisao_id": "dec-1"}
    primeira, segunda = chamar(url, ANA, nome, pedido), chamar(url, ANA, nome, pedido)
    assert not primeira.is_error and primeira.structured_content["situacao"] == "registrado"
    assert segunda.is_error
    assert banco.pedidos() == [("dec-1", "cli-001", nome)]


@pytest.mark.parametrize(
    "token,nome,argumentos",
    [
        (BIA, "solicitar_cartao", PLATINUM),  # outro titular
        (ANA, "solicitar_cartao", {"modalidade": "gold"}),  # outro argumento
        (ANA, "criar_conta", {"tipo": "corrente"}),  # outra ação
    ],
)
def test_aprovacao_so_vale_para_o_que_foi_aprovado(url, banco, token, nome, argumentos):
    banco.aprovar("dec-1", "cli-001", "solicitar_cartao", PLATINUM)
    assert chamar(url, token, nome, {**argumentos, "decisao_id": "dec-1"}).is_error
    assert banco.pedidos() == []


def test_usos_simultaneos_registram_um_pedido(banco):
    banco.aprovar("dec-1", "cli-001", "solicitar_cartao", PLATINUM)
    with ThreadPoolExecutor(8) as grupo:
        saidas = list(grupo.map(lambda _: banco.executar("dec-1", "cli-001", "solicitar_cartao", PLATINUM), range(8)))
    assert len([s for s in saidas if s]) == 1


def test_aprovacao_sobrevive_a_reinicio(banco):
    banco.aprovar("dec-1", "cli-001", "solicitar_cartao", PLATINUM)
    assert Banco(banco.caminho).executar("dec-1", "cli-001", "solicitar_cartao", PLATINUM)


@pytest.mark.parametrize(
    "argumentos",
    [
        {"modalidade": "platinum", "titular": "cli-002"},  # argumento a mais
        {"modalidade": "black"},
    ],
)
def test_argumento_fora_do_schema_nao_consome_aprovacao(url, banco, argumentos):
    banco.aprovar("dec-1", "cli-001", "solicitar_cartao", PLATINUM)
    assert chamar(url, ANA, "solicitar_cartao", {**argumentos, "decisao_id": "dec-1"}).is_error
    assert banco.pedidos() == []


@pytest.mark.parametrize("valor", [0, -10, "nan", "inf"])
def test_valor_de_credito_invalido_e_recusado(url, banco, valor):
    assert chamar(url, ANA, "solicitar_credito", {"valor": valor, "decisao_id": "dec-1"}).is_error


def test_nao_contesta_transacao_de_outra_pessoa(url, banco):
    banco.aprovar("dec-1", "cli-001", "registrar_contestacao", {"transacao_id": "tx-201"})
    saida = chamar(url, ANA, "registrar_contestacao", {"transacao_id": "tx-201", "decisao_id": "dec-1"})
    assert saida.is_error and banco.pedidos() == []


def test_cada_titular_le_so_os_proprios_dados(url):
    assert ler(url, ANA, "bytebank://conta/saldo")["saldo"] == 1523.40
    assert ler(url, BIA, "bytebank://conta/saldo")["saldo"] == 87.15
    assert [t["id"] for t in ler(url, BIA, "bytebank://cartao/fatura")["lancamentos"]] == ["tx-201"]
    async def sem_dados(cliente):
        with pytest.raises(MCPError, match="Não há dados"):
            await cliente.read_resource("bytebank://conta/saldo")

    no_cliente(url, NOVO, sem_dados)


def test_um_prompt_por_especialista_sem_argumentos(url):
    async def acao(cliente):
        lista = (await cliente.list_prompts()).prompts
        textos = [(await cliente.get_prompt(p.name)).messages[0].content.text for p in lista]
        return lista, textos

    lista, textos = no_cliente(url, ANA, acao)
    assert [p.name for p in lista] == ["especialista_conta", "especialista_cartao", "especialista_suporte"]
    assert not any(p.arguments for p in lista)
    assert all("Nunca afirme que um pedido foi aprovado" in t for t in textos)


# --- contrato: os exemplos da documentação, enviados como estão ---
def exemplos():
    texto = (config.RAIZ / "docs" / "arquitetura" / "protocolos_a2a_mcp.md").read_text(encoding="utf-8")
    return [json.loads(b) for b in re.findall(r"```json\n(.*?)```", texto, re.S)]


def pedido_do_exemplo(metodo):
    return next(e for e in exemplos() if isinstance(e, dict) and e.get("method") == metodo)


def resposta_do_exemplo(chave):
    return next(e["result"] for e in exemplos() if isinstance(e, dict) and chave in e.get("result", {}))


def enviar(url, corpo):
    parametros = corpo["params"]
    cabecalhos = {
        "Authorization": f"Bearer {ANA}",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": parametros["_meta"]["io.modelcontextprotocol/protocolVersion"],
        "Mcp-Method": corpo["method"],
    }
    if alvo := parametros.get("name") or parametros.get("uri"):
        cabecalhos["Mcp-Name"] = alvo
    resposta = httpx2.post(url, json=corpo, headers=cabecalhos)
    assert resposta.status_code == 200, resposta.text
    return resposta.json()["result"]


def test_contrato_schema_da_ferramenta(url):
    exemplo = next(e for e in exemplos() if isinstance(e, dict) and e.get("name") == "solicitar_cartao")
    real = next(
        f for f in enviar(url, {**pedido_do_exemplo("resources/read"), "method": "tools/list", "params": {
            "_meta": pedido_do_exemplo("resources/read")["params"]["_meta"]}})["tools"]
        if f["name"] == "solicitar_cartao"
    )
    assert real["description"] == exemplo["description"]
    for lado in ("inputSchema", "outputSchema"):
        assert set(real[lado]["required"]) == set(exemplo[lado]["required"])
        for campo, regra in exemplo[lado]["properties"].items():
            assert regra.items() <= real[lado]["properties"][campo].items()
    assert real["inputSchema"]["additionalProperties"] is False


def test_contrato_chamada_da_ferramenta(url, banco):
    banco.aprovar("dec-5521", "cli-001", "solicitar_cartao", PLATINUM)
    exemplo = resposta_do_exemplo("structuredContent")
    real = enviar(url, pedido_do_exemplo("tools/call"))
    assert exemplo.keys() <= real.keys()
    assert (real["resultType"], real["isError"]) == ("complete", False)
    assert real["structuredContent"]["situacao"] == exemplo["structuredContent"]["situacao"]
    assert json.loads(real["content"][0]["text"]) == real["structuredContent"]


def test_contrato_leitura_de_recurso(url):
    exemplo = resposta_do_exemplo("contents")
    real = enviar(url, pedido_do_exemplo("resources/read"))
    assert (real["cacheScope"], real["ttlMs"]) == (exemplo["cacheScope"], exemplo["ttlMs"])
    assert json.loads(real["contents"][0]["text"]) == json.loads(exemplo["contents"][0]["text"])


def test_contrato_prompt(url):
    exemplo = resposta_do_exemplo("messages")
    real = enviar(url, pedido_do_exemplo("prompts/get"))
    assert real["description"] == exemplo["description"]
    assert real["messages"][0]["role"] == exemplo["messages"][0]["role"]
