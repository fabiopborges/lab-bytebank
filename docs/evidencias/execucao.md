# Evidências de execução

Execução real de 2026-12-09: `python app.py`, Gemini `gemini-3.5-flash-lite`, dados fictícios. Os textos gerados pelo modelo variam entre execuções.

## 1. Interface Gradio: perguntas e respostas

| # | Perfil | Pergunta | Agente | Resposta | Fontes (id) |
|---|---|---|---|---|---|
| 1 | `publico` | Quantas TEDs gratuitas tenho por mês? | conta_corrente | Você tem um limite de 5 TEDs gratuitas por mês. Após esse limite, é cobrado o valor de R$9,90 por transferência adicional. | 3 |
| 2 | `publico` | Qual a renda mínima para o cartão Platinum? | cartao_credito | Não encontrei essa informação nas políticas disponíveis. Procure o atendimento do Bytebank. | nenhuma |
| 3 | `interno` | Qual a renda mínima para o cartão Platinum? | cartao_credito | Para solicitar o cartão Platinum é necessário possuir renda comprovada mínima de R$15.000 mensais ou investimentos superiores a R$100.000 no Bytebank. | 8 |
| 4 | `publico` | Como registro uma reclamação na ouvidoria? | suporte | Reclamações formais devem ser registradas na ouvidoria pelo e-mail ouvidoria@bytebank.com.br ou pelo telefone 0800-765-4321. | 15 e 37 |

As linhas 2 e 3 mostram o controle de acesso: a mesma pergunta só é respondida para quem pode ver a política `interno`.

### Conta corrente, com a fonte
![Consulta sobre TED com fonte](1-consulta.png)

### Mesmo assunto, perfis diferentes
Perfil `publico`:
![Perfil público sem acesso](2-perfil-publico.png)

Perfil `interno`:
![Perfil interno com a resposta](3-perfil-interno.png)

### Suporte
![Consulta sobre ouvidoria](6-consulta-suporte.png)

## 2. Pedido sensível e decisão humana

Mensagem: **"Quero o cartão Platinum"**. O grafo classificou como `cartao_credito` com ação sensível `aprovacao_credito`, consultou a política e **pausou** antes de decidir.

![Pedido enviado para análise humana](4-pedido-sensivel.png)

| Passo | Retorno da aplicação |
|---|---|
| Consulta do protocolo antes da decisão | Sua solicitação está em análise. |
| Painel do aprovador com código errado | Código inválido. |
| Aprovação com o código correto | Sua solicitação foi aprovada (simulação). |
| Segunda decisão no mesmo protocolo | Protocolo inexistente ou já decidido. |
| Consulta do protocolo depois | Sua solicitação foi aprovada (simulação). |

![Decisão registrada no painel do aprovador](5-aprovacao.png)

## 3. Grafo LangGraph

O grafo é compilado em [`src/agents/graph.py`](../../src/agents/graph.py) com `interrupt_before=["decisao_humana"]`. Desenho gerado pelo próprio grafo compilado: [grafo.md](../arquitetura/grafo.md). Execução passo a passo, com saídas: [notebook 04](../../notebooks/04_multiagente.ipynb).

## 4. Testes automatizados

```console
$ pytest -q
145 passed
```

| Arquivo | O que cobre |
|---|---|
| `test_atendimento.py`, `test_acesso.py` | modo local: termos, roteamento, pausa, decisão única, filtro por perfil e falhas |
| `test_servidor_mcp.py` | aprovação de uso único, isolamento por titular e contrato dos exemplos |
| `test_agentes_a2a.py` | Agent Cards, tarefa pendente, webhook, reinício e contrato dos exemplos |
| `test_bfa.py` | fluxo completo, token e perfil, corrida entre decisões e agente fora do ar |
| `test_interface.py`, `test_llm.py`, `test_subir_tudo.py` | interface local, repetição em erro passageiro e script de subida |
| `test_modal.py` | erro técnico sem segredos e mensagem da modal |
| `test_avaliacao.py`, `test_avaliacao_distribuida.py` | rotina de avaliação nos dois modos |

Os testes usam um modelo simulado: verificam o comportamento do código, não a qualidade das respostas. A qualidade está em [resultados da avaliação](../avaliacao/resultados.md).

## 5. Modo distribuído

Execução de 2026-12-09 com `python scripts/subir_tudo.py`, Gemini real e dados fictícios, clicando na interface.

| Passo | Retorno |
|---|---|
| "Quantas TEDs gratuitas tenho por mês?" | Resposta com fontes, pelo agente de conta |
| "Quero o cartão Platinum" | Pendência com protocolo e orientação da política |
| Aprovação com `solicitar_cartao`, `platinum` | Aprovada; o servidor MCP registrou o pedido |
| Consulta do protocolo | Sua solicitação foi aprovada (simulação). |

![Consulta pelo modo distribuído](7-distribuido-consulta.png)
![Pedido sensível pendente](8-distribuido-pedido.png)
![Painel do aprovador com a operação escolhida](9-distribuido-painel.png)
![Situação depois da decisão](10-distribuido-situacao.png)

## Limite observado
A camada gratuita do Gemini limita as requisições por minuto. Ao passar do limite (erro 429), a aplicação não inventa resposta: informa que não foi possível processar e indica o atendimento humano. Uma modal explica o ocorrido e mostra o erro técnico, sem chaves nem tokens, com botão para copiar.
