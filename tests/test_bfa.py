"""Ponta a ponta em localhost: interface -> BFA -> agentes A2A -> servidor MCP, com LLM falso."""

import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest

from src.a2a_agentes.cards import AGENTES
from src.a2a_agentes.servidor import criar_app as criar_agente
from src.agents.graph import ERRO, SEM_ORIENTACAO, Classificacao
from src.bfa import supervisor as modulo
from src.bfa.interface import FORA, ClienteBFA, criar_interface_distribuida
from src.bfa.pendencias import Pendencias
from src.bfa.servidor import criar_app, ler_usuarios
from src.bfa.supervisor import Supervisor
from src.rag.chain import ConsultaRAG, Geracao
from src.servidor_mcp.banco import Banco
from src.servidor_mcp.servidor import CLIENTES, criar_servidor
from tests.servidor_local import no_ar

A2A, CODIGO, ANA, BIA = "token-a2a", "codigo", "usuario-a", "usuario-b"
USUARIOS = ler_usuarios(f"{ANA}=cli-001:interno;{BIA}=cli-002")
MCP = {"mcp-a": "cli-001", "mcp-b": "cli-002"}


class Ambiente:
    """Sobe os serviços reais; `bfa()` pode ser chamado de novo para simular reinício."""

    def __init__(self, indice, llm, pasta):
        self.indice, self.llm, self.pasta = indice, llm, pasta
        self.banco = Banco(pasta / "mcp.db")
        self.agentes = {nome: "http://127.0.0.1:9/" for nome in AGENTES}
        self.webhook = ""

    def supervisor(self):
        return Supervisor(
            self.llm,
            self.agentes,
            A2A,
            {titular: token for token, titular in MCP.items()},
            self.banco,
            Pendencias(self.pasta / "bfa.db"),
            CLIENTES,
            self.webhook,
        )


@pytest.fixture
def ambiente(indice, llm, tmp_path):
    amb = Ambiente(indice, llm, tmp_path)
    llm.classificacao = ("cartao_credito", "nenhuma")

    def bfa_app(base):
        amb.webhook = f"{base}/a2a/webhook"
        amb.sup = amb.supervisor()
        return criar_app(amb.sup, USUARIOS, CODIGO)

    with no_ar(bfa_app) as url_bfa, no_ar(lambda b: criar_servidor(MCP, amb.banco, b).streamable_http_app()) as mcp:
        amb.url = url_bfa
        amb.servicos = {}
        for nome, agente in AGENTES.items():
            servico = no_ar(
                lambda base, agente=agente, nome=nome: criar_agente(
                    agente,
                    ConsultaRAG(indice, llm),
                    A2A,
                    tmp_path / f"{nome}.db",
                    f"{base}/",
                    mcp_url=f"{mcp}/mcp",
                    webhooks=frozenset({amb.webhook}),
                )
            )
            amb.agentes[nome] = servico.__enter__() + "/"
            amb.servicos[nome] = servico
        try:
            yield amb
        finally:
            for servico in amb.servicos.values():
                servico.__exit__(None, None, None)


@pytest.fixture
def cliente(ambiente):
    return ClienteBFA(ambiente.url)


def perguntar(ambiente, mensagem, token=ANA):
    cabecalhos = {"Authorization": f"Bearer {token}"} if token else {}
    return httpx.post(f"{ambiente.url}/atendimento", json={"mensagem": mensagem}, headers=cabecalhos, timeout=60).json()


def platinum(ambiente, token=ANA):
    return perguntar(ambiente, "Quero o cartão Platinum", token)["protocolo"]


def aprovar(ambiente, protocolo, acao="solicitar_cartao", parametro="platinum"):
    return ambiente.sup.decidir(protocolo, "aprovada", acao, parametro)


def test_fluxo_completo_do_cartao(ambiente, cliente):
    """Critério da fase: pergunta, pausa, aprovação, execução no MCP e aviso por webhook."""
    texto, intencao, fontes, _ = cliente.perguntar("Quero o cartão Platinum", ANA)
    assert "Nada foi aprovado" in texto and "resposta simulada" in texto and fontes
    assert "aprovacao_credito" in intencao
    _, linhas = cliente.listar(CODIGO)
    protocolo = linhas[0][0]
    assert linhas[0][5] == "solicitar_cartao" and ambiente.banco.pedidos() == []

    resultado, restantes = cliente.decidir(CODIGO, protocolo, "aprovada", "solicitar_cartao", "platinum")
    assert "aprovada" in resultado and restantes == []
    assert ambiente.banco.pedidos() == [(protocolo, "cli-001", "solicitar_cartao")]
    assert "aprovada" in cliente.situacao(protocolo, ANA)
    limite = time.monotonic() + 5
    while not ambiente.sup.pendencias.obter(protocolo)["avisado"]:
        assert time.monotonic() < limite, "webhook não chegou"
        time.sleep(0.05)


def test_pergunta_comum_vai_ao_agente_e_traz_fontes(ambiente):
    saida = perguntar(ambiente, "Como funciona a anuidade?")
    assert saida["texto_tela"] == "resposta simulada" and saida["protocolo"] is None
    assert saida["fontes"] and all(isinstance(f["id"], int) for f in saida["fontes"])


def test_perfil_vem_do_token(ambiente):
    niveis = lambda token: {f["nivel_acesso"] for f in perguntar(ambiente, "Regras internas de crédito?", token)["fontes"]}
    assert "interno" in niveis(ANA)
    assert niveis(BIA) == niveis(None) == {"publico"}


def test_token_errado_nao_vira_visitante(ambiente, cliente):
    assert "Acesso negado" in cliente.perguntar("oi", "inventado")[0]


def test_painel_exige_codigo(ambiente, cliente):
    protocolo = platinum(ambiente)
    assert "Acesso negado" in cliente.listar("errado")[0]
    assert "Acesso negado" in cliente.decidir("errado", protocolo, "aprovada", "nenhuma", "")[0]
    assert ambiente.sup.pendencias.obter(protocolo)["estado"] == "pendente"


def test_webhook_sem_segredo_e_recusado_e_aviso_nao_decide(ambiente):
    protocolo = platinum(ambiente)
    tarefa = ambiente.sup.pendencias.obter(protocolo)["tarefa_id"]
    aviso = {"statusUpdate": {"taskId": tarefa, "status": {"state": "TASK_STATE_COMPLETED"}}}
    url = f"{ambiente.url}/a2a/webhook"
    assert httpx.post(url, json=aviso).status_code == 401
    cabecalho = {"Authorization": f"Bearer {ambiente.sup.segredo_webhook}"}
    assert httpx.post(url, json=aviso, headers=cabecalho).status_code == 200
    assert ambiente.sup.pendencias.obter(protocolo)["estado"] == "pendente"


def test_decisao_unica(ambiente):
    protocolo = platinum(ambiente)
    assert "aprovada" in aprovar(ambiente, protocolo)
    assert aprovar(ambiente, protocolo) == modulo.JA_DECIDIDO
    assert ambiente.sup.decidir(protocolo, "recusada") == modulo.JA_DECIDIDO
    assert len(ambiente.banco.pedidos()) == 1


def test_aprovar_e_recusar_ao_mesmo_tempo_fica_coerente(ambiente):
    for _ in range(3):
        protocolo = platinum(ambiente)
        with ThreadPoolExecutor(2) as grupo:
            grupo.submit(aprovar, ambiente, protocolo)
            grupo.submit(ambiente.sup.decidir, protocolo, "recusada")
        executou = any(p[0] == protocolo for p in ambiente.banco.pedidos())
        assert ambiente.sup.pendencias.obter(protocolo)["estado"] == ("aprovada" if executou else "recusada")


def test_recusa_nao_executa(ambiente):
    protocolo = platinum(ambiente)
    assert "recusada" in ambiente.sup.decidir(protocolo, "recusada")
    assert ambiente.banco.pedidos() == []


@pytest.mark.parametrize(
    "acao,parametro",
    [("solicitar_cartao", "black"), ("solicitar_credito", "500"), ("registrar_contestacao", "tx-101")],
)
def test_operacao_invalida_nao_decide(ambiente, acao, parametro):
    protocolo = platinum(ambiente)
    assert aprovar(ambiente, protocolo, acao, parametro) == modulo.INVALIDA
    assert ambiente.sup.pendencias.obter(protocolo)["estado"] == "pendente"


def test_visitante_nao_executa_operacao(ambiente):
    protocolo = platinum(ambiente, token=None)
    assert aprovar(ambiente, protocolo) == modulo.INVALIDA
    assert "aprovada" in ambiente.sup.decidir(protocolo, "aprovada")
    assert ambiente.banco.pedidos() == []


def test_fraude_no_cartao_vai_para_o_suporte(ambiente):
    protocolo = perguntar(ambiente, "Não reconheço uma compra no meu cartão")["protocolo"]
    assert ambiente.sup.pendencias.obter(protocolo)["agente"] == "suporte"
    assert "aprovada" in aprovar(ambiente, protocolo, "registrar_contestacao", "tx-101")
    assert ambiente.banco.pedidos() == [(protocolo, "cli-001", "registrar_contestacao")]


@pytest.mark.parametrize(
    "mensagem,agente,operacao",
    [
        ("Quero o cartão Platinum", "cartao", "solicitar_cartao"),
        ("Preciso de um empréstimo", "conta", "solicitar_credito"),
    ],
)
def test_sem_classificacao_o_credito_ainda_chega_ao_agente_certo(ambiente, llm, mensagem, agente, operacao):
    llm.falhar.add(Classificacao)
    protocolo = perguntar(ambiente, mensagem)["protocolo"]
    assert ambiente.sup.pendencias.obter(protocolo)["agente"] == agente
    assert operacao in ambiente.sup.pendentes()[0]["operacoes"]


def test_protocolo_de_outra_pessoa_nao_aparece(ambiente, cliente):
    protocolo = platinum(ambiente)
    assert "em análise" in cliente.situacao(protocolo, ANA)
    assert cliente.situacao(protocolo, BIA) == cliente.situacao(protocolo, "") == "Protocolo não encontrado."


def test_pendencia_sobrevive_a_reinicio_do_bfa(ambiente):
    protocolo = platinum(ambiente)
    novo = ambiente.supervisor()
    assert [p["protocolo"] for p in novo.pendentes()] == [protocolo]
    assert "aprovada" in novo.decidir(protocolo, "aprovada", "solicitar_cartao", "platinum")


def test_agente_fora_do_ar_na_decisao_permite_repetir(ambiente):
    protocolo = platinum(ambiente)
    certo, ambiente.agentes["cartao"] = ambiente.agentes["cartao"], "http://127.0.0.1:9/"
    assert aprovar(ambiente, protocolo) == modulo.AGUARDANDO
    assert "em análise" in ambiente.sup.situacao(protocolo, "cli-001")
    ambiente.agentes["cartao"] = certo
    # a repetição não troca o que foi decidido
    assert "aprovada" in aprovar(ambiente, protocolo, "solicitar_cartao", "silver")
    assert ambiente.sup.pendencias.obter(protocolo)["argumentos"] == '{"modalidade": "platinum"}'
    assert len(ambiente.banco.pedidos()) == 1


def test_recusa_apos_aprovacao_nao_executada_revoga(ambiente):
    protocolo = platinum(ambiente)
    certo, ambiente.agentes["cartao"] = ambiente.agentes["cartao"], "http://127.0.0.1:9/"
    assert aprovar(ambiente, protocolo) == modulo.AGUARDANDO
    ambiente.agentes["cartao"] = certo
    assert "recusada" in ambiente.sup.decidir(protocolo, "recusada")
    assert ambiente.banco.executar(protocolo, "cli-001", "solicitar_cartao", {"modalidade": "platinum"}) is None


def test_agente_fora_do_ar_no_pedido(ambiente):
    ambiente.agentes["cartao"] = "http://127.0.0.1:9/"
    ambiente.sup._catalogo.clear()
    saida = perguntar(ambiente, "Como funciona a anuidade?")
    assert saida["texto_tela"] == ERRO and not saida["fontes"]
    sensivel = perguntar(ambiente, "Quero o cartão Platinum")  # mesmo assim chega a uma pessoa
    assert SEM_ORIENTACAO in sensivel["texto_tela"]
    assert ambiente.sup.pendentes()[0]["operacoes"] == []


def test_falhas_do_modelo(ambiente, llm):
    llm.falhar.add(Classificacao)
    assert perguntar(ambiente, "Como funciona a anuidade?")["texto_tela"] == ERRO
    llm.falhar = {Geracao}
    assert perguntar(ambiente, "Como funciona a anuidade?")["texto_tela"] == ERRO


def test_bfa_fora_do_ar_e_interface_em_localhost():
    assert ClienteBFA("http://127.0.0.1:9").perguntar("oi", "")[0] == FORA
    interface = criar_interface_distribuida("http://127.0.0.1:9", "aviso")
    interface.launch(server_name="127.0.0.1", share=False, prevent_thread_lock=True, quiet=True)
    try:
        assert interface.share_url is None
        assert urllib.request.urlopen(interface.local_url, timeout=10).status == 200
    finally:
        interface.close()
