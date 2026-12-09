# Visão geral: o que está implementado e o que é desenho

Ponto de partida da documentação.

## Estado de cada parte
| Parte | Situação | Onde ver |
|---|---|---|
| Pipeline RAG com controle de acesso e fontes | **Implementado** | [pipeline](rag_pipeline.md), [notebook 03](../../notebooks/03_pipeline_rag.ipynb) |
| Grafo com 3 agentes (conta, cartão, suporte) | **Implementado** | [grafo](grafo.md), [notebook 04](../../notebooks/04_multiagente.ipynb) |
| Decisão humana em crédito e fraude | **Implementado** (aprovador simulado) | [HITL](hitl.md) |
| Interface Gradio | **Implementado** (local) | [evidências](../evidencias/execucao.md) |
| Testes automatizados | **Implementado** | [evidências](../evidencias/execucao.md#4-testes-automatizados) |
| BFA, agentes como serviços, A2A, MCP e Agent Cards | **Implementado** em localhost, no modo distribuído (opcional) | [multiagente](multiagente.md), [protocolos](protocolos_a2a_mcp.md) |
| API Gateway e balanceador | Só desenho | [multiagente](multiagente.md) |
| Autenticação de usuários e do aprovador | Não existe: tokens fixos e código simulado | — |

## Duas visões
- **Modo local (padrão):** um processo Python, com dados fictícios. É o que foi entregue no curso.
- **Modo distribuído (opcional):** a mesma lógica em BFA, três agentes e servidor MCP, em localhost. Está longe de produção: sem autenticação real, TLS ou balanceamento.

## Decisões que valem
- RAG em vez de fine-tuning ([ADR-001](ADR-001-rag-vs-finetuning.md)).
- Embeddings locais e ChromaDB ([ADR-002](ADR-002-embeddings.md)).
- Metadados, chunking e filtro de acesso antes do modelo ([ADR-003](ADR-003-metadados.md)).
- Nada de crédito ou fraude é aprovado sem uma pessoa; na dúvida ou em falha, nada é executado ([HITL](hitl.md)).
- LLM `gemini-3.5-flash-lite`, configurado em [`src/config.py`](../../src/config.py).

## Limites conhecidos
- O reconhecimento de pedidos sensíveis em texto livre não é garantido.
- Em 3 de 30 pedidos sensíveis medidos, a orientação ainda veio como "não encontrei": frases informais ou com erro de digitação ([resultados](../avaliacao/resultados.md#orientação-nos-pedidos-sensíveis-corrigida-em-2026-12-09)).
- A avaliação é preliminar: uma rodada e amostra pequena ([resultados](../avaliacao/resultados.md)). Ela ainda não foi repetida depois do modo distribuído.
- A modal de erro mostra o texto técnico a quem usa a interface; fora de um protótipo local, o certo seria um código de referência.
- No modo local, as solicitações ficam em memória e se perdem ao reiniciar; no distribuído, ficam em SQLite.
- No modo distribuído, se um agente cair logo após o servidor MCP executar, a pendência continua aberta até a decisão ser repetida.
