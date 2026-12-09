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
57 passed, 1 warning
```

| Arquivo | Testes | O que cobre |
|---|---|---|
| `test_atendimento.py` | 19 | regra de termos, roteamento, pausa, decisão única e falhas |
| `test_acesso.py` | 32 | filtro por perfil, re-ranking, abstenção e carga dos dados |
| `test_llm.py` | 3 | repetição só em erro passageiro |
| `test_interface.py` | 2 | interface e código do aprovador |
| `test_avaliacao.py` | 1 | rotina de avaliação |

Os testes usam um modelo simulado: verificam o comportamento do código, não a qualidade das respostas. A qualidade está em [resultados da avaliação](../avaliacao/resultados.md).

## Limite observado
A camada gratuita do Gemini limita as requisições por minuto. Ao passar do limite (erro 429), a aplicação não inventa resposta: informa que não foi possível processar e indica o atendimento humano.
