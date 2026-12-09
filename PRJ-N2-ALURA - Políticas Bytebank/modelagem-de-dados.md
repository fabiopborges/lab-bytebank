# Modelagem de Dados: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto").
- **Insumos:** `desenho v1 (entendimento v1 / PRD v1.0 + respostas do operador de 2026-12-08)`; enunciado e CSV originais.
- **Citação por outros agentes:** `modelagem-de-dados v1 (desenho v1 / entendimento v1 / PRD v1.0)`.
- **Muda o desenho v1 em dois pontos, só na visão-alvo:** escrita do índice (M1) e consumo da decisão (M2). Ver seção 6.

Visões: **A** = protótipo local, um processo. **B** = arquitetura-alvo documental. Dono é o contexto e o componente que grava e responde pela verdade do dado.

## 1. Entidades e donos

| # | Entidade | Contexto dono | A (grava / guarda) | B (grava / guarda) | Quem mais enxerga, e como |
|---|---|---|---|---|---|
| E1 | Política (linha do CSV) | BC1 | autora / CSV | T10 / CSV versionado | BC2, pelo lote de trechos (F1) |
| E2 | Trecho indexado (texto, metadados, vetor) | **A:** BC1; **B:** BC2, como projeção de E1 (M1) | P7 / P8 | T9 / T11 | Só pela consulta (F2) |
| E3 | Regra de acesso (perfil -> níveis visíveis) | BC2 | P4 / código | T9 / código | Ninguém replica: envia `perfil` e T9 aplica |
| E4 | Consulta (pergunta, perfil, candidatos, scores, resposta, fontes) | BC2 | P4 / memória | T9 / não persiste | Chamador recebe `{resposta, source_documents[]}` |
| E5 | Atendimento (estado do supervisor e histórico) | BC3 | P2 / P6 | T3 / T14, coleção do BFA | Agentes recebem só a tarefa (F3) |
| E6 | Agent Card | BC3 | não existe | autora / T4 | T3 lê o catálogo |
| E7 | Tarefa do especialista e seu snapshot | BC4, cada agente é dono das suas | P3 / P6 | T5, T6, T7 / T14, uma coleção por agente | T3 recebe estado por A2A |
| E8 | Prompt de especialista | BC4 | P3 / código | T8 / repositório | Agentes obtêm por MCP |
| E9 | Solicitação Sensível (inclui a decisão) | BC5 | P5 / memória | T12 / T13 | API de T12 (F5, F6) |
| E10 | Conta, cartão, saldo, fatura, contestação efetivada | `x_core_bancario` (externo, fora do escopo) | não existe | simulado atrás de T8, que não persiste | Recursos e ferramentas MCP |
| E11 | Gabarito e casos rotulados | BC6 | autora / `avaliacao_qa.csv` | idem (T15) | Só a avaliação |
| E12 | Rodada de Avaliação (respostas, vereditos, tabela) | BC6 | P9 / arquivo e Markdown | T15 / idem | Leitura humana |

Em A, P6 é um único armazenamento em memória: a divisão E5, E7 e E9 é apenas lógica.

## 2. Estrutura mínima

**E1 e E2**

| Campo | Regra |
|---|---|
| `id` | Do CSV, inteiro e único. Linhas `restrito` novas a partir de 51 (H3) |
| `chunk_id` | `{id}-{n}`; neste CSV há um trecho por linha (D3) |
| `dominio` | `conta_corrente`, `cartao_credito`, `suporte`, `rh`, `seguranca` |
| `secao` | Do CSV |
| `categoria` | Um valor só: `tarifas`, `seguranca`, `abertura`, `cartao`, `rh`, `suporte` ou `geral` (sem palavra-chave; valor proposto aqui). Primeira regra que casar, em ordem fixa. Não participa do controle de acesso |
| `nivel_acesso` | `publico`, `interno`, `restrito`. Valor ausente ou desconhecido **aborta a carga** |

- A coleção registra o `modelo_embeddings`; consulta com modelo diferente falha (W6).
- Reindexar é **recriar a coleção inteira**, para não sobrar trecho removido ou com nível antigo.
- `source_documents[]`: `{id, dominio, secao, nivel_acesso}` (desenho, etapa 10).

**E5 e E7:** campos do estado do desenho (seção 4), mais `thread_id`. Em A, **um `thread_id` novo por mensagem**: atende "perfil fixo por execução" sem lógica extra, ao custo de não haver memória de conversa. Em B, o histórico é chaveado por `pessoa_id` + `perfil`.

**E9**

| Campo | Uso |
|---|---|
| `decisao_id` | Identificador |
| `tipo` | `aprovacao_credito` ou `contestacao_fraude` |
| `operacao`, `parametros` | O que exatamente se aprova (ex.: `solicitar_cartao`, Platinum) |
| `solicitante_id`, `perfil` | Em A, só o perfil simulado |
| `thread_id` ou `tarefa_id`, `agente` | Para onde retomar |
| `estado` | `pendente` -> `aprovada` ou `recusada`; `aprovada` -> `consumida` |
| `aprovador_id`, `justificativa`, datas | Trilha de auditoria (O5). Em A, sem identidade real (W2) |

- **M2:** cada aprovação vale **uma vez** e só para a `operacao`, os `parametros` e o solicitante registrados. T8 confere e consome numa chamada atômica a T12. Sem isso, um `decisao_id` aprovado poderia ser reaproveitado.
- `pendente` nunca vira `aprovada` por tempo ou falha.
- Em A, P5 mantém em memória a lista de pendentes que o painel do aprovador mostra.

## 3. Fluxo entre contextos (visão B)

Nenhum serviço lê o banco de outro. Não há eventos em Kafka (o desenho não o inclui); SSE, webhook e callback são notificações diretas.

| # | De -> para | Modo | Dado |
|---|---|---|---|
| F1 | T10 -> T9 | API em lote, substituição total do índice | Trechos e metadados; **T9 gera os vetores** e grava em T11 |
| F2 | Agentes e T15 -> T9 | API síncrona | `pergunta`, `perfil` -> `resposta`, `source_documents[]` |
| F3 | T3 <-> agentes | A2A (SSE; webhook em tarefa longa) | `tarefa_id`, mensagem, perfil -> resposta, fontes, estado |
| F4 | Agentes -> T8 | MCP | Prompts, leituras simuladas, ferramentas com `decisao_id` |
| F5 | Agentes -> T12 | API síncrona; T12 devolve por callback | Solicitação -> decisão |
| F6 | T8 -> T12 | API síncrona (conferir e consumir, M2) | `decisao_id`, operação, parâmetros, solicitante |

- Se o callback de F5 se perder, o agente consulta a decisão em T12, que é a fonte da verdade.
- T14 pode ser uma só instância MongoDB, com **coleção e credencial por serviço dono**.
- **M1 (por quê):** no desenho v1, T10 escreve e T9 lê o mesmo T11, o que é banco compartilhado entre serviços. Com T9 como único a acessar T11, a regra é cumprida e o modelo de embeddings fica em um só lugar (resolve W6 em B). Custo: T9 passa a atender também a escrita, que precisa ser restrita a T10 (Segurança). Alternativa, se vetada: manter o desenho v1 e registrar a exceção.
- **Visão A:** as trocas são chamadas e arquivos dentro de um mesmo sistema (P7 grava P8, P4 lê). Não há serviços, e M1 não se aplica.

## 4. Sensibilidade e retenção

Os insumos não definem prazos. Aqui ficam **gatilhos de expurgo**; os números da visão B são do DPO/Jurídico. O prazo de 5 anos da linha 27 do CSV é fictício e não foi usado (R7).

Classes: **Corporativo** (segue `nivel_acesso`), **Pessoal** (LGPD), **Financeiro** (dado pessoal sob sigilo bancário).

| Entidade | Sensibilidade | Retenção em A | Retenção em B (proposta) |
|---|---|---|---|
| E1, E2 | Corporativo; vetor herda o nível do texto. Sem dado pessoal no CSV (só canais institucionais) | CSV no repositório; índice reconstruível, fora do git | Enquanto a política vigorar; versões anteriores com prazo a definir, para auditar respostas (L7) |
| E3, E6, E8 | Interno, sem dado pessoal | Código | Versionados |
| E4 | Pergunta livre pode conter Pessoal, Financeiro e até dado sensível (art. 5º, II); resposta pode conter conteúdo `interno`/`restrito` | Não persiste | Não persiste em T9 |
| E5, E7 | Pessoal e Financeiro; herdam o maior nível das fontes | Até encerrar o processo | Pendente: mantém até a decisão. Concluído: expurga após prazo curto, a definir. Nunca expurgar tarefa pendente |
| E9 | Pessoal e Financeiro; suspeita de fraude exige acesso restrito. Identifica também o aprovador | Até encerrar o processo (perda nunca aprova, W4) | Prazo legal/regulatório a definir; sem expurgo automático até lá. Trilha não é reescrita |
| E10 | Financeiro | Não existe | Do sistema dono; fora do escopo |
| E11, E12 | Corporativo; podem reproduzir trechos `interno`/`restrito`. Só perguntas fictícias | Versionados no repositório | Mantidos por versão, para comparar rodadas |

**Cuidados**

1. **Repositório público:** CSV, linhas `restrito`, gabarito e resultados ficam visíveis a qualquer um, e o filtro por perfil não os protege. Aceitável só porque tudo é fictício; declarar no README.
2. **Somente dado fictício** em perguntas e testes. A mensagem vai a `x_llm` já na classificação, antes de qualquer filtro, que age sobre trechos e não sobre dado pessoal (R3).
3. **Nada de persistência acidental:** desligar o "flagging" do Gradio e não registrar em log o texto de perguntas e respostas.
4. **B, direitos do titular:** E5, E7 e E9 precisam de `pessoa_id` para acesso e exclusão (art. 18), ressalvada a guarda por obrigação legal (art. 16). O `pessoa_id` depende de autenticação, hoje fora do escopo.
5. O painel do aprovador mostra apenas o necessário para decidir.

## 5. Tecnologia e especialistas

- MongoDB atende E5, E7 e E9; ChromaDB (stack pedida) atende E2. **Nenhum acionamento novo de Pesquisa e Benchmarking** neste escopo.
- Se a visão B for implementada: confirmar o checkpointer do LangGraph em MongoDB e o produto de índice vetorial de produção (Pesquisa).
- **Especialista em Dados e Analytics não é necessário:** não há plataforma analítica.

## 6. Suposições, trade-offs e pendências

| ID | Suposição ou decisão | Trade-off |
|---|---|---|
| M1 | Em B, índice é de BC2 e T10 entrega por API (F1) | Altera "BC1 só escreve, BC2 só lê"; T9 concentra mais |
| M2 | Decisão de uso único, atrelada à operação | Mais um estado e uma chamada em T12 |
| M3 | Um `thread_id` por mensagem em A | Sem conversa de múltiplos turnos |
| M4 | Nível de acesso inválido aborta a carga | Um erro no CSV bloqueia toda a indexação |
| M5 | Retenção em B definida por gatilho, sem número | Não é implementável até o DPO fixar prazos |

| Pendência | Dono | Suposição adotada |
|---|---|---|
| Em `desenho` e diagramas da visão B: trocar `alvo_ingestao -> alvo_indice` e `x_embeddings` por `alvo_ingestao -> alvo_consulta` (M1); "conferência" passa a "conferência e consumo" (M2) | Desenho / Diagramas C4 | M1 e M2 valem |
| Prazos de retenção e base legal | Humano (DPO/Jurídico) | Gatilhos da seção 4 |
| Transferência de dados a `x_llm`/`x_embeddings` (inclusive internacional), cifragem, acesso a T13 e T14, restrição da escrita em F1 | Segurança | Somente dado fictício |
| Casos de teste: carga com nível inválido, reindexação sem resíduo, reuso de `decisao_id` | Testes e Qualidade | - |

**Candidato a ADR (apenas sinalizado):** M1.
