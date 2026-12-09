# Entendimento e Escopo: PRJ-N2-ALURA - Políticas Bytebank

- **Versão deste documento:** v1 (2026-12-08), execução única (teto "enxuto", sem rodadas de reconciliação).
- **Insumos:** PRD "PRJ-N2-ALURA: Políticas Bytebank" v1.0 (status "Aprovado para execução"); enunciado "DOC-PRJ-N2-ALURA - Políticas Bytebank.txt" (sem versão), com o CSV de 50 linhas; `substrate/compendium.md` na cópia de trabalho de 2026-12-08.
- **Local dos insumos:** `/home/fabioborges/projetos/alura/PRJ-N2-ALURA - Políticas Bytebank/`.
- **Citação deste documento por outros agentes:** `entendimento v1 / PRD v1.0`.

## 1. Pedido original

Entregue por quem opera a sessão, como dois arquivos. Pede-se ao time o **pacote de arquitetura** deste projeto; implementar código não é papel do time.

Enunciado (trecho literal):

> "A equipe de inovação do Bytebank está estruturando um ecossistema de agentes de IA para atendimento digital. O banco precisa de uma documentação completa que cubra desde a governança e os papéis do time de dados/IA, passando pela arquitetura de um sistema RAG para consulta de documentos internos (políticas de conta, regras de cartão, FAQ), até o desenho de uma arquitetura multiagente com roteamento, protocolos de comunicação (A2A e MCP) e pontos de intervenção humana (Human-in-the-Loop)."

PRD, §2 (trecho literal):

> "**Problema a resolver:** construir um sistema que **responda com base em políticas internas reais**, com **rastreabilidade de fonte**, **controle de acesso por nível** e **intervenção humana** em casos sensíveis — e que seja **documentado e auditável**."

Nenhum dos insumos contém instrução dirigida ao time de agentes. As "missões" do enunciado são requisitos do projeto, destinados à pessoa autora.

## 2. Objetivo de negócio

Modernizar o atendimento digital do Bytebank (fictício): reduzir latência e inconsistência das respostas sobre políticas, sem alucinação, com fonte rastreável, respeito ao nível de acesso e decisão humana em casos sensíveis. Há um segundo objetivo, do projeto e não do banco: portfólio nível N2 (pleno) que demonstre critério de engenharia.

### Métricas de sucesso (PRD §3)

| ID | Meta | Ressalva de medição |
|---|---|---|
| O1 | >= 80% de acerto no dataset de avaliação (LLM-juiz) | Com 8 pares, exige 7/8 (6/8 = 75% não passa) |
| O2 | 100% das respostas com `source_documents` (id, domínio, seção) | Ver lacuna L1 |
| O3 | 0 vazamentos de `interno`/`restrito` para perfil `público` | `restrito` não existe no CSV (D2) |
| O4 | >= 90% de acerto na classificação de intenção (3 domínios) | RF4.12 pede só 3 perguntas; não mede 90% (L3) |
| O5 | 100% dos casos de aprovação de crédito/fraude passam por humano | O protótipo pedido não tem HITL (L2) |
| O6 | Gradio funcional, README com diagrama e instruções | - |

### Stakeholders

| Papel | Interesse |
|---|---|
| Pessoa especialista em IA (owner/autora) | Executa e mantém o repositório |
| Avaliador(a) do curso | Aprova contra os critérios de aceite |
| Recrutadores/tech leads | Avaliam maturidade técnica |
| Bytebank (fictício): diretoria, equipe de inovação | Contexto de negócio, governança |
| Time interno de arquitetura | Revisa o pacote |

Atores do sistema: pessoa que pergunta (perfil de acesso simulado) e aprovador(a) humano(a) dos casos sensíveis.

### Restrições

- **Stack definida pelo pedido:** Python 3.10+, LangChain, ChromaDB, LangGraph, Gradio, OpenAI ou Gemini. Embeddings: OpenAI ou HuggingFace (enunciado). Pydantic e TypedDict (enunciado).
- **Execução:** local ou Colab; sem deploy em cloud.
- **Custo:** APIs gratuitas ou modelos acessíveis (ex.: GPT-4o-mini, Gemini Flash). Sem teto em valor.
- **Prazo:** 4 MVPs sequenciais; o PRD declara ~12-15 dias. Em atraso, MVP 3 vale mais que um MVP 4 raso.

### Decisões da casa que se aplicam (compêndio)

- TOGAF antes do desenho e DDD para os limites (compêndio §2): aplicam-se.
- ADR 001 (cloud agnóstica): sem escolha de provedor a fazer, pois o deploy está fora de escopo.
- ADR 002 (microsserviços seguem bounded contexts): vale para a arquitetura-alvo. O protótipo local em um processo diverge, e a divergência precisa ser registrada por Trade-offs e ADR.
- Stack aprovada (MongoDB, Kafka, API Gateway, Load Balancer) difere da stack pedida. A conciliação cabe a Desenho e a Trade-offs e ADR.

## 3. Capacidades de negócio e cadeia de valor (TOGAF)

### Cadeia de valor: "da dúvida à resposta confiável"

1. Manter a base de políticas (classificar por domínio, seção e nível de acesso).
2. Receber a pergunta e reconhecer o perfil de quem pergunta.
3. Triar a intenção.
4. Localizar a política permitida ao perfil.
5. Responder citando a fonte.
6. Se for caso sensível, submeter à decisão humana e retomar ou cancelar.
7. Medir a qualidade e melhorar.

Governança de IA atravessa todas as etapas.

### Capacidades

| ID | Capacidade | Funções de negócio | Linguagem do domínio | Etapas |
|---|---|---|---|---|
| C1 | Gestão do conhecimento de políticas | Áreas donas: conta corrente, cartão de crédito, suporte, segurança, RH | política, trecho, domínio, seção, categoria | 1 |
| C2 | Controle de acesso à informação | Segurança, DPO | perfil, nível de acesso | 2, 4 |
| C3 | Consulta e resposta fundamentada sobre políticas | Atendimento digital | pergunta, resposta, fonte | 4, 5 |
| C4 | Triagem e atendimento especializado | Atendimento: conta corrente, cartão, suporte | intenção, roteamento, especialista | 3, 5 |
| C5 | Decisão humana em casos sensíveis | Crédito, antifraude | solicitação, aprovação, contestação, retomada, cancelamento | 6 |
| C6 | Garantia de qualidade das respostas | Time de IA | gabarito, acerto, factualidade, conformidade de acesso | 7 |
| C7 | Governança de IA e conformidade | Diretoria, DPO, time de IA | papel, princípio, decisão, incidente | transversal |
| C8 | Comunicação do projeto (portfólio) | Autora | storytelling, entregável | fora da cadeia |

C8 é capacidade do projeto, não do banco: não deve gerar bounded context. C6 e C7 são de apoio, sem exigência de componente de execução além da avaliação offline.

## 4. Requisitos funcionais

IDs `RFx.y` são os do PRD (o texto integral está lá). IDs `E-n` vêm só do enunciado. "(extra)" é prioridade Should; o resto é Must.

| Capacidade | ID | Requisito |
|---|---|---|
| C1 | RF3.1 | Carregar o CSV; documento com `conteudo` e metadados {id, dominio, secao, nivel_acesso} |
| C1 | RF3.2 | `RecursiveCharacterTextSplitter`, `chunk_size=500`, `chunk_overlap=100` (ver D3) |
| C1 | RF3.3 | Categoria semântica por palavras-chave normalizadas: tarifas, seguranca, abertura, cartao, rh, suporte |
| C1 | RF3.4 | Embeddings persistidos em ChromaDB local |
| C1 | RF2.2, RF2.3, RF2.4 | Justificar chunking, embeddings (proprietário vs. open source, com sensibilidade bancária) e vector store (FAISS, ChromaDB, Supabase) |
| C1 | RF2.8, RF2.9 | ADRs de critérios de embeddings (janela, dimensão, multilíngue) e de metadados |
| C2 | RF3.6 | Recuperação respeita `nivel_acesso` do perfil simulado |
| C2 | RF2.10 (extra) | Seção de controle de acesso no ADR |
| C3 | RF3.5 | Retriever `similarity`, `k=4` |
| C3 | RF3.7 | >= 3 perguntas (conta, cartão, segurança/LGPD), imprimindo fontes e metadados |
| C3 | RF3.8 | Recuperar 8, LLM pontua, seleciona 4, gera resposta (com scores demonstrados) |
| C3 | RF2.1 | Diagrama da pipeline com 10 etapas, legível por não técnico: fontes, carga, chunking, overlap, embeddings, vector store, retriever, re-ranking, geração, `source_documents` |
| C3 | RF2.7 | ADR RAG vs. fine-tuning (custo, atualização, casos de uso), com trade-offs |
| C4 | RF4.8 | StateGraph com `AgentState` (mensagem, classificacao, resposta_agente, resposta_final) |
| C4 | RF4.9, RF4.10 | Classificador por LLM (conta_corrente, cartao_credito, suporte), aresta condicional, 3 agentes simulados, síntese |
| C4 | RF4.11, RF4.12 | Grafo compilado e visualizado em Mermaid; >= 3 perguntas de domínios diferentes |
| C4 | RF4.13 | Gradio: pergunta, resposta e intenção classificada |
| C4 | RF4.1 | Diagrama multiagente: front-end, supervisor, 3 agentes isolados, catálogo de Agent Cards, A2A, servidor MCP, HITL, snapshots |
| C4 | E-1 | No mesmo diagrama: BFA (Backend for Agents) contendo o supervisor; agentes isolados **como serviços** |
| C4 | RF4.2 | Agent Cards: nome, descrição, URL, skills, versão |
| C4 | RF4.3, RF4.4 | Comparar A2A e MCP e dizer onde cada um é usado; polling, SSE, webhook e qual por agente |
| C4 | RF4.5 | Memória semântica, episódica e procedural no chatbot |
| C4 | RF4.7, E-2 | MCP: ferramentas (mutação: `criar_conta`, `solicitar_cartao`), recursos (leitura: `consultar_saldo`, `consultar_fatura`) e prompts |
| C4 | RF4.15 (extra) | Exemplo de mensagem A2A (JSON) e schema MCP |
| C5 | RF4.6 | HITL de cartão Platinum: `interrupt_before`, snapshot, decisão, retomada ou cancelamento |
| C5 | E-3 | Diagrama marca HITL também na contestação de fraude e na aprovação de crédito acima de um limite |
| C6 | RF3.9 | Comparar resposta sem RAG e com RAG |
| C6 | RF3.10, RF3.11, RF3.12 | >= 8 pares com gabarito; LLM-juiz ou avaliação manual estruturada; tabela de resultados |
| C6 | RF3.13, RF3.14, RF3.15 (extra) | Factualidade separada de conformidade de acesso; pares 3x4 e 7x8; chunking 300/500/800 |
| C6 | RF4.16 (extra) | Parágrafo sobre observabilidade e avaliação contínua |
| C7 | RF1.2, RF1.3 | Planilha do time (>= 5 papéis: eng. dados, analista, cientista, DPO, eng. IA) com carreira em Y. Colunas (enunciado): Cargo, Responsabilidades, Nível Jr/Pl/Sr, Relação com o projeto; justificativa por papel |
| C7 | RF1.4, RF1.5, RF1.6 | Princípios (LGPD, imparcialidade, transparência, explicabilidade, reprodutibilidade, responsabilidade); alucinação (3 fatores, 2 mitigações); 4 pilares de LLM Ops (gerenciamento, otimização, automação, qualidade) |
| C7 | RF1.9 (extra) | RACI e plano de resposta a incidente |
| C7 | RF2.5, RF2.6 | Glossário com >= 15 termos (lista no PRD) e exemplo Bytebank |
| C8 | RF1.1, RF1.7, RF1.8, RF4.14 | Repositório público, README com storytelling (Sobre Mim, Projetos, Contato), GitHub Pages, README final com diagrama, tecnologias, desafios e aprendizados |

## 5. Requisitos não funcionais

| ID | Requisito |
|---|---|
| RNF1 | Chaves em `.env`, nunca no código; `.gitignore` e `.env.example` |
| RNF2 | Toda resposta RAG cita `source_documents` (MVP 3+) |
| RNF3 | Filtro por `nivel_acesso` na recuperação (MVP 3+) |
| RNF4 | Roda em ambiente limpo (`requirements.txt` ou poetry) |
| RNF5 | Custo baixo |
| RNF6 | Toda decisão relevante com ADR ou nota |
| RNF7 | Commits por MVP (`tipo(mvp): descrição`), branch ou tag por MVP |
| RNF8 | README com storytelling; diagramas em `.drawio` e `.png` |

**Não especificados nos insumos (nenhuma meta deve ser inventada):** latência, volume, concorrência, disponibilidade, RTO/RPO, retenção de perguntas, snapshots e memória. "Latência alta" é citada como dor, sem meta. "Escalabilidade" aparece na pergunta-chave da etapa 4, sem número.

## 6. Dentro do escopo

**Do pacote de arquitetura (time):** entendimento; modelagem de domínio e desenho em duas visões (ver S1); desenho da pipeline RAG; dados e metadados; segurança e controle de acesso; HITL; protocolos A2A/MCP; ADRs; riscos; estratégia de testes e avaliação; observabilidade apenas como plano de evolução.

**Do projeto (executado pela autora):** CSV de políticas; pipeline RAG com metadados, filtro, re-ranking e avaliação; protótipo LangGraph (roteador, 3 agentes, síntese); Gradio mínimo; governança, glossário, protocolos, README; diagramas. Estrutura de pastas e caminhos dos entregáveis: PRD §7, §9 e §12.

## 7. Fora do escopo

- Escrever código, planilhas, README ou publicar repositório (papel da autora, não do time).
- Integração com sistemas reais (core banking, CRM). As operações MCP (`criar_conta`, `consultar_saldo` etc.) são desenho ou simulação.
- Autenticação real; o perfil é simulado.
- Deploy em cloud (GitHub Pages publica só documentação estática).
- Fine-tuning (entra apenas como alternativa comparada no ADR).
- Observabilidade de produção (logs e traces completos).
- Implementação real de A2A, servidor MCP, memória e serviços isolados (ver S1).

## 8. Divergências e lacunas entre os insumos

### Divergências

| ID | Tema | PRD | Enunciado ou CSV | Tratamento adotado |
|---|---|---|---|---|
| D1 | Domínios do CSV | 6 (cabeçalho e §4) | **5**: conta_corrente 14, cartao_credito 11, seguranca 11, rh 8, suporte 6 (total 50) | Vale o CSV: 5. Os 6 podem vir das 6 categorias de RF3.3 (hipótese) |
| D2 | Níveis de acesso | 3 | **2 presentes**: `publico` 29, `interno` 21, `restrito` 0. O enunciado lista 3 como valores possíveis | S3 |
| D3 | Chunking | 500/100; extra 300/500/800 | Todas as linhas têm menos de 300 caracteres (por inspeção) | Nenhum split ocorre: 50 chunks, overlap sem efeito, e RF3.15 daria resultado igual nos três tamanhos. Declarar com honestidade; não afirmar ganho de chunking |
| D4 | Front-end | Gradio | Diagrama: "Streamlit ou Gradio"; app: Gradio | Gradio |
| D5 | BFA | Não aparece (só "supervisor" ou "orquestrador") | Obrigatório no diagrama | Incluir BFA (E-1) |
| D6 | Isolamento dos agentes | "3 agentes isolados"; §6 e RF4.10 mostram nós no mesmo grafo | "isolados como serviços"; protótipo com nós simulados | S1 |
| D7 | Nomes das operações MCP | Omitidos | `criar_conta`, `solicitar_cartao`, `consultar_saldo`, `consultar_fatura` | Usar os do enunciado (E-2) |
| D8 | Gatilho de HITL | O5: 100% de crédito/fraude; aceite: "acima de limite X" (X indefinido) | "acima de determinado limite, contestação de fraude" | S4 |
| D9 | ADRs | 3 documentos (001 a 003) | 1 ADR com os temas (a), (b), (c) | 3 documentos do PRD. A numeração deles é do repositório do projeto, não a de `adrs/` da casa |
| D10 | Planilhas | Glossário `.xlsx` ou `.md`; time em Sheets ou `.xlsx` mais `time_ia.md` | Google Sheets para ambos | S7 |
| D11 | Repositório do portfólio | Um repo `prj-n2-alura-politicas-bytebank` | Repo com o nome do username, com Pages; README final nesse repo | S8 |
| D12 | Prazo | Total ~12-15 dias | Soma dos MVPs no próprio PRD: 11-15 dias | Registrar; sem efeito no desenho |
| D13 | Pares "conflitantes" | 3x4 e 7x8 | São regra geral (`publico`) e exceção ou requisito (`interno`), não contradições | Testar como completude por perfil |

### Lacunas

| ID | Lacuna |
|---|---|
| L1 | Não está claro se os agentes do grafo usam o RAG. O §6 do PRD mostra que sim; RF4.10 e o enunciado permitem resposta simulada ou fixa. Com resposta fixa, o app não cumpre O2 nem demonstra O3. RF4.13 não pede fontes nem seletor de perfil na tela (S2) |
| L2 | O5 exige HITL em 100% dos casos, mas RF e DoD pedem só HITL documentado; `AgentState` e o grafo não preveem interrupção. Contestação de fraude não tem fluxo detalhado (só Platinum) |
| L3 | O4 (>= 90%) não tem conjunto rotulado definido. Falta classe para pergunta fora de domínio |
| L4 | `rh` e `seguranca` não têm agente especializado, embora segurança/LGPD seja pergunta obrigatória no MVP 3 (S5) |
| L5 | Perfis existentes e o que cada um enxerga não são definidos (S3) |
| L6 | Comportamento quando não há política acessível ao perfil não é definido (S6) |
| L7 | Precedência entre linhas não é definida (ex.: linha 4 "sem anuidade" para Premium, linha 9 anuidades, linha 10 desconto de 50%); não há vigência nem versão das políticas |

## 9. Suposições (e trade-offs)

| ID | Suposição adotada | Trade-off |
|---|---|---|
| S1 | Duas visões: **alvo** (documental: BFA, serviços isolados, A2A, MCP, HITL, snapshots) e **protótipo** (executável: um processo local, grafo LangGraph, sem A2A/MCP reais) | Atende os dois documentos; o diagrama-alvo não será comprovado por código, e isso deve estar explícito |
| S2 | O desenho prevê os agentes consumindo o RAG, com perfil e `source_documents`. Resposta simulada é o mínimo aceitável de RF4.10, não o alvo | Mais coerente com O2/O3; mais esforço no MVP 4 |
| S3 | Hierarquia `publico` < `interno` < `restrito`; perfil `publico` vê só `publico`; padrão é o mais restritivo. CSV não é alterado | `restrito` fica sem dado real; a verificação exigirá massa de teste à parte, a definir por Testes |
| S4 | HITL em **toda** aprovação de crédito e **toda** contestação de fraude (prevalece O5); o "limite X" fica parametrizável, sem valor fixado | Mais carga humana; nenhum caso escapa |
| S5 | Perguntas de `seguranca` e `rh` não podem ficar sem resposta: no protótipo, caem em `suporte` (as 3 classes do PRD são mantidas); `rh` continua visível só a `interno` ou superior | Classe `suporte` vira genérica e pode distorcer O4 |
| S6 | Sem trecho permitido, o sistema diz que não encontrou, sem usar conhecimento próprio do LLM e sem revelar que existe conteúdo restrito; essa resposta pode ter fontes vazias | Cliente `publico` não obtém, por exemplo, o requisito do Platinum (linha 8, `interno`) |
| S7 | Planilhas em Google Sheets, com export versionado no repositório | Atende os dois; cópia pode divergir |
| S8 | Dois repositórios: o do username (portfólio e Pages) e o do projeto, referenciado por ele | Segue o enunciado sem perder o PRD |
| S9 | Havendo conflito, o PRD define metas e prioridades; o enunciado acrescenta itens que o PRD omite (E-1 a E-3), por ser o provável critério de correção | Escopo é a união dos dois |
| S10 | O time especifica o conteúdo arquitetural; os entregáveis de governança, carreira e portfólio são redigidos pela autora, e o pacote só os orienta | Pacote menor; C7 e C8 não saem prontos |

## 10. Riscos conhecidos

| ID | Risco | Impacto | Direção de mitigação (a decidir pelo agente dono) |
|---|---|---|---|
| R1 | Vazamento de `interno` ao perfil `publico`, inclusive via re-ranking, memória, snapshot ou texto de resposta fixa | Alto | Filtrar antes de qualquer envio ao LLM |
| R2 | Perfil escolhido na interface não é controle de segurança | Alto se for levado a produção | Declarar como simulação |
| R3 | Trechos `interno` e perguntas com dado pessoal enviados a API externa (embeddings, re-ranking, geração); termos de camadas gratuitas podem permitir uso dos dados | Médio aqui (dados fictícios), alto em cenário real | Tratar em RF2.3 e Segurança; não usar dado real |
| R4 | Injeção de prompt pela pergunta ou pelo conteúdo indexado | Médio | Segurança |
| R5 | LLM-juiz pouco confiável e amostra pequena (8 pares) inflam ou distorcem O1 | Alto | Separar factualidade de acesso; revisão humana da amostra |
| R6 | O5 e O4 declarados como cumpridos sem medição (L2, L3) | Alto | Relatar como "documentado, não medido" quando for o caso |
| R7 | CSV é fictício e não serve de fonte regulatória (ex.: prazos legais das linhas 21 e 40, canais da linha 37 merecem ressalva) | Médio | Não reaproveitar como base legal nos documentos de governança |
| R8 | Cota ou custo de API: re-ranking e juiz multiplicam chamadas ao LLM | Médio | Estimativa de Custo |
| R9 | MVP 1 consumir o prazo; MVP 4 raso | Médio/alto | Priorizar MVP 3 (PRD §11) |
| R10 | Riscos operacionais do PRD §10 (chave exposta, persistência do ChromaDB, retorno do juiz, PNG do Mermaid) | Baixo a alto | Ver PRD §10 |

## 11. Gatilhos de especialistas

| Especialista | Gatilho | Justificativa |
|---|---|---|
| **IA e ML** | **Bate** | Seleção de LLM e embeddings, RAG vs. fine-tuning, re-ranking por LLM, classificador de intenção, LLM-juiz, alucinação |
| **Dados e Analytics** | **Não bate** | CSV de 50 linhas; o ChromaDB é armazenamento de consulta do RAG, não plataforma analítica. Não há DW, data lake, pipeline analítico nem BI. A avaliação é uma tabela offline |

## 12. Perguntas que só um humano responde

| # | Pergunta | Suposição adotada para seguir |
|---|---|---|
| Q1 | O app do MVP 4 precisa responder via RAG ou basta resposta fixa por agente? | S2 |
| Q2 | BFA, serviços isolados, A2A e MCP são só documentais? | S1 |
| Q3 | O CSV deve ganhar linhas `restrito`, ou o PRD deve ser corrigido para 2 níveis e 5 domínios? | S3; CSV intacto, 5 domínios |
| Q4 | Qual o "limite X" do HITL? Vale também para Silver, Gold, aumento de limite e empréstimo? | S4: todos |
| Q5 | Para onde vão perguntas de `rh`, `seguranca` ou fora de domínio? | S5 |
| Q6 | O avaliador segue o enunciado ou o PRD quando divergem (repositório, ADRs, planilhas)? | S7, S8, S9, D9 |
| Q7 | O time deve redigir governança, glossário e README, ou só a arquitetura? | S10 |
