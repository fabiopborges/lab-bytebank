# Pacote de Arquitetura Final — PRJ-N2-ALURA: Políticas Bytebank

Demanda: `PRJ-N2-ALURA - Políticas Bytebank`
Agente: Documentação Final (ponto de sincronização total da cadeia — todos os ramos paralelos terminaram)
Versão: v2 (2026-12-08), atualizada para o desenho v3. Citação: `documentacao-final v2 (desenho v3 + ADRs 238 a 244 Aprovados)`.

Este documento consolida e aponta o que os agentes anteriores produziram. Cada seção cita a origem. Nada foi decidido nem reconciliado aqui.

**Leia antes de usar:**

- A referência é o **desenho v3**, com os ADRs 238 a 244 e os diagramas. Os documentos de especialidade foram feitos sobre o desenho v1 (ver "Vigência e desalinhamentos").
- ADRs 238 a 244: **Aprovados** por Fabio Borges em 2026-12-08. Onde o texto abaixo ainda tratar o ADR 240 como pendente, vale este item.
- Há duas visões: **A**, protótipo local executável, e **B**, arquitetura-alvo **documental, não comprovada por código**.
- Nenhum código existe nem foi testado.

---

## ATENÇÃO — PENDÊNCIAS BLOQUEANTES DE RESPOSTA EXTERNA

### Pendência 1 — Confirmação do novo texto do ADR 240

- **O que falta:** o ADR 240 foi reescrito para o desenho v3 e segue Proposto.
- **Quem responde:** Fabio Borges, como revisor.
- **Trava:** a decisão de HITL não vale como aprovada.
- **Resíduo a aceitar (W15):** uma dúvida marcada como sensível agora é respondida, mas ainda abre pendência para o aprovador, e quem consultar o protocolo pode ver "recusada".

### Pendência 2 — Itens que travam apenas a implementação da visão B

| Falta | Quem responde | Fonte |
|---|---|---|
| Se o registro de contestação de fraude pode depender de aprovação humana | Jurídico ou especialista | desenho v3 W13; seguranca §5 |
| Base legal, prazos de retenção, residência de dados e demais validações regulatórias | DPO e Jurídico | seguranca §5; modelagem-de-dados §4 |
| Volume, latência, disponibilidade, orçamento, provedor de cloud, plantão e prazo máximo da decisão humana | Negócio | infraestrutura §4; observabilidade §7 |

Nenhum dos itens da Pendência 2 bloqueia o protótipo.

---

## Vigência e desalinhamentos entre documentos

Não reconciliados, por decisão de teto. O par de versões indica o documento defasado contra o vigente.

Nas linhas que citam "desenho v2", o ponto não mudou na v3.

| # | Par de versões | O que está defasado | O que vale |
|---|---|---|---|
| D-01 | modelagem v1, infraestrutura v1, seguranca v1, observabilidade v1, testes v1, jornadas v1 x desenho v2 | Citam `x_embeddings`, às vezes como condicional | Embeddings locais; `x_embeddings` não existe (H6) |
| D-02 | custo v1 x desenho v2 | Cenário Gemini usa `gemini-embedding-2` (US$ 0,024) | Embeddings locais, sem custo de API |
| D-03 | custo v1 x desenho v3 e ia-ml v1 | Volumes não incluem os 20 casos de ação sensível, as perguntas de falso positivo, o caminho sensível com 3 chamadas (antes 1), o gabarito ampliado (16 a 24) nem as 3 repetições | Custo não recalculado |
| D-04 | ia-ml v1 x desenho v2 | Recomenda `gpt-6-luna` e juiz de outra família | `gemini-3.5-flash-lite` também como juiz (H6) |
| D-05 | jornadas v1 x desenho v3 | J1 a J3 aparecem abertas; B2 não mostra a consulta à política e só confere a decisão; B4: ingestão grava no índice. (A consulta antes da pausa em A2 voltou a valer) | Orientação da política nas duas visões; consulta por protocolo ou situação; conferir e consumir; lote vai à consulta. **Para os passos, usar os diagramas** |
| D-06 | observabilidade v1 x desenho v3 | T12 só confere; entrega do resultado "não definida" | Consumo atômico (M2); situação consultada em T3 (J2) |
| D-07 | observabilidade v1 x desenho v3 | Alerta A3 (conteúdo sem fonte) excetua só o "não encontrei" | Texto fixo de análise, "orientação indisponível" e mensagens de erro também saem sem fonte |
| D-08 | seguranca v1 x desenho v2 | Painel do aprovador sem separação; CF1 a CF3 abertos; faltam `x_identidade` e as integrações novas | `APPROVER_CODE` (simulação); CF1 a CF3 tratados no desenho, sem reavaliação de Segurança |
| D-09 | testes v1 x desenho v3 | Placar e Q1 a Q9 julgam o desenho v1; sem critério de falso positivo | O desenho v3 mede O1 e O2 pelo grafo e reprova pergunta informativa sem orientação, **sem reavaliação de Testes** |
| D-10 | testes v1 x desenho v2 | §6.2 aceita nível inválido "rejeitado ou invisível" | Nível inválido aborta a carga |
| D-11 | modelagem v1 x desenho v2 | Falta o campo `origem` (RF2.9); M1 e M2 constam como pendência | `origem` no contrato; M1 e M2 aplicadas |
| D-12 | infraestrutura v1 x desenho v2 | Painel sem autenticação; rota do aprovador como suposição I-S1 | Código de aprovador; rota por T2 adotada; `x_identidade` sem hospedagem definida |
| D-13 | entendimento v1 x desenho v2 | S3 diz que o CSV não é alterado | Linhas `restrito` fictícias a partir do id 51 (H3) |
| D-14 | riscos v1 e `entrega-handoff.md` x desenho v3 | RK01 (§1.1) e o handoff descrevem o caminho sensível sem RAG (apontado em desenho v3 §11) | Orientação abaixo do texto fixo; resta W15 |

---

## Índice — documentos de origem completos

"Ordem de leitura" segue a dependência: número crescente é sequência; letras indicam atividades paralelas a partir do mesmo ponto. Caminhos relativos à pasta da demanda, salvo os ADRs (raiz do projeto).

| Ordem de leitura | Documento | Caminho | Agente responsável |
|---|---|---|---|
| 01 | Entendimento e escopo (v1) | `entendimento.md` | Entendimento e Escopo |
| 02 | Desenho de arquitetura (**v3, vigente**) | `desenho.md` | Desenho de Arquitetura |
| 03a | Modelagem de dados (v1) | `modelagem-de-dados.md` | Modelagem de Dados |
| 03b | Infraestrutura e deployment (v1) | `infraestrutura.md` | Infraestrutura e Deployment |
| 03c | Testes e qualidade (v1) | `testes-e-qualidade.md` | Testes e Qualidade |
| 03d | Jornadas do usuário (v1) | `jornadas.md` | Jornadas do Usuário |
| 03e | IA e ML (v1) | `ia-ml.md` | IA e ML |
| 04a | Segurança e compliance (v1) | `seguranca.md` | Segurança e Compliance |
| 04b | Estimativa de custo (v1) | `custo.md` | Estimativa de Custo |
| 04c | Observabilidade (v1) | `observabilidade.md` | Observabilidade |
| 05a | Este pacote | `documentacao-final.md` | Documentação Final |
| 05b | Riscos e mitigação (v1, ver D-14) | `riscos.md` | Riscos e Mitigação |
| 06 | Comunicação com stakeholders (não relido nesta atualização) | `comunicacao-stakeholders.md` | Comunicação com Stakeholders |
| 07 | Entrega e handoff (ver D-14) | `entrega-handoff.md` | Entrega e Handoff |
| — (disparados pelo Desenho §9) | ADRs 238 a 244 | `adrs/adr-23x-*.md`, `adrs/adr-24x-*.md` | Trade-offs e ADR |

---

## 1. O que foi pedido (fonte: `entendimento.md`)

**Pedido:** o pacote de arquitetura de um atendimento digital do Bytebank (fictício) que responda sobre políticas internas com fonte rastreável, controle de acesso por nível e intervenção humana em casos sensíveis. Implementar código não é papel do time. Há um segundo objetivo, de portfólio da autora (nível pleno).

**Metas (PRD §3):**

| ID | Meta |
|---|---|
| O1 | >= 80% de acerto na avaliação (com 8 pares, 7/8) |
| O2 | 100% das respostas com `source_documents` |
| O3 | Zero vazamento de `interno`/`restrito` ao perfil `publico` |
| O4 | >= 90% de acerto na intenção (3 domínios) |
| O5 | 100% de crédito e fraude por decisão humana |
| O6 | Gradio funcional e README com diagrama e instruções |

**Capacidades (TOGAF):** C1 conhecimento de políticas; C2 controle de acesso; C3 consulta fundamentada; C4 triagem e atendimento especializado; C5 decisão humana; C6 qualidade; C7 governança de IA; C8 portfólio (não gera componente). Cadeia de valor: "da dúvida à resposta confiável".

**Requisitos:** RF1.x a RF4.x do PRD, mais E-1 (BFA e agentes como serviços), E-2 (operações MCP) e E-3 (HITL em fraude e crédito) do enunciado; RNF1 a RNF8. Latência, volume, concorrência, disponibilidade, RTO/RPO e retenção **não têm meta**.

**Restrições:** Python 3.10+, LangChain, ChromaDB, LangGraph, Gradio; local ou Colab, sem deploy em cloud; custo baixo; 4 MVPs em cerca de 12 a 15 dias.

**Decisões do operador humano** (desenho v3, H1 a H7; H7: nenhuma pergunta fica sem a orientação de política, o HITL segue em 100% e a avaliação precisa detectar a falha): H1 app responde via RAG; H2 BFA, serviços, A2A e MCP só documentais; H3 3 níveis de acesso; H4 HITL em 100% de crédito e fraude, sem limite de valor; H5 rodada única de correção do desenho; H6 `gemini-3.5-flash-lite` só com dado fictício e embeddings locais.

**Suposições do entendimento ainda ativas:**

| ID | Suposição | Trade-off |
|---|---|---|
| S5 | `seguranca`, `rh` e fora de domínio vão para `suporte` | Classe genérica pode distorcer O4 |
| S6 | Sem trecho permitido, diz que não encontrou | Cliente `publico` não obtém o requisito do Platinum |
| S7 | Planilhas em Google Sheets com export versionado | A cópia pode divergir |
| S8 | Dois repositórios (portfólio e projeto) | Segue enunciado e PRD |
| S9 | PRD define metas; enunciado acrescenta itens | Escopo é a união |
| S10 | A autora redige governança, carreira e portfólio | C7 e C8 não saem prontos |

**Fatos dos insumos a não esconder:** o CSV tem 5 domínios (não 6) e originalmente só 2 níveis; nenhuma linha é dividida pelo chunking 500/100; os prazos e afirmações legais do CSV são fictícios.

## 2. Desenho de arquitetura — bounded contexts e componentes (fonte: `desenho.md`)

| Contexto | Capacidade |
|---|---|
| BC1 Conhecimento de Políticas | C1 |
| BC2 Consulta Fundamentada | C3 + C2 |
| BC3 Triagem e Roteamento | C4 |
| BC4 Atendimento Especializado (3 serviços em B) | C4 |
| BC5 Decisão Humana | C5 |
| BC6 Qualidade das Respostas | C6 |

**Regras estruturais** (§2): filtro por `nivel_acesso` dentro da busca, antes de qualquer LLM; "não encontrei" por corte de relevância (inicial 5, não calibrado) ou `encontrado=false`; ação sensível detectada por LLM **ou** regra de termos; falhas fecham sem aprovar e sem responder sem fonte. O caminho sensível também consulta a política: a tela mostra o texto fixo (análise, protocolo, nada aprovado) e depois a "Orientação da política (não é uma decisão)", que não vai ao aprovador nem ao resultado da decisão. **Garantido:** nada é aprovado sem pessoa. **Não garantido:** que todo pedido sensível seja reconhecido.

### Diagrama de componentes/integrações (C1–Cn)

Já gerados; em `visao-prototipo/diagramas/` e `visao-alvo/diagramas/`.

| Visão | Contexto | Container |
|---|---|---|
| A (protótipo) | `visao-prototipo/diagramas/c4-contexto.html` | `visao-prototipo/diagramas/c4-container.html` |
| B (alvo) | `visao-alvo/diagramas/c4-contexto.html` | `visao-alvo/diagramas/c4-container.html` |

Relatórios: `RELATORIO-GERACAO.md` em cada pasta (A: 6 de 6; B: 7 de 7; nenhum FAIL). Avisos abertos:

| Aviso | Onde | Observação |
|---|---|---|
| `SCHEMA-NAO-VALIDADO` | Todos | Biblioteca `jsonschema` ausente: só checagens internas rodaram |
| `BANCO-COMPARTILHADO` `pro_indice` | A | Coerente com a exceção ao ADR 002 registrada no ADR 238 |
| `BANCO-COMPARTILHADO` `alvo_snapshot_db` | B | O desenho prevê coleção e credencial por serviço dono (T14) |
| `LAYOUT`: título do domínio `bc4` cruzado por setas | Container de B | Só legibilidade |

### Componentes (resumo — detalhamento completo em `desenho.md`)

**Visão A** (um processo Python, §4):

| Componente | Responsabilidade | Atende |
|---|---|---|
| P1 Interface Gradio | Pergunta, perfil, resposta, fontes, painel do aprovador | RF4.13, O6 |
| P2 Grafo (LangGraph) | Classifica, aplica termos, roteia, sintetiza | RF4.8 a RF4.12 |
| P3 Nós especialistas | Consultam o RAG sempre; se sensível, preparam também a solicitação | RF4.10, H1 |
| P4 Consulta fundamentada | Filtro, 8 candidatos, re-ranking, geração ou abstenção | RF3.5, RF3.6, RF3.8, RNF2, RNF3 |
| P5 Decisão humana | Pausa, pendências em memória, decisão única | RF4.6, H4 |
| P6 Checkpointer | Pausa e retomada em memória | RF4.6 |
| P7 Ingestão | Carga, chunking, categoria, embeddings | RF3.1 a RF3.4 |
| P8 ChromaDB local | Índice | RF3.4 |
| P9 Avaliação offline | O1 a O5 e comparação com e sem RAG | RF3.7, RF3.9 a RF3.12 |

Externo único em A: API Gemini.

**Visão B** (documental, §5):

| Componente | Responsabilidade |
|---|---|
| T1 Front-end, T2 API Gateway / Load Balancer | Atendimento; borda com TLS, token e limite |
| T3 BFA com supervisor, T4 Agent Cards | Mascara, classifica, delega, sintetiza; catálogo estático |
| T5, T6, T7 agentes (conta, cartão, suporte) | Serviços isolados |
| T8 Servidor MCP | Ferramentas, recursos, prompts |
| T9 Consulta, T10 Ingestão, T11 ChromaDB servidor | Só T9 acessa o índice (M1) |
| T12 Decisão humana, T13 base de solicitações | Decisão de uso único (M2) e trilha |
| T14 Snapshots, T15 Avaliação | Estado por serviço dono; avaliação offline |

Externos em B: Gemini, provedor de identidade (OIDC, não escolhido) e core bancário (simulado). A2A usa SSE em consultas curtas e webhook em tarefas com humano. Kafka não entra: nenhum requisito pede.

**Pipeline RAG** (§3, base de RF2.1): CSV, carga, chunking 500, overlap 100 (sem efeito neste CSV), embeddings locais, ChromaDB, retriever com filtro (8), re-ranking (4), geração, `source_documents`.

### IA e ML (fonte: `ia-ml.md`; modelo conforme desenho v3 H6)

- LLM: `gemini-3.5-flash-lite` gratuito. Embeddings: `intfloat/multilingual-e5-small` local; plano B `bge-m3`.
- Não usam IA: categoria, filtro de acesso, síntese, conformidade de acesso e decisão de aprovar.
- O `gpt-4o-mini` citado no enunciado tem desligamento anunciado (ia-ml §0): o README deve declarar a troca.
- Dimensão e janela dos embeddings marcadas com `(*)` em ia-ml §3 não foram confirmadas; conferir antes de publicar o ADR do projeto.

**Suposições vetáveis do desenho** (§7): D-S1 o protótipo executa o HITL; D-S2 `solicitar_credito` e `registrar_contestacao` são nomes propostos; D-S3 no alvo a pausa fica no agente; D-S4 pedido sensível também recebe a orientação da política; D-S5 corte 5 e lista de termos; D-S6 situação por consulta, sem notificação.

**Principais riscos** (§7): W1 filtro é a única barreira contra vazamento; W2 perfil autodeclarado e código de aprovador compartilhado; W3 pedido sensível não reconhecido; W7 cota; W8 sem vigência nem precedência entre políticas; W9 injeção de prompt; W10 pontos únicos em B; W11 B não validada; W12 corte não calibrado; W14 modelos mudam; W15 falso positivo ainda abre pendência.

## 3. Jornadas do usuário (fonte: `jornadas.md`)

Veredito: 7 jornadas. O texto de `jornadas.md` está defasado (D-05); **os passos vigentes estão nos diagramas numerados**.

| Jornada | Resultado observável | Diagrama |
|---|---|---|
| Perguntar sobre política (A) | Resposta com fontes, conforme o perfil | `visao-prototipo/diagramas/c4-container-jornada-pro-consulta.html` |
| Pedido sensível (A) | Só concluído após decisão humana | `visao-prototipo/diagramas/c4-container-jornada-pro-decisao-humana.html` |
| Preparar base e avaliar (A) | Índice e tabela de qualidade | `visao-prototipo/diagramas/c4-container-jornada-pro-base-avaliacao.html` |
| Perguntar sobre política (B) | Resposta com fontes | `visao-alvo/diagramas/c4-container-jornada-alvo-consulta.html` |
| Cartão Platinum (B) | Solicitado ou cancelado | `visao-alvo/diagramas/c4-container-jornada-alvo-cartao-platinum.html` |
| Contestar fraude (B) | Registrada ou cancelada | `visao-alvo/diagramas/c4-container-jornada-alvo-contestacao-fraude.html` |
| Preparar base e avaliar (B) | Índice e qualidade medida | `visao-alvo/diagramas/c4-container-jornada-alvo-base-avaliacao.html` |

As jornadas sensíveis mostram o caminho aprovado; sem decisão, nada é executado. `criar_conta`, `consultar_saldo`, `consultar_fatura` e os prompts MCP não têm jornada: são só documentais.

## 4. Fluxo de dados (fonte: `modelagem-de-dados.md`)

### Diagrama de fluxo de dados (evento vs. consulta)

- A: `visao-prototipo/diagramas/c4-fluxo-dados.html`
- B: `visao-alvo/diagramas/c4-fluxo-dados.html`

Pontos de dado que o diagrama não mostra:

- Nenhum serviço lê o banco de outro em B; não há eventos em Kafka.
- No caminho sensível, o snapshot guarda a orientação, já filtrada pelo perfil.
- Pergunta e resposta não são persistidas pela consulta. Em A, estado e pendências vivem só em memória; o índice é reconstruível a partir do CSV.
- Solicitação sensível reúne dado pessoal e financeiro; em B, a trilha não é reescrita e não há expurgo até o DPO fixar prazos.
- Nível de acesso inválido aborta a carga; reindexar recria a coleção inteira.
- **O repositório é público:** CSV, linhas `restrito` e gabarito ficam visíveis. Aceitável só por serem fictícios.

**Trade-offs** (§6): um `thread_id` por mensagem impede conversa de múltiplos turnos; um erro no CSV bloqueia a indexação; retenção sem número não é implementável.

## 5. Infraestrutura e deployment (fonte: `infraestrutura.md`)

### Diagrama de infraestrutura/deployment

Montado a partir de infraestrutura v1 §2 e §3, com os componentes do desenho v3 (sem `x_embeddings`; com `x_identidade`). As setas mostram só o essencial; as integrações completas estão no C4 Container.

**Visão A: sem provedor de cloud**

```mermaid
flowchart LR
  subgraph local["Máquina local da autora"]
    subgraph app["Processo Python app.py, Gradio em 127.0.0.1, share=False"]
      P15["P1 a P5: interface, grafo, especialistas, consulta, decisão"]
      P6["P6 checkpointer em memória"]
    end
    P7["P7 ingestão, script sob demanda"]
    P9["P9 avaliação, script sob demanda"]
    P8[("P8 ChromaDB em pasta local, fora do git")]
  end
  LLM["API Gemini, externa"]
  P15 --> P6
  P15 --> P8
  P7 --> P8
  P9 --> P15
  P15 -- HTTPS --> LLM
  P9 -- HTTPS --> LLM
```

Colab é apoio só para P7 e P9. O app não roda lá: o Gradio cria link público e o perfil é autodeclarado. Sem contêiner, réplica, backup, gateway ou balanceador. "Local" vale para execução e armazenamento: mensagem e trechos permitidos saem para a API.

**Visão B: referência documental, provedor não escolhido**

```mermaid
flowchart LR
  T2["T2 API Gateway e Load Balancer gerenciados"]
  subgraph cont["Contêineres, um por serviço"]
    T1["T1 front-end"]
    T3["T3 BFA, publica o catálogo T4"]
    AG["T5, T6, T7 agentes"]
    T8["T8 MCP"]
    T9["T9 consulta"]
    T12["T12 decisão"]
  end
  subgraph lote["Tarefas em lote"]
    T10["T10 ingestão"]
    T15["T15 avaliação"]
  end
  T11[("T11 ChromaDB como serviço, volume persistente")]
  DB[("T13 e T14 MongoDB gerenciado")]
  IDP["Provedor de identidade, externo, não escolhido"]
  LLM["API Gemini, externa"]
  CORE["Core bancário, simulado"]
  T2 --> T1
  T2 --> T3
  T2 -- rota do aprovador --> T12
  T2 --> IDP
  T3 --> AG
  AG --> T9
  AG --> T8
  AG --> T12
  T9 --> T11
  T10 --> T9
  T15 --> T9
  T12 --> DB
  T3 --> DB
  AG --> DB
  T8 --> CORE
  T3 --> LLM
  T9 --> LLM
```

**Por que não há provedor:** sem volume, latência, disponibilidade, orçamento ou residência confirmada, a escolha seria preferência (infraestrutura §4; ADR 238). Gateway é o ponto mais específico de provedor. T11 é instância única, recuperável por reindexação; T13 não é reconstruível.

## 6. Segurança e compliance (fonte: `seguranca.md`)

Veredito sobre o desenho v1 (ver D-08): **A é aceitável somente com dado fictício, app local e os controles K1 a K9**; **B não está pronta para dado real**.

| Controles obrigatórios de A (§2) |
|---|
| K1 sem link público; K2 e K3 segredos fora do código e do repositório; K4 sem flagging, analytics, telemetria, tracing externo ou log de texto; K5 filtro de acesso único com perfil validado; K6 mitigação de injeção de prompt; K7 retomada única; K8 aviso de simulação; K9 erros sem detalhe técnico |

- **Autenticação e autorização por integração:** §3.1 (A, sem autenticação real) e §3.2 (B: OIDC para pessoas, MFA para aprovador e autora, mTLS e token entre serviços).
- **Tratamento por dado:** §4. **Compliance:** §5 (LGPD, sigilo bancário, Resolução CMN 4.893/2021, PCI DSS, regulação de IA), com itens marcados para validação por especialista.
- **M1 e M2:** avaliadas como favoráveis, com condições (§3.3).
- **Trade-off central:** em A, o teste de acesso prova o filtro, não que cada pessoa tem o perfil certo. Nada aqui comprova conformidade com dado real.

## 7. Estimativa de custo (fonte: `custo.md`)

Escopo: só o protótipo, no projeto inteiro. Volumes **estimados, não medidos**.

| Parcela (volume base, 1.350 chamadas) | Gemini gratuito (decisão H6) | Gemini pago | OpenAI `gpt-6-luna` |
|---|---|---|---|
| Infraestrutura e licenças | US$ 0 | US$ 0 | US$ 0 |
| LLM | US$ 0, sujeito a cota | US$ 0,80 | US$ 0,20 (compra mínima de US$ 5) |

- O total de US$ 0,82 do documento para Gemini pago inclui embeddings por API que não serão usados (D-02).
- O limite real é a cota: cerca de 15 chamadas por minuto e 500 por dia (**fonte não oficial**; conferir na conta). São 3 chamadas por pergunta, agora também no caminho sensível (D-03).
- Na camada gratuita o Google usa o conteúdo: só dado fictício.
- Comparação entre modelos: custo §4. **Visão B não foi estimada** (§7).

## 8. Observabilidade (fonte: `observabilidade.md`)

Observabilidade de produção está fora de escopo. Ver D-06 e D-07.

- **Tolerância zero:** A1 trecho acima do perfil; A2 ação sensível sem decisão conferida; A3 resposta sem fonte; A4 decisão sem aprovador ou aprovador igual ao solicitante.
- **A (mínimo recomendado):** log estruturado por etapa, sem texto de pergunta, trecho, resposta ou chave; checagem de acesso redundante ao filtro; métricas e limites por componente em §3.
- **B (plano):** OpenTelemetry com W3C Trace Context; métricas em §4; traces ligados por `decisao_id` em §5. Produto de coleta não escolhido.
- **Trade-off:** os limites marcados (P) são propostas sem linha de base; não registrar texto dificulta depurar resposta ruim.

## 9. Testes e qualidade (fonte: `testes-e-qualidade.md`)

**O placar abaixo é sobre o desenho v1. O v3 não foi reavaliado.**

| Conjunto | Atende | Parcial | Não atende |
|---|---|---|---|
| RNF1 a RNF8 | RNF3 | RNF2, 4, 5, 6 | RNF1, 7, 8 |
| O1 a O6 | nenhum | O1, 2, 3, 4, 6 | O5 |

| Achado no v1 | Resposta no texto do desenho v3 (não verificada por Testes) |
|---|---|
| Q1 abstenção sem gatilho | §2.2 |
| Q2 HITL dependia só do LLM | §2.3 |
| Q3 painel expunha outros perfis | §4, painel do aprovador |
| Q4 O4 e O5 sem medição | §4, avaliação chama o grafo |
| Q5 fluxo humano incompleto | §4, protocolo e decisão única |
| Q6 falhas sem comportamento | §2.4 |
| Q7 a Q9 (só B) | §5, J2, M2 e M1 |
| RNF1, 7, 8 omitidos | §4, configuração e entrega |

- **Plano de verificação** (§6): linhas `restrito` 51 a 53, matriz de acesso por perfil, 8 pares de gabarito, 30 ou mais casos de intenção, ações sensíveis com zero falso negativo.
- **Pontos únicos de falha** (§3): em A, processo, LLM, índice e função de filtro; em B, T3, T9, T11, T12 e o LLM.
- **Integração com legado:** SOA/BPEL não se aplica ao pedido; o core bancário de B é **não validado**, sem contrato nem tratamento de erro.
- **Limite:** amostra pequena reprova quando falha, mas não prova 100%. Relatar O4 e O5 como "documentado, não medido" até haver medição.

## 10. ADRs formalizados nesta demanda (fonte: `adrs/*.md`)

238 a 244 **Aprovados** (Fabio Borges, 2026-12-08). O ADR 244 (supervisor dentro do BFA na visão-alvo) foi registrado depois da liberação. Alternativas descartadas e consequências completas em cada arquivo.

### ADR-238 — Duas visões: protótipo local e alvo documental
A em um processo, sem cloud nem borda; B com um serviço por contexto e provedor em aberto. Exceções, só em A, ao ADR 002 e à borda padrão. **Trade-off:** A não prova escala nem isolamento.

### ADR-239 — Acesso por pré-filtro de metadado, 3 níveis, padrão `publico`
Filtro dentro da busca; em B, perfil e titular vêm do token. **Trade-off:** uma única barreira contra vazamento.

### ADR-240 — HITL fail-closed, duas barreiras e decisão de uso único
**Proposto.** O caminho sensível responde com a política e só então pausa. **Trade-off:** o falso positivo ainda abre pendência (W15); o texto gerado pode soar como decisão; 3 chamadas ao LLM em vez de 1. W13 aberto.

### ADR-241 — `gemini-3.5-flash-lite` gratuito e embeddings locais
**Trade-off:** o provedor usa o conteúdo na camada gratuita, e nada impede tecnicamente a digitação de dado real. Diverge de IA e ML. Se a premissa de dado fictício cair, a decisão cai.

### ADR-242 — RAG em vez de fine-tuning
Justificado por requisito, fonte por trecho e evolução do corpus, não por volume. **Trade-off:** o CSV inteiro no prompt seria mais simples; ganho do re-ranking não demonstrado.

### ADR-243 — Contratos de B e índice exclusivo da consulta
A2A entre supervisor e agentes, MCP para ferramentas, HTTP para consulta e decisão. **Trade-off:** sem broker, uma decisão pode ficar sem execução se ninguém consultar a situação.

## 11. Resposta direta aos entregáveis pedidos pela demanda original

Os entregáveis finais (código, planilhas, README, `.drawio`/`.png`, repositório) são da autora (entendimento §7, S10). O quadro diz o que o pacote dá a ela.

| Pedido | Situação no pacote | Onde |
|---|---|---|
| Arquitetura do RAG, 10 etapas (RF2.1) | **Especificado** em tabela; diagrama `.drawio`/`.png` a fazer | desenho §3 |
| Chunking, embeddings, vector store (RF2.2 a 2.4, 2.8, 2.9) | **Especificado**, com valores de embeddings a conferir | desenho §3; ia-ml §3, §5 |
| RAG vs. fine-tuning e controle de acesso (RF2.7, 2.10) | **Especificado** | ADRs 242 e 239 |
| ADRs do repositório do projeto (3 documentos do PRD) | **Base pronta**, redação pela autora; numeração própria (D9) | ADRs 238 a 243 |
| Pipeline com fontes, filtro, re-ranking, avaliação (RF3.x) | **Especificado**, não implementado | desenho §3, §4; testes §6; ia-ml §8 |
| Grafo, roteamento e Gradio (RF4.8 a 4.13) | **Especificado**, não implementado | desenho §4 |
| Arquitetura multiagente com BFA, A2A, MCP, HITL (RF4.1, E-1 a E-3) | **Especificado** em C4; `.drawio`/`.png` a fazer | desenho §5; `visao-alvo/diagramas/` |
| Memória, HITL Platinum, ferramentas MCP (RF4.5 a 4.7) | **Especificado** | desenho §4, §5 |
| Agent Cards (RF4.2) | **Parcial:** só os campos; sem os cards preenchidos | desenho §5 (T4) |
| Comparação A2A x MCP; polling, SSE, webhook (RF4.3, 4.4) | **Parcial:** há onde cada um é usado; falta comparação didática, inclusive de polling | desenho §5; ADR 243 |
| Exemplo de mensagem A2A e schema MCP (RF4.15, extra) | **Não coberto** | — |
| Observabilidade e avaliação contínua (RF4.16, extra) | **Pontos para redação** | observabilidade §6 |
| Governança, papéis e carreira (RF1.2 a 1.6) | **Não redigido** (S10); há subsídios de riscos, LGPD e alucinação | seguranca §5; ia-ml §9 |
| RACI e plano de incidente (RF1.9, extra) | **Não coberto** | — |
| Glossário com 15 termos ou mais (RF2.5, 2.6) | **Não coberto** (S10) | — |
| Portfólio e README (RF1.1, 1.7, 1.8, 4.14) | **Orientado apenas** | desenho §4 (RNF7, RNF8) |

**Perguntas ao humano ainda sem resposta** (entendimento §12): Q5, destino de `rh`, `seguranca` e fora de domínio (adotado S5); Q6, qual insumo o avaliador segue (S7 a S9); Q7, se o time deve redigir governança, glossário e README (S10).

**O README da autora deve declarar:** troca do modelo do enunciado; linhas `restrito` acrescentadas; o que é só documental; simulação sem autenticação e sem dado real; chunking sem efeito neste CSV.

## 12. Gate de revisão deste pacote (autoconferência antes de entregar)

| Item | Situação |
|---|---|
| Documentos de entrada presentes | Sim: os 10 listados no índice (testes está em `testes-e-qualidade.md`) |
| ADRs aprovados | **Atendido:** 238 a 244 (Fabio Borges, 2026-12-08) |
| Diagramas de componentes e de fluxo de dados | Sim, nos mesmos caminhos. Os de 5 sequências estavam sendo regerados para a v3 durante esta atualização: **não conferidos**. Os avisos da seção 2 são da geração anterior |
| Diagrama de infraestrutura/deployment | Sim, seção 5 (Mermaid, renderização não testada) |
| Cada seção cita a origem | Sim |
| Suposições e trade-offs escritos | Sim, consolidados; íntegra nas fontes |
| Documentos coerentes entre si | **Não:** ver D-01 a D-14 |
| Seção de Pesquisa e Benchmarking | Omitida: não houve pesquisa; seções seguintes renumeradas |
| Riscos e Mitigação, Comunicação, Handoff | Incluídos no índice; conteúdo não consolidado neste pacote |
