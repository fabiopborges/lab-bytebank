"""Interface Gradio do modo distribuído: cliente HTTP do BFA, sem grafo nem índice."""

import threading

import gradio as gr
import httpx

from src import modal
from src.llm import detalhe

FORA = "Não foi possível falar com o atendimento agora. Procure o atendimento humano do Bytebank."
COLUNAS_FONTES = ["id", "dominio", "secao", "nivel_acesso"]
COLUNAS = ["protocolo", "tipo", "mensagem", "criada_em", "estado", "operacoes"]
OPERACOES = ["nenhuma", "solicitar_cartao", "solicitar_credito", "registrar_contestacao", "criar_conta"]


class ClienteBFA:
    def __init__(self, url: str):
        self.url = url.rstrip("/")
        self.falha = threading.local()

    def _chamar(self, metodo: str, caminho: str, cabecalhos: dict, corpo: dict | None = None):
        """(dados, None) ou (None, mensagem para a tela). A falha técnica fica em `self.falha`."""
        try:
            resposta = httpx.request(metodo, self.url + caminho, headers=cabecalhos, json=corpo, timeout=180)
            if resposta.status_code == 401:
                return None, "Acesso negado: confira o token ou o código."
            return resposta.raise_for_status().json(), None
        except (httpx.HTTPError, ValueError, UnicodeEncodeError) as erro:
            self.falha.texto = detalhe(erro)
            return None, FORA

    @staticmethod
    def _usuario(token: str) -> dict:
        return {"Authorization": f"Bearer {token.strip()}"} if (token or "").strip() else {}

    def perguntar(self, mensagem: str, token: str):
        if not (mensagem or "").strip():
            return "Escreva uma mensagem.", "", [], ""
        self.falha.texto = ""
        saida, erro = self._chamar("POST", "/atendimento", self._usuario(token), {"mensagem": mensagem.strip()[:1000]})
        if erro:
            return erro, "", [], self.falha.texto
        intencao = f"{saida['classificacao'] or 'não identificada'} (ação sensível: {saida['acao_sensivel']})"
        return saida["texto_tela"], intencao, [[f[c] for c in COLUNAS_FONTES] for f in saida["fontes"]], saida["erro_tecnico"]

    def situacao(self, protocolo: str, token: str) -> str:
        caminho = f"/protocolos/{_seguro(protocolo)}"
        saida, erro = self._chamar("GET", caminho, self._usuario(token))
        return erro or saida["situacao"]

    def listar(self, codigo: str):
        saida, erro = self._chamar("GET", "/aprovacoes", {"X-Codigo-Aprovador": codigo or ""})
        if erro:
            return erro, []
        linhas = [[", ".join(p[c]) if c == "operacoes" else p[c] for c in COLUNAS] for p in saida]
        return f"{len(linhas)} pendência(s).", linhas

    def decidir(self, codigo: str, protocolo: str, decisao: str, operacao: str, parametro: str):
        corpo = {"decisao": decisao, "parametro": (parametro or "")[:100]}
        if decisao == "aprovada" and operacao != "nenhuma":
            corpo["acao"] = operacao
        cabecalho = {"X-Codigo-Aprovador": codigo or ""}
        saida, erro = self._chamar("POST", f"/aprovacoes/{_seguro(protocolo)}", cabecalho, corpo)
        return erro or saida["resultado"], self.listar(codigo)[1]


def _seguro(protocolo: str) -> str:
    """Só letras, números e hífen vão para o caminho da URL."""
    return "".join(c for c in (protocolo or "") if c.isalnum() or c == "-") or "vazio"


def criar_interface_distribuida(url: str, aviso: str) -> gr.Blocks:
    bfa = ClienteBFA(url)
    privado = {"api_visibility": "private"}
    with gr.Blocks(title="Bytebank — Atendimento", analytics_enabled=False) as interface:
        gr.Markdown(f"# Bytebank — atendimento sobre políticas\n{aviso}")
        token = gr.Textbox(label="Seu token de acesso (vazio = visitante, só políticas públicas)", type="password")
        with gr.Tab("Atendimento"):
            mensagem = gr.Textbox(label="Sua mensagem", max_length=1000)
            enviar = gr.Button("Enviar", variant="primary")
            resposta = gr.Textbox(label="Resposta", lines=8)
            intencao = gr.Textbox(label="Intenção detectada")
            fontes = gr.Dataframe(headers=COLUNAS_FONTES, label="Fontes", interactive=False)
            erro, ao_terminar = modal.criar_modal()
            for gatilho in (enviar.click, mensagem.submit):
                ao_terminar(gatilho(bfa.perguntar, [mensagem, token], [resposta, intencao, fontes, erro], **privado))
        with gr.Tab("Consultar protocolo"):
            numero = gr.Textbox(label="Protocolo")
            consultar = gr.Button("Consultar")
            situacao = gr.Textbox(label="Situação")
            consultar.click(bfa.situacao, [numero, token], situacao, **privado)
        with gr.Tab("Painel do aprovador"):
            codigo = gr.Textbox(label="Código do aprovador", type="password")
            atualizar = gr.Button("Listar pendências")
            tabela = gr.Dataframe(headers=COLUNAS, label="Pendências", interactive=False)
            protocolo = gr.Textbox(label="Protocolo a decidir")
            operacao = gr.Dropdown(OPERACOES, value="nenhuma", label="Operação a executar se aprovar")
            parametro = gr.Textbox(label="Parâmetro (modalidade, valor, transação ou tipo de conta)")
            with gr.Row():
                aprovar = gr.Button("Aprovar")
                recusar = gr.Button("Recusar")
            retorno = gr.Textbox(label="Resultado")
            atualizar.click(bfa.listar, codigo, [retorno, tabela], **privado)
            entradas = [codigo, protocolo, operacao, parametro]
            aprovar.click(
                lambda c, p, o, v: bfa.decidir(c, p, "aprovada", o, v), entradas, [retorno, tabela], **privado
            )
            recusar.click(
                lambda c, p, o, v: bfa.decidir(c, p, "recusada", o, v), entradas, [retorno, tabela], **privado
            )
    return interface
