"""Modal de erro das duas interfaces: mensagem amigável, erro técnico copiável e botão de fechar."""

import gradio as gr

from src.llm import codigo_http

CSS = """
.modal-erro { position: fixed !important; inset: 0; z-index: 1000; background: rgba(0, 0, 0, .55);
  align-items: center; justify-content: center; padding: 16px; }
.modal-caixa { flex-grow: 0 !important; width: min(560px, 100%) !important; max-height: 90vh; overflow: auto;
  background: var(--body-background-fill); border-radius: var(--radius-lg); padding: 20px; }
"""


def mensagem_amigavel(erro: str) -> str:
    codigo = codigo_http(Exception(erro.split(":")[0]))
    if codigo == 429:
        texto = "Atingimos o limite de uso do serviço de inteligência artificial. Aguarde cerca de um minuto e tente de novo."
    elif (codigo and codigo >= 500) or "timeout" in erro.lower():
        texto = "O serviço está instável ou demorou demais para responder. Tente de novo em instantes."
    else:
        texto = "Algo deu errado ao processar sua mensagem. Tente de novo ou procure o atendimento humano do Bytebank."
    return f"### Ops, não deu certo desta vez\n{texto}"


def criar_modal() -> tuple[gr.Textbox, callable]:
    """Devolve o campo que recebe o erro técnico e a função que liga a abertura a um evento."""
    privado = {"api_visibility": "private"}
    with gr.Column(visible=False, elem_classes="modal-erro") as fundo:
        with gr.Column(elem_classes="modal-caixa"):
            aviso = gr.Markdown()
            campo = gr.Textbox(label="Error", lines=5, max_lines=10, interactive=False)
            with gr.Row():
                copiar = gr.Button("Copy")
                fechar = gr.Button("Entendi", variant="primary")
    copiar.click(None, campo, None, js="(erro) => { navigator.clipboard.writeText(erro); }", **privado)
    fechar.click(lambda: gr.Column(visible=False), None, fundo, **privado)

    def abrir(erro):
        return gr.Column(visible=bool(erro)), mensagem_amigavel(erro) if erro else ""

    def ligar(evento) -> None:
        evento.then(abrir, campo, [fundo, aviso], **privado)

    return campo, ligar
