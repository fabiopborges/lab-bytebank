# Estimativa de Custo: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto").
- **Insumos:** `infraestrutura v1 (desenho v1 / PRD v1.0)`; `desenho v1`; `entendimento v1`; preços consultados em 2026-12-08 (seção 8).
- **Citação por outros agentes:** `custo v1 (infraestrutura v1)`.

## 1. Resumo

- Escopo: só o protótipo local (visão A), no projeto inteiro (~12-15 dias). Não é custo mensal.
- Infraestrutura: **US$ 0**. O único custo variável é a API de LLM e, se proprietária, a de embeddings.
- Volume base: **US$ 0,20** (referência OpenAI) a **US$ 0,82** (referência Gemini pago). Na camada gratuita do Gemini, US$ 0, sujeito a cota.
- Desembolso real na OpenAI: compra mínima de crédito de **US$ 5** (créditos expiram em 1 ano), acima do consumo estimado.
- O que mais pesa: **re-ranking e geração** (cerca de 60% do consumo nas duas referências), depois o LLM-juiz (cerca de 20%). Embeddings são irrelevantes.

**Premissa de modelos:** a escolha é de IA e ML, que roda em paralelo. As referências são `gpt-6-luna` + `text-embedding-3-small` e `gemini-3.5-flash-lite` + `gemini-embedding-2`. Elas servem ao cálculo e não são recomendação de modelo.

## 2. Premissas de volume e tokens (estimadas, não medidas)

| Chamada | Entrada (tokens) | Saída (tokens) |
|---|---|---|
| Classificação (P2) | 400 | 30 |
| Re-ranking, 8 trechos em 1 chamada (P4) | 1.100 | 150 |
| Geração, 4 trechos (P4) | 700 | 250 |
| Resposta sem RAG (P9) | 60 | 250 |
| LLM-juiz, por resposta (P9) | 1.000 | 150 |

- Pergunta no app: 3 chamadas ao LLM (2.200 de entrada, 430 de saída) e 1 embedding. A síntese não usa LLM.
- Rodada de avaliação (8 pares): 40 chamadas (8 re-ranking, 8 geração, 8 sem RAG, 16 julgamentos, pois julga com e sem RAG).
- Ingestão: ~56 trechos (50 mais as linhas `restrito`, número suposto) de ~100 tokens.

**Volume base do projeto:** 200 perguntas no app (desenvolvimento, testes de acesso e demonstração), 15 rodadas de avaliação (inclui 300/500/800), 150 classificações de teste de intenção (30 perguntas x 5), 20 ingestões. Total: **1.350 chamadas, 0,96 M tokens de entrada e 0,20 M de saída**. Cenário alto: 5 vezes o base.

## 3. Custo por componente (volume base, US$)

### 3.1 Infraestrutura

| Componente | Onde roda | Custo |
|---|---|---|
| P1 a P5 (interface, grafo, especialistas, consulta, decisão humana) | Processo local | 0 |
| P6 snapshot | Memória | 0 |
| P7 ingestão, P8 ChromaDB | Local (ou Colab gratuito para P7) | 0 |
| P9 avaliação | Local ou Colab gratuito | 0 |
| CSVs e repositório | Arquivos versionados | 0 |

Não inclui a máquina da autora nem energia (I-S2).

### 3.2 APIs

| Componente / etapa | Chamadas | Tokens entrada / saída (mil) | `gpt-6-luna` | `gemini-3.5-flash-lite` | `gemini-3.8-flash` (comparação) |
|---|---|---|---|---|---|
| P2 classificação | 350 | 140 / 10,5 | 0,019 | 0,068 | 0,144 |
| P4 re-ranking (app e avaliação) | 320 | 352 / 48 | 0,059 | 0,226 | 0,444 |
| P4 geração (app e avaliação) | 320 | 224 / 80 | 0,062 | 0,267 | 0,468 |
| P9 resposta sem RAG | 120 | 7,2 / 30 | 0,016 | 0,077 | 0,118 |
| P9 LLM-juiz | 240 | 240 / 36 | 0,042 | 0,162 | 0,315 |
| P4 e P7 embeddings (~0,12 M tokens) | - | 122 / 0 | 0,002 | 0,024 | 0,024 |
| **Total** | **1.350** | | **0,20** | **0,82** | **1,51** |

A coluna `gemini-3.8-flash` usa o preço válido até 2026-12-31. A partir de 2027-01-01 o preço de LLM dobra.

**Se o juiz usar um modelo mais forte** (troca só a linha do juiz): `gpt-6.1-terra` US$ 0,42; `gpt-6.2-sol` US$ 0,84.

## 4. Comparação entre fornecedores

Não há provedor de cloud a comparar na visão A. A comparação é entre as APIs.

### 4.1 LLM (preço de lista, camada padrão, US$)

| Modelo | Entrada / saída por 1 M | Base | Alto (5x) | Base com saída 4x | Observação |
|---|---|---|---|---|---|
| `gemini-2.5-flash-lite` | 0,10 / 0,40 | 0,18 | 0,89 | 0,42 | Sem data de desligamento anunciada |
| `gpt-6-luna` | 0,10 / 0,50 | 0,20 | 0,99 | 0,51 | |
| `gpt-4o-mini` (citado no PRD) | 0,15 / 0,60 | 0,27 | 1,34 | n/a | Continua na tabela oficial |
| `gpt-5.4-nano` | 0,20 / 1,25 | 0,45 | 2,24 | 1,22 | |
| `gemini-3.1-flash-lite` | 0,25 / 1,50 | 0,55 | 2,74 | 1,47 | Desligamento a partir de 2027-05-07 |
| `gemini-3.5-flash-lite` | 0,30 / 2,50 | 0,80 | 4,00 | 2,33 | |
| `gemini-3.8-flash` até 31/12/2026 | 0,75 / 3,75 | 1,49 | 7,44 | 3,79 | |
| `gemini-3.8-flash` a partir de 01/01/2027 | 1,50 / 7,50 | 2,98 | 14,89 | 7,58 | |

"Saída 4x" é a sensibilidade para tokens de raciocínio, cobrados como saída (o Gemini declara isso na tabela; para os modelos GPT é suposição). O fator 4 é arbitrado: medir o uso real nas primeiras chamadas.

### 4.2 Embeddings

| Modelo | Preço por 1 M tokens | Custo no volume base |
|---|---|---|
| HuggingFace local | 0 (usa CPU e download inicial) | 0 |
| `text-embedding-3-small` | 0,02 | 0,002 |
| `text-embedding-3-large` | 0,13 | 0,016 |
| `gemini-embedding-001` (desligamento a partir de 2028-05-14) | 0,15 | 0,018 |
| `gemini-embedding-2` | 0,20 | 0,024 |

Custo não diferencia a escolha de embeddings. O critério é sensibilidade dos dados e qualidade em português.

### 4.3 Camada gratuita: o limite é a cota, não o preço

| Item | Situação |
|---|---|
| Gemini Flash-Lite (3.5 e 3.1) | ~15 por minuto e 500 por dia. **Não oficial** (fontes de terceiros; varia por projeto) |
| Efeito estimado | ~166 perguntas ou 12 rodadas de avaliação por dia; uma rodada leva ao menos ~3 min |
| Gemini 3.8 Flash | ~5 por minuto e **20 por dia** (não oficial): ~6 perguntas por dia, e uma rodada de 40 chamadas não cabe em um dia |
| Uso dos dados | No gratuito, o Google usa o conteúdo para melhorar produtos; no pago, não (oficial). Só dados fictícios (R3) |
| Embeddings Gemini | Gratuitos na camada gratuita; cota não verificada |
| OpenAI | Não considerar camada gratuita: não há crédito garantido (fontes secundárias) |

Conferir a cota da própria conta no AI Studio antes de depender dela. Tratar o erro de cota com espera e repetição (infraestrutura §2: sem resposta sem fonte).

## 5. Licenciamento e terceiros (separado da infraestrutura)

| Item | Custo | Ressalva |
|---|---|---|
| Python, LangChain, LangGraph, ChromaDB, Gradio, Pydantic | 0 de licença | Uso local de código aberto; sem serviços pagos associados (ex.: observabilidade hospedada) |
| Modelo HuggingFace, se escolhido | 0 | A licença depende do modelo: conferir |
| Colab, GitHub (repositórios e Pages), Google Sheets | 0 nas camadas gratuitas | Não verificado nesta execução |
| draw.io | 0 | Não verificado nesta execução |
| API de LLM e embeddings | Seção 3.2 | Valores sem impostos, IOF e câmbio |

## 6. Total

| Parcela | OpenAI pago | Gemini pago | Gemini gratuito |
|---|---|---|---|
| Infraestrutura | 0 | 0 | 0 |
| Licenciamento | 0 | 0 | 0 |
| LLM | 0,20 | 0,80 | 0 |
| Embeddings | 0,002 | 0,024 | 0 |
| **Consumo (base)** | **US$ 0,20** | **US$ 0,82** | **US$ 0** |
| Desembolso mínimo | US$ 5 | Mínimo da conta paga não verificado | 0 |

O pior caso calculado (`gemini-3.8-flash` em preço de 2027, volume 5x e saída 4x) é de cerca de US$ 38. Definir um limite de gasto na conta do provedor.

**Projeção no tempo:** não se aplica. Base fixa, sem retenção nem crescimento declarados. Referência unitária por 1.000 perguntas (sem embeddings nem avaliação): `gpt-6-luna` US$ 0,44; `gemini-3.5-flash-lite` US$ 1,74; `gemini-3.8-flash` US$ 3,26 (US$ 6,53 em 2027).

## 7. Visão-alvo: não estimada

Falta, para estimar: perguntas por período e pico; tamanho real da base e frequência de atualização; casos sensíveis por período; usuários simultâneos; metas de latência e disponibilidade; retenção de snapshots, histórico e decisões; residência de dados (afeta preço de região e de API); provedor de cloud e ambiente que o banco já opera. Os custos a levantar então: contêineres (T1, T3, T5 a T10, T12, T15), gateway e balanceador (T2), volume do índice (T11), MongoDB gerenciado (T13, T14), tráfego, logs, LLM e embeddings. Nada disso foi precificado.

## 8. Suposições, trade-offs, encaminhamentos e fontes

| ID | Suposição | Trade-off ou risco |
|---|---|---|
| C-S1 | Volumes e tokens da seção 2 | Não medidos; o cenário 5x cobre o erro. Recalibrar com o uso retornado pela API |
| C-S2 | Mesmo modelo para classificação, re-ranking, geração e juiz | Simplifica o cálculo; juiz distinto está na seção 3.2 |
| C-S3 | Preço padrão, sem desconto de lote ou cache | Superestima um pouco |
| C-S4 | Preços de API são globais em dólar | Processamento regional no Brasil não foi precificado |

**Para IA e ML:** (a) no volume do protótipo, a diferença entre modelos pequenos é de centavos, então qualidade, cota, termos de dados e data de desligamento pesam mais; (b) `gemini-3.8-flash` na camada gratuita não comporta a avaliação; (c) evitar `gemini-3.1-flash-lite` em código novo; (d) `gemini-2.5-flash`, nome comum em tutoriais, estaria sendo redirecionado para o 3.5 Flash-Lite desde 2026-12-01 (fonte de terceiros): fixar o modelo explicitamente.

**Para Infraestrutura e Deployment:** o custo não muda nenhuma decisão.

**Fontes (consultadas em 2026-12-08)**

Oficiais:
- [OpenAI: pricing](https://developers.openai.com/api/docs/pricing)
- [OpenAI: cobrança pré-paga](https://help.openai.com/en/articles/8264644) (lida por resumo de busca)
- [Gemini API: pricing](https://aistudio.google.com/docs/pricing)
- [Gemini API: deprecations](https://aistudio.google.com/docs/deprecations)

Terceiros, não confirmadas:
- [Limites da camada gratuita do Gemini](https://www.memetik.ai/guides/gemini-api-free-tier-limits)
- [Limites por nível do Gemini](https://www.aifreeapi.com/en/posts/gemini-api-rate-limits-per-tier)
- [Redirecionamento do Gemini 2.5 Flash](https://zeroic.in/blog/gemini-2-5-flash-deprecation)
- [Camada gratuita da OpenAI](https://www.developersdigest.tech/models/free-api/openai)
