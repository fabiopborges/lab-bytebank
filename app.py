"""Interface Gradio local. Perfil e aprovador são simulados (ver docs/arquitetura/visao-geral.md)."""

import hmac
import os
from typing import TYPE_CHECKING

import gradio as gr

from src import config, modal
from src.rag.acesso import NIVEIS

if TYPE_CHECKING:
    from src.agents.graph import Atendimento

AVISO = "**Simulação com dados fictícios. Não informe dado pessoal real:** a mensagem é enviada a um serviço externo."
COLUNAS_FONTES = ["id", "dominio", "secao", "nivel_acesso"]
COLUNAS_PENDENTES = ["protocolo", "tipo", "mensagem", "criada_em"]


def codigo_valido(codigo: str) -> bool:
    esperado = os.getenv("APPROVER_CODE", "")
    return bool(esperado) and hmac.compare_digest((codigo or "").encode(), esperado.encode())


def criar_interface(atendimento: "Atendimento") -> gr.Blocks:
    def perguntar(mensagem, perfil):
        if not (mensagem or "").strip():
            return "Escreva uma mensagem.", "", [], ""
        saida = atendimento.atender(mensagem.strip(), perfil)
        intencao = f"{saida['classificacao'] or 'não identificada'} (ação sensível: {saida['acao_sensivel']})"
        return saida["texto_tela"], intencao, [[f[c] for c in COLUNAS_FONTES] for f in saida["fontes"]], saida["erro_tecnico"]

    def listar(codigo):
        if not codigo_valido(codigo):
            return "Código inválido.", []
        pendentes = atendimento.registro.pendentes()
        return f"{len(pendentes)} pendência(s).", [[p[c] for c in COLUNAS_PENDENTES] for p in pendentes]

    def decidir(codigo, protocolo, decisao):
        if not codigo_valido(codigo):
            return "Código inválido.", []
        resultado = atendimento.decidir((protocolo or "").strip(), decisao)
        return resultado, listar(codigo)[1]

    privado = {"api_visibility": "private"}
    with gr.Blocks(title="Bytebank — Atendimento", analytics_enabled=False) as interface:
        gr.Markdown(f"# Bytebank — atendimento sobre políticas\n{AVISO}")
        with gr.Tab("Atendimento"):
            perfil = gr.Radio(list(NIVEIS), value="publico", label="Perfil (simulado)")
            mensagem = gr.Textbox(label="Sua mensagem", max_length=1000)
            enviar = gr.Button("Enviar", variant="primary")
            resposta = gr.Textbox(label="Resposta", lines=8)
            intencao = gr.Textbox(label="Intenção detectada")
            fontes = gr.Dataframe(headers=COLUNAS_FONTES, label="Fontes", interactive=False)
            erro, ao_terminar = modal.criar_modal()
            for gatilho in (enviar.click, mensagem.submit):
                ao_terminar(gatilho(perguntar, [mensagem, perfil], [resposta, intencao, fontes, erro], **privado))
        with gr.Tab("Consultar protocolo"):
            numero = gr.Textbox(label="Protocolo")
            consultar = gr.Button("Consultar")
            situacao = gr.Textbox(label="Situação")
            consultar.click(atendimento.situacao, numero, situacao, **privado)
        with gr.Tab("Painel do aprovador"):
            codigo = gr.Textbox(label="Código do aprovador", type="password")
            atualizar = gr.Button("Listar pendências")
            tabela = gr.Dataframe(headers=COLUNAS_PENDENTES, label="Pendências", interactive=False)
            protocolo = gr.Textbox(label="Protocolo a decidir")
            with gr.Row():
                aprovar = gr.Button("Aprovar")
                recusar = gr.Button("Recusar")
            retorno = gr.Textbox(label="Resultado")
            atualizar.click(listar, codigo, [retorno, tabela], **privado)
            aprovar.click(lambda c, p: decidir(c, p, "aprovada"), [codigo, protocolo], [retorno, tabela], **privado)
            recusar.click(lambda c, p: decidir(c, p, "recusada"), [codigo, protocolo], [retorno, tabela], **privado)
    return interface


def main() -> None:
    config.configurar_log()
    modo = os.getenv("BYTEBANK_MODO") or "local"
    if modo == "local":
        from src.agents.graph import criar_atendimento

        interface = criar_interface(criar_atendimento())
    elif modo == "distribuido":  # a interface só fala HTTP com o BFA
        from src.bfa.interface import criar_interface_distribuida

        interface = criar_interface_distribuida(os.getenv("BYTEBANK_BFA_URL") or "http://127.0.0.1:8200", AVISO)
    else:
        raise SystemExit("BYTEBANK_MODO deve ser local ou distribuido")
    interface.launch(
        server_name="127.0.0.1",
        share=False,
        show_error=False,
        footer_links=[],
        run_history=False,
        enable_monitoring=False,
        mcp_server=False,
        css=modal.CSS,
    )


if __name__ == "__main__":
    main()
