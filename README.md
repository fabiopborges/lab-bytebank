# Políticas Bytebank — atendimento multiagente com RAG e decisão humana

Protótipo de portfólio para um banco **fictício**: responde sobre políticas internas citando a fonte, respeita o nível de acesso e não aprova crédito nem fraude sem uma pessoa.

## A história
**Motivação:** quem atende ou é atendido num banco precisa de respostas rápidas e iguais para todos. Um LLM solto responde com segurança mesmo quando inventa.

**Problema:** responder pelas políticas do banco, mostrando a fonte, sem expor conteúdo interno e sem deixar a máquina decidir crédito ou fraude.

**Solução:** RAG com controle de acesso, três agentes especializados em um grafo e pausa obrigatória para decisão humana.

## Evidências de execução
![Aplicação respondendo com a fonte](docs/evidencias/1-consulta.png)

[Perguntas e respostas, controle de acesso, decisão humana e testes](docs/evidencias/execucao.md).

## Como rodar
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # preencha GOOGLE_API_KEY e APPROVER_CODE
python -m src.rag.embed       # indexa as políticas
python app.py                 # http://127.0.0.1:7860
```
Testes (sem chave): `pytest`. Avaliação (com chave): `python -m src.avaliacao.rodar`.
Notebooks das etapas 3 e 4: `python notebooks/executar.py` (sem chave usam um LLM simulado, que não mede qualidade).

## Modo distribuído (opcional)
BFA, três agentes A2A e servidor MCP, cada um em um processo.

1. No `.env`, preencher `APPROVER_CODE`, `BYTEBANK_MCP_TOKENS`, `BYTEBANK_A2A_TOKEN` e `BYTEBANK_USUARIOS` (formatos em `.env.example`) e definir `BYTEBANK_MODO=distribuido`.
2. Rodar, cada comando em um terminal:

```bash
python -m src.servidor_mcp.servidor        # porta 8100
python -m src.a2a_agentes.servidor conta   # 8101
python -m src.a2a_agentes.servidor cartao  # 8102
python -m src.a2a_agentes.servidor suporte # 8103
python -m src.bfa.servidor                 # 8200
python app.py                              # interface
```

Na interface, cada pessoa informa o token de `BYTEBANK_USUARIOS`, que define o perfil e o titular. O aprovador escolhe, no painel, a operação a executar.

## Como funciona
```mermaid
flowchart LR
  M([Mensagem + perfil]) --> C[Classifica intenção e ação sensível]
  C --> A[Agente: conta, cartão ou suporte]
  A --> R[RAG filtrado por perfil]
  R -->|dúvida| S([Resposta com fontes])
  R -->|crédito ou fraude| H[Pausa para decisão humana]
```

**Tecnologias:** Python, LangGraph, LangChain, ChromaDB, `multilingual-e5-small` (local), Gemini `gemini-3.5-flash-lite`, Gradio, Pydantic.

## Arquitetura multiagente (visão-alvo)
BFA com supervisor, A2A, MCP, snapshots e intervenção humana. **Implementada em localhost, no modo distribuído (opcional); o padrão continua sendo o modo local.** [Código do diagrama](docs/arquitetura/multiagente.md).

![Arquitetura multiagente do Bytebank](docs/arquitetura/multiagente.png)

Exemplos em JSON: [mensagens A2A e schemas MCP](docs/arquitetura/protocolos_a2a_mcp.md#exemplos-de-mensagens-a2a-e-schemas-mcp).

## O que é e o que não é
- **Só dado fictício.** A camada gratuita do Gemini usa o conteúdo enviado.
- Perfil e aprovador são **simulados**: não há autenticação.
- O modo padrão é o local. O [modo distribuído](#modo-distribuído-opcional) é uma simulação em localhost: tokens fixos, sem expiração.
- As linhas 51 a 53 (`restrito`) foram acrescentadas ao dataset do curso para testar o acesso. Como o repositório é público, são visíveis.
- O `gpt-4o-mini` do enunciado foi trocado por causa do desligamento anunciado.
- O chunking 500/100 não divide nenhuma linha deste CSV.
- Avaliação preliminar, uma rodada: 8/8 com RAG contra 2/8 sem ([resultados e ressalvas](docs/avaliacao/resultados.md)).

## Desafios e aprendizados
- Busca com filtro sempre devolve algo: para dizer "não encontrei" foi preciso um corte de relevância.
- Palavras-chave não bastam para detectar pedidos sensíveis: sozinhas, deixam passar 8 de 20 casos e marcam 4 de 7 dúvidas.
- Garantir "nada é aprovado sem pessoa" é diferente de garantir "todo pedido chega à pessoa".

## Documentação
- Comece por aqui: [visão geral](docs/arquitetura/visao-geral.md) (o que está implementado e o que é desenho)
- Execução: [evidências](docs/evidencias/execucao.md) e [avaliação](docs/avaliacao/resultados.md)
- Governança: [princípios](docs/governanca/principios_eticos.md) e [time e carreira em Y](docs/governanca/time_ia.md#carreira-em-y) ([Google Sheets](https://docs.google.com/spreadsheets/d/1inQVGN5ZOrqi_1hpYbdB5w2rd3wJXblPq5OVcGWxU-w/edit?usp=sharing))
- Arquitetura: [pipeline RAG](docs/arquitetura/rag_pipeline.md), [grafo](docs/arquitetura/grafo.md), [multiagente](docs/arquitetura/multiagente.md), [A2A e MCP](docs/arquitetura/protocolos_a2a_mcp.md), [HITL](docs/arquitetura/hitl.md), [glossário](docs/arquitetura/glossario.md) ([Google Sheets](https://docs.google.com/spreadsheets/d/e/2PACX-1vSN80cI-hCk50V8OdEjfZncJv7zfrvdLRGKUHtCHhYhDp8a3PlgN-xWblE-RD0SrFisOayVWES6IjRG/pubhtml))
- Decisões: [ADR-001](docs/arquitetura/ADR-001-rag-vs-finetuning.md), [ADR-002](docs/arquitetura/ADR-002-embeddings.md), [ADR-003](docs/arquitetura/ADR-003-metadados.md)
