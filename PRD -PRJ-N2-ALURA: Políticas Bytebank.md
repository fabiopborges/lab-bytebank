# PRD — PRJ-N2-ALURA: Políticas Bytebank

**Product Requirements Document — v1.0**

| Campo | Valor |
|---|---|
| **Projeto** | PRJ-N2-ALURA — Políticas Bytebank |
| **Tipo** | Ecossistema de agentes de IA para atendimento digital bancário |
| **Domínio** | Consulta de políticas internas + roteamento multiagente com HITL |
| **Nível** | N2 (pleno) — portfólio Alura |
| **Versão** | 1.0 |
| **Status** | Aprovado para execução |
| **Owner** | Pessoa especialista em IA (autora do projeto) |
| **Repositório** | GitHub público — `prj-n2-alura-politicas-bytebank` |
| **Stack** | Python 3.10+, LangChain, ChromaDB, LangGraph, Gradio, OpenAI/Gemini |
| **Dataset** | `politicas_bytebank.csv` (50 linhas, 6 domínios) |

---

## 1. Sumário executivo

O **PRJ-N2-ALURA** simula a preparação de um ecossistema de agentes de IA para o **Bytebank**, cobrindo o ciclo completo de um sistema de IA corporativo: **governança → arquitetura RAG → pipeline funcional avaliado → multiagente com HITL → aplicação rodando**.

O projeto é entregue em **4 MVPs incrementais**, cada um com entregáveis verificáveis no GitHub, documentação auditável, diagramas de arquitetura e, no MVP final, **aplicação executável** com agentes operando.

**Diferencial:** não é tutorial. Cada decisão é justificada (ADR), cada métrica é medida (avaliação RAG), e cada agente tem critério de intervenção humana. O objetivo é demonstrar **critério de engenharia**, não só "fez funcionar".

---

## 2. Contexto e problema

**Cenário:** o Bytebank precisa modernizar o atendimento digital. Hoje, consultas sobre políticas (conta, cartão, suporte) dependem de atendimento humano ou de FAQ estático, gerando:
- Latência alta e inconsistência de respostas;
- Risco de alucinação se um LLM for usado sem âncora em fonte;
- Dificuldade de escalar com segurança em domínio regulado.

**Problema a resolver:** construir um sistema que **responda com base em políticas internas reais**, com **rastreabilidade de fonte**, **controle de acesso por nível** e **intervenção humana** em casos sensíveis — e que seja **documentado e auditável**.

---

## 3. Objetivos e métricas de sucesso

### Objetivos de produto

| # | Objetivo | Métrica de sucesso |
|---|---|---|
| O1 | Responder perguntas sobre políticas com base em fonte real | ≥ 80% de acerto no dataset de avaliação (LLM-juiz) |
| O2 | Rastrear a origem de cada resposta | 100% das respostas com `source_documents` (id, domínio, seção) |
| O3 | Respeitar nível de acesso | 0 vazamentos de política `interno`/`restrito` para perfil `público` |
| O4 | Rotear intenção corretamente no multiagente | ≥ 90% de acerto na classificação em 3 domínios |
| O5 | Ter HITL em casos sensíveis | 100% dos casos de aprovação de crédito/fraude passam por humano |
| O6 | Aplicação rodando e demonstrável | Interface Gradio funcional + README com diagrama e instruções |

### Métricas de portfólio (não técnicas)

- README com storytelling completo (motivação → problema → desafio → aprendizado);
- Diagramas exportados (PNG) versionados no repo;
- Commits organizados por MVP (histórico legível);
- Zero segredo exposto no código (`.env` no `.gitignore`).

---

## 4. Escopo

### Dentro do escopo

- Dataset fictício `politicas_bytebank.csv` (50 linhas, 6 domínios, 3 níveis de acesso);
- Pipeline RAG funcional com metadados, re-ranking e avaliação;
- Protótipo multiagente com LangGraph (roteador + 3 agentes + síntese);
- Interface Gradio mínima;
- Documentação: governança, ADR, glossário, protocolos, README;
- Diagramas: pipeline RAG, arquitetura multiagente, grafo LangGraph.

### Fora do escopo

- Integração com sistemas reais do banco (core banking, CRM);
- Autenticação de usuário real (perfil de acesso é **simulado** via metadado);
- Deploy em cloud (roda local / Colab);
- Fine-tuning de modelo (RAG é a escolha; justificada no ADR);
- Observabilidade de produção (logs/traces completos) — mencionada como evolução, não entregue.

---

## 5. Stakeholders e papéis

| Papel | Responsabilidade no projeto |
|---|---|
| **Pessoa especialista em IA (owner)** | Executa todas as etapas, produz entregáveis, mantém repo |
| **Avaliador(a) do curso** | Valida entregáveis contra critérios de aceite |
| **Público-alvo (portfólio)** | Recrutadores/tech leads que avaliam maturidade técnica |
| **Bytebank (fictício)** | Contexto de negócio; consumidor dos artefatos |

> A composição **real** do time de IA do Bytebank é um **entregável do MVP 1** (planilha), não um requisito deste PRD.

---

## 6. Arquitetura macro (visão de alto nível)

```
┌─────────────────────────────────────────────────────────────┐
│  Front-end (Gradio)                                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│  Orquestrador (LangGraph StateGraph)                        │
│  ┌──────────────┐   aresta condicional                      │
│  │  Classificador │──────┬──────────┬──────────┐            │
│  │  de intenção   │      │          │          │            │
│  └──────────────┘      ▼          ▼          ▼              │
│                   conta_corrente  cartao   suporte          │
│                          │          │          │            │
│                          └──────────┴──────────┘            │
│                                     │                       │
│                              ┌──────▼──────┐                │
│                              │  Síntese    │                │
│                              └─────────────┘                │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│  Pipeline RAG (LangChain + ChromaDB)                        │
│  CSV → split → embed → store → retrieve → re-rank → LLM     │
│  + filtro de nivel_acesso + source_documents                │
└─────────────────────────────────────────────────────────────┘
```

**Componentes transversais:** governança (MVP 1), ADR (MVP 2), avaliação (MVP 3), HITL (MVP 4).

---

## 7. MVPs

### MVP 1 — Fundação e Governança

**Objetivo:** estabelecer a base do projeto — repositório, governança, princípios éticos e presença de portfólio — antes de qualquer código técnico.

**Duração estimada:** 2–3 dias
**Dependências:** nenhuma (é o ponto de partida)

#### Requisitos funcionais

| ID | Requisito | Prioridade |
|---|---|---|
| RF1.1 | Repositório público no GitHub com estrutura de pastas definida | Must |
| RF1.2 | Planilha de composição do time (≥ 5 papéis: eng. dados, analista, cientista, DPO, eng. IA) | Must |
| RF1.3 | Aba da planilha com carreira em Y (gestão vs. especialista) | Must |
| RF1.4 | Documento de princípios éticos (LGPD, imparcialidade, transparência, explicabilidade, reprodutibilidade, responsabilidade) | Must |
| RF1.5 | Seção sobre alucinações: 3 fatores contribuintes + 2 técnicas de mitigação | Must |
| RF1.6 | 4 pilares do LLM Ops aplicados ao contexto bancário | Must |
| RF1.7 | README de portfólio com storytelling (motivação → problema → desafio) | Must |
| RF1.8 | GitHub Pages publicado a partir do README | Must |
| RF1.9 | **Extra (recomendado):** matriz RACI + plano de resposta a incidente | Should |

#### Entregáveis

- `README.md` (raiz) + `docs/governanca/`
- Planilha (Google Sheets, link público ou export `.xlsx`)
- `docs/governanca/principios_eticos.md`
- `docs/governanca/time_ia.md`
- GitHub Pages ativo

#### Critérios de aceite (Definition of Done)

- [ ] Repo público, com `.gitignore` protegendo `.env`
- [ ] Planilha com ≥ 5 papéis e justificativa de cada um no contexto Bytebank
- [ ] Documento ético cobre os 6 princípios e os 4 pilares de LLM Ops
- [ ] Alucinação descrita com **3 fatores** (ex.: dados de treino, lacuna de contexto, otimização por plausibilidade) e **2 técnicas** (ex.: RAG, verificação, guardrails)
- [ ] README com as 3 seções (Sobre Mim, Projetos, Contato) e Bytebank como primeiro item
- [ ] GitHub Pages carregando sem erro

---

### MVP 2 — Arquitetura RAG Documentada

**Objetivo:** projetar e documentar a pipeline RAG **antes** de codificar, garantindo que a equipe (e o avaliador) compartilhe o mesmo vocabulário e as mesmas decisões.

**Duração estimada:** 2–3 dias
**Dependências:** MVP 1 concluído (repo e governança)

#### Requisitos funcionais

| ID | Requisito | Prioridade |
|---|---|---|
| RF2.1 | Diagrama da pipeline RAG com 10 etapas (fontes → carga → chunking → overlap → embeddings → vector store → retriever → re-ranking → geração → source_documents) | Must |
| RF2.2 | Justificativa do tipo de chunking escolhido | Must |
| RF2.3 | Justificativa de embeddings (proprietário vs. open source) considerando sensibilidade bancária | Must |
| RF2.4 | Comparação FAISS vs. ChromaDB vs. Supabase com escolha justificada | Must |
| RF2.5 | Glossário técnico com ≥ 15 termos (embedding, chunk, overlap, vector store, retriever, similaridade de cosseno, distância euclidiana, re-ranking, metadados, token, softmax, ANN, busca semântica, fine-tuning, RAG) | Must |
| RF2.6 | Exemplo concreto de cada termo no contexto Bytebank | Must |
| RF2.7 | ADR justificando RAG vs. fine-tuning (custo, atualização, casos de uso) | Must |
| RF2.8 | ADR com critérios de escolha de embeddings (janela, dimensão, multilíngue) | Must |
| RF2.9 | ADR com estratégia de metadados (origem, seção, categoria, nível de acesso) e como melhoram a filtragem | Must |
| RF2.10 | **Extra:** seção de controle de acesso (filtro por `nivel_acesso`) no ADR | Should |

#### Entregáveis

- `docs/arquitetura/rag_pipeline.drawio` + `rag_pipeline.png`
- `docs/arquitetura/glossario.xlsx` (ou `.md`)
- `docs/arquitetura/ADR-001-rag-vs-finetuning.md`
- `docs/arquitetura/ADR-002-embeddings.md`
- `docs/arquitetura/ADR-003-metadados.md`

#### Critérios de aceite

- [ ] Diagrama cobre as 10 etapas e é legível por pessoa não técnica
- [ ] Chunking justificado (não só "escolhi 500")
- [ ] Embeddings: decisão considera **dados sensíveis** (não é só "usei OpenAI")
- [ ] Vector store: comparação real com trade-offs (não só "usei Chroma")
- [ ] Glossário: 15 termos com exemplo Bytebank (ex.: "embedding → vetor que representa 'anuidade do cartão Gold'")
- [ ] ADR apresenta **trade-offs**, não afirma que RAG é sempre melhor

---

### MVP 3 — Pipeline RAG Funcional com Avaliação

**Objetivo:** implementar a pipeline projetada no MVP 2, com metadados enriquecidos, re-ranking, **controle de acesso** e **avaliação medida** — o coração técnico do projeto.

**Duração estimada:** 3–4 dias
**Dependências:** MVP 2 concluído (arquitetura documentada)

#### Requisitos funcionais

| ID | Requisito | Prioridade |
|---|---|---|
| RF3.1 | Carregar CSV, criar `Document` com `page_content` = `conteudo` e `metadata` = {id, dominio, secao, nivel_acesso} | Must |
| RF3.2 | Aplicar `RecursiveCharacterTextSplitter` com `chunk_size=500`, `chunk_overlap=100` | Must |
| RF3.3 | Enriquecer cada chunk com categoria semântica (tarifas, seguranca, abertura, cartao, rh, suporte) via palavras-chave normalizadas | Must |
| RF3.4 | Gerar embeddings e persistir em ChromaDB local | Must |
| RF3.5 | Configurar retriever `similarity` com `k=4` | Must |
| RF3.6 | **Filtro de acesso:** recuperação respeita `nivel_acesso` do perfil simulado | Must |
| RF3.7 | Testar com ≥ 3 perguntas (conta, cartão, segurança/LGPD) e imprimir `source_documents` com metadados | Must |
| RF3.8 | Cadeia RAG com re-ranking: recuperar 8, LLM pontua, selecionar 4, gerar resposta | Must |
| RF3.9 | Comparar resposta **sem RAG** vs. **com RAG** para a mesma pergunta | Must |
| RF3.10 | Dataset de avaliação com ≥ 8 pares (pergunta + gabarito) | Must |
| RF3.11 | Avaliação com LLM-juiz (QAEvalChain ou manual estruturada) | Must |
| RF3.12 | Tabela Markdown com resultados (acertos com vs. sem RAG) | Must |
| RF3.13 | **Extra:** avaliação separada em **factualidade** e **conformidade de acesso** | Should |
| RF3.14 | **Extra:** testar pares conflitantes do dataset (ex.: linhas 3 vs 4, 7 vs 8) | Should |
| RF3.15 | **Extra:** medir efeito do chunking (300 vs 500 vs 800) em ≥ 1 pergunta | Should |

#### Entregáveis

- `src/rag/load.py`, `src/rag/split.py`, `src/rag/embed.py`, `src/rag/retrieve.py`, `src/rag/chain.py`
- `notebooks/03_pipeline_rag.ipynb` (executável)
- `data/avaliacao_qa.csv` (≥ 8 pares)
- `docs/avaliacao/resultados.md` (tabela + análise)
- `chroma_db/` (persistência local, no `.gitignore`)

#### Critérios de aceite

- [ ] Pipeline roda de ponta a ponta sem erro em ambiente limpo
- [ ] `source_documents` exibem metadados corretos (domínio, seção, nível)
- [ ] **Filtro de acesso funciona:** perfil `público` não recebe política `interno`/`restrito`
- [ ] Re-ranking demonstrado (8 → 4 com scores)
- [ ] Comparação sem/com RAG documentada com exemplo real
- [ ] Avaliação com ≥ 8 pares e % de acerto calculada
- [ ] Tabela de resultados no Markdown, com conclusão honesta (não maquiar números)

---

### MVP 4 — Multiagente, Protocolos e Aplicação Rodando

**Objetivo:** evoluir o RAG para arquitetura multiagente com roteamento, protocolos A2A/MCP, HITL, e entregar **aplicação executável** com interface — o MVP de demonstração.

**Duração estimada:** 4–5 dias
**Dependências:** MVP 3 concluído (RAG funcional)

#### Requisitos funcionais

| ID | Requisito | Prioridade |
|---|---|---|
| RF4.1 | Diagrama multiagente: front-end, supervisor, 3 agentes isolados, catálogo de Agent Cards, fluxo A2A, servidor MCP, pontos de HITL, captura de snapshots | Must |
| RF4.2 | Agent Cards com nome, descrição, URL, skills, versão | Must |
| RF4.3 | Documento comparando A2A vs. MCP (foco, statefulness, complexidade, casos de uso) | Must |
| RF4.4 | Mecanismos de conectividade A2A (polling, SSE, webhook) e qual adotar por agente | Must |
| RF4.5 | 3 tipos de memória (semântica, episódica, procedural) aplicados ao chatbot bancário | Must |
| RF4.6 | Fluxo HITL detalhado para aprovação de cartão Platinum (`interrupt_before`, snapshot, decisão, retomada/cancelamento) | Must |
| RF4.7 | MCP com separação clara: ferramentas (mutações) vs. recursos (leituras) vs. prompts | Must |
| RF4.8 | StateGraph LangGraph com `AgentState` (TypedDict: mensagem, classificacao, resposta_agente, resposta_final) | Must |
| RF4.9 | Nó classificador de intenção (LLM → conta_corrente / cartao_credito / suporte) | Must |
| RF4.10 | 3 nós de agentes simulados + aresta condicional + nó de síntese | Must |
| RF4.11 | Grafo compilado, visualizado em Mermaid | Must |
| RF4.12 | Teste com ≥ 3 perguntas de domínios diferentes | Must |
| RF4.13 | Interface Gradio: pergunta → resposta + classificação de intenção | Must |
| RF4.14 | README final com storytelling, diagrama, tecnologias, desafios, aprendizados | Must |
| RF4.15 | **Extra:** exemplo concreto de mensagem A2A (JSON) e schema MCP no documento | Should |
| RF4.16 | **Extra:** parágrafo sobre observabilidade e avaliação contínua | Should |

#### Entregáveis

- `docs/arquitetura/multiagente.drawio` + `multiagente.png`
- `docs/arquitetura/protocolos_a2a_mcp.md`
- `docs/arquitetura/hitl.md`
- `src/agents/graph.py` (StateGraph)
- `src/agents/state.py` (TypedDict)
- `app.py` (Gradio)
- `README.md` atualizado (final)
- Diagrama Mermaid do grafo exportado

#### Critérios de aceite

- [ ] **Aplicação roda:** `python app.py` sobe Gradio e responde pergunta com classificação
- [ ] Grafo LangGraph compila e executa 3 perguntas de domínios distintos corretamente
- [ ] Aresta condicional retorna exatamente o nome do nó (string)
- [ ] Diagrama distingue ferramenta MCP (mutação) de recurso MCP (leitura)
- [ ] HITL documentado com gatilho claro (ex.: crédito acima de limite X)
- [ ] README final: diagrama embutido, instruções de execução, aprendizados
- [ ] Nenhum segredo exposto; `.env.example` presente
- [ ] Demonstração gravada (GIF ou vídeo curto) — recomendado

---

## 8. Requisitos não funcionais (transversais)

| ID | Requisito | Aplica-se a |
|---|---|---|
| RNF1 | **Segurança:** chaves em `.env`, nunca no código; `.gitignore` ativo | Todos |
| RNF2 | **Rastreabilidade:** toda resposta RAG cita `source_documents` | MVP 3+ |
| RNF3 | **Controle de acesso:** filtro por `nivel_acesso` na recuperação | MVP 3+ |
| RNF4 | **Reprodutibilidade:** pipeline roda em ambiente limpo (requirements.txt ou poetry) | MVP 3+ |
| RNF5 | **Custo baixo:** usar APIs gratuitas ou modelos acessíveis (GPT-4o-mini, Gemini Flash) | Todos |
| RNF6 | **Documentação:** cada decisão relevante tem ADR ou nota justificada | Todos |
| RNF7 | **Versionamento:** commits por MVP, mensagens claras | Todos |
| RNF8 | **Portfólio:** README com storytelling; diagramas exportados em PNG | MVP 1, 4 |

---

## 9. Matriz de entregáveis

| Entregável | Tipo | MVP | Local | Critério de "pronto" |
|---|---|---|---|---|
| Repositório público | Infra | 1 | GitHub | Público, `.gitignore` ok |
| Planilha do time | Doc | 1 | `docs/governanca/` | ≥ 5 papéis + carreira Y |
| Princípios éticos | Doc | 1 | `docs/governanca/` | 6 princípios + alucinação + LLM Ops |
| README portfólio | Doc | 1 | Raiz | 3 seções + GitHub Pages |
| Diagrama RAG | Diagrama | 2 | `docs/arquitetura/` | 10 etapas legíveis |
| Glossário | Doc | 2 | `docs/arquitetura/` | ≥ 15 termos com exemplo |
| ADR (3 documentos) | Doc | 2 | `docs/arquitetura/` | Trade-offs honestos |
| Pipeline RAG | Código | 3 | `src/rag/` | Roda ponta a ponta |
| Dataset avaliação | Dados | 3 | `data/` | ≥ 8 pares |
| Resultados avaliação | Doc | 3 | `docs/avaliacao/` | Tabela com % de acerto |
| Diagrama multiagente | Diagrama | 4 | `docs/arquitetura/` | A2A + MCP + HITL + snapshots |
| Protocolos A2A/MCP | Doc | 4 | `docs/arquitetura/` | Comparação + exemplo concreto |
| Grafo LangGraph | Código | 4 | `src/agents/` | Compila e executa |
| Interface Gradio | Código | 4 | `app.py` | Sobe e responde |
| README final | Doc | 4 | Raiz | Storytelling + diagrama + instruções |

---

## 10. Riscos e mitigações

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| MVP 1 consumir tempo demais (planilha + pages) | Alta | Médio | Enxugar governança para meia página concreta + RACI; priorizar 3 e 4 |
| MVP 3 sem avaliação séria (juiz genérico) | Média | Alto | Separar factualidade de conformidade de acesso; testar pares conflitantes |
| MVP 4 raso (multiagente bonito, sem medição) | Alta | Alto | Protótipo enxuto + documentação de protocolos concreta (JSON A2A, schema MCP) |
| Vazamento de política `interno` no RAG | Média | Alto (banco) | Filtro obrigatório por `nivel_acesso` desde o MVP 3 |
| Chave de API exposta no repo | Baixa | Alto | `.env` + `.gitignore` + `.env.example` |
| ChromaDB com erro de persistência | Média | Baixo | Limpar diretório entre execuções; documentar no README |
| LLM-juiz retornar objeto em vez de string | Média | Baixo | Extrair `.content` antes de avaliar (dica do projeto) |
| Mermaid não gerar PNG | Baixa | Baixo | `draw_mermaid()` → renderizar em editor online |

---

## 11. Cronograma e marcos

| Marco | MVP | Duração | Entrega |
|---|---|---|---|
| **M1** | MVP 1 — Fundação | 2–3 dias | Repo + governança + Pages |
| **M2** | MVP 2 — Arquitetura RAG | 2–3 dias | Diagrama + glossário + ADRs |
| **M3** | MVP 3 — Pipeline RAG | 3–4 dias | RAG funcional + avaliação |
| **M4** | MVP 4 — Multiagente + App | 4–5 dias | Grafo + Gradio + README final |
| **Total** | — | **~12–15 dias** | Aplicação rodando + portfólio completo |

> **Priorização em caso de atraso:** MVP 3 (RAG avaliado) vale mais que MVP 4 raso. Um RAG com métrica honesta impressiona mais que multiagente sem medição.

---

## 12. Boas práticas e convenções

**Estrutura de pastas sugerida:**

```
prj-n2-alura-politicas-bytebank/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   ├── politicas_bytebank.csv
│   └── avaliacao_qa.csv
├── docs/
│   ├── governanca/
│   ├── arquitetura/
│   └── avaliacao/
├── src/
│   ├── rag/
│   └── agents/
├── notebooks/
└── app.py
```

**Convenções:**
- Commits no padrão `tipo(mvp): descrição` (ex.: `feat(mvp3): adiciona filtro de nivel_acesso no retriever`);
- Cada MVP em uma branch ou tag (`v1-mvp1`, `v1-mvp2`...);
- Diagramas sempre em `.drawio` **e** `.png` (versionados);
- `.env.example` com todas as variáveis, sem valores reais;
- README raiz é a **vitrine**; detalhes vão em `docs/`.

---

## 13. Definition of Done global (projeto completo)

O projeto está **concluído** quando:

- [ ] Os 4 MVPs têm todos os critérios de aceite atendidos
- [ ] Aplicação Gradio roda localmente com instruções no README
- [ ] Pipeline RAG responde com fonte e respeita nível de acesso
- [ ] Avaliação documentada com números honestos (com vs. sem RAG)
- [ ] Grafo multiagente classifica e roteia 3 domínios
- [ ] HITL documentado com gatilho e fluxo de retomada
- [ ] README final com storytelling, diagrama e aprendizados
- [ ] Nenhum segredo no repositório
- [ ] Histórico de commits legível por MVP

---

**Resumo em uma linha:** o PRD organiza o **PRJ-N2-ALURA** em **4 MVPs incrementais** (Fundação → Arquitetura RAG → Pipeline avaliado → Multiagente com app rodando), com **critérios de aceite verificáveis**, **entregáveis rastreáveis no GitHub**, **requisitos não funcionais transversais** (segurança, rastreabilidade, controle de acesso) e **priorização explícita** — para que o projeto seja executável, auditável e apresentável como portfólio de nível pleno.
