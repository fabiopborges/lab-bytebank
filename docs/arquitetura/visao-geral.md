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
| BFA, API Gateway e agentes como serviços | Só desenho | [multiagente](multiagente.md) |
| A2A, MCP e Agent Cards | BFA, agentes A2A e servidor MCP implementados em localhost, no modo distribuído (opcional) | [protocolos](protocolos_a2a_mcp.md) |
| Autenticação de usuários e do aprovador | Não existe: perfil e código são simulados | — |

## Duas visões
- **Protótipo:** um processo Python local, com dados fictícios. É o que o código executa.
- **Visão-alvo:** como o atendimento seria distribuído em um banco. É documento, não código.

## Decisões que valem
- RAG em vez de fine-tuning ([ADR-001](ADR-001-rag-vs-finetuning.md)).
- Embeddings locais e ChromaDB ([ADR-002](ADR-002-embeddings.md)).
- Metadados, chunking e filtro de acesso antes do modelo ([ADR-003](ADR-003-metadados.md)).
- Nada de crédito ou fraude é aprovado sem uma pessoa; na dúvida ou em falha, nada é executado ([HITL](hitl.md)).
- LLM `gemini-3.5-flash-lite`, configurado em [`src/config.py`](../../src/config.py).

## Limites conhecidos
- O reconhecimento de pedidos sensíveis em texto livre não é garantido.
- Em 3 de 30 pedidos sensíveis medidos, a orientação ainda veio como "não encontrei": frases informais ou com erro de digitação ([resultados](../avaliacao/resultados.md#orientação-nos-pedidos-sensíveis-corrigida-em-2026-12-09)).
- A avaliação é preliminar: uma rodada e amostra pequena ([resultados](../avaliacao/resultados.md)).
- As solicitações ficam em memória e se perdem ao reiniciar.
