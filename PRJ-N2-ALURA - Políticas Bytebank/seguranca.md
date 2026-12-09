# Segurança e Compliance: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto").
- **Insumos:** `entendimento v1 / PRD v1.0`; `desenho v1 (entendimento v1 / PRD v1.0 + respostas do operador de 2026-12-08)`; `modelagem-de-dados v1 (desenho v1 / entendimento v1 / PRD v1.0)`; `infraestrutura v1 (desenho v1 / PRD v1.0)`.
- **Citação por outros agentes:** `seguranca v1 (desenho v1 / modelagem-de-dados v1 / infraestrutura v1)`.

Visões: **A** = protótipo local (executável). **B** = arquitetura-alvo (documental).

## 1. Veredito

- **A:** aceitável **somente** com dado fictício, app restrito à máquina local e os controles da seção 2. Não há autenticação nem autorização real: o perfil e o papel de aprovador são simulados (R2, W2), e isso deve estar no README.
- **B:** não está pronta para implementação com dado real. Há três conflitos abertos (seção 7).

## 2. Controles obrigatórios do protótipo (A)

| # | Controle |
|---|---|
| K1 | Gradio com `share=False` e escuta apenas em `127.0.0.1`. Nenhum link público, inclusive no Colab, onde é preciso fixar `share=False` explicitamente |
| K2 | Chaves em `.env` (fora do git, com `.env.example` sem valores). No Colab, usar o cofre de segredos ou entrada oculta, nunca célula. Limite de gasto na chave quando o provedor permitir. Chave que vazar é revogada, pois apagar o commit não basta |
| K3 | Antes de publicar: conferir que `.env`, a pasta do ChromaDB e as saídas de notebook não estão no repositório; ativar a verificação de segredos da plataforma |
| K4 | Desligar envio e persistência não pedidos: flagging e analytics do Gradio, telemetria do ChromaDB e tracing externo do LangChain (LangSmith). Sem log de perguntas, respostas ou trechos |
| K5 | Filtro de acesso em uma única função, como lista permitida montada pelo código a partir de um `perfil` validado (enum; padrão `publico`). Texto do usuário ou do LLM nunca compõe o filtro. Vale para atendimento, avaliação e teste isolado `k=4` (W1) |
| K6 | Injeção de prompt (W9): pergunta e trechos entram no prompt como dados delimitados; saída estruturada validada por Pydantic; LLM sem ferramentas e sem acesso ao índice; o texto "aprovada" ou "recusada" vem só de `decisao_humana`, nunca do LLM |
| K7 | Retomada aceita apenas `thread_id` (aleatório) presente na lista de pendentes de P5, uma única vez. Decisão ausente ou inválida não aprova |
| K8 | Tela e README avisam: simulação, não informar dado pessoal real |
| K9 | Erros exibidos sem stack trace, prompt ou trechos. Desabilitar a página de API do Gradio (parâmetro varia por versão) |

K6 reduz o risco de injeção, mas não o elimina. A garantia contra vazamento é K5: o LLM só recebe o que o perfil pode ver.

**Demonstração remota:** não recomendada. Se inevitável, valem as condições de `infraestrutura v1` §2 (só dado fictício, autenticação do Gradio, sessão curta, termos do Colab conferidos). A senha do Gradio não separa solicitante de aprovador.

## 3. Autenticação e autorização por integração

### 3.1 Visão A

| Integração | Autenticação | Autorização / onde acontece |
|---|---|---|
| `a_solicitante` -> `pro_ui_gradio` | Nenhuma (só localhost, K1) | Perfil autodeclarado, **não é controle** |
| `a_aprovador` -> `pro_ui_gradio` | Nenhuma (só localhost) | Nenhuma separação de papel; simulação |
| `pro_ui_gradio` -> `pro_grafo` (envio e retomada) | Em processo | Perfil validado na entrada; retomada conforme K7 |
| `pro_grafo` -> `pro_agentes`; `pro_grafo` -> `pro_decisao_humana` | Em processo | `perfil` imutável na execução; `interrupt_before` é o ponto de controle da ação sensível |
| `pro_grafo` -> `pro_snapshot` | Em processo, memória | Um `thread_id` por mensagem (M3) |
| `pro_agentes` e `pro_avaliacao` -> `pro_consulta_rag` | Em processo | **P4 aplica K5** |
| `pro_consulta_rag` -> `pro_indice` | Acesso a arquivo local | Permissão do usuário do sistema operacional; só leitura por convenção |
| `pro_ingestao` -> `pro_indice` | Idem | Único que grava; recusa nível inválido (M4) |
| `pro_grafo`, `pro_consulta_rag`, `pro_avaliacao` -> `x_llm` | Chave de API sobre HTTPS com certificado validado (K2) | Do provedor; enviar só mensagem e trechos permitidos |
| `pro_consulta_rag`, `pro_ingestao` -> `x_embeddings` (se houver) | Idem | Idem; a ingestão envia também trechos `interno`/`restrito` |
| `a_autora` -> `pro_ingestao`, `pro_avaliacao` | Login do sistema operacional | Permissão de arquivo |

### 3.2 Visão B

Padrão: **usuário** autenticado por OIDC em um provedor de identidade corporativo; **serviço** autenticado por mTLS e token OAuth2 (client credentials) com escopo por operação; a identidade do usuário (`pessoa_id`, perfil) segue em token assinado e delegado, **nunca como campo do corpo**. Rede interna não substitui autenticação.

| Integração | Autenticação | Autorização / onde acontece |
|---|---|---|
| `a_solicitante` -> `alvo_frontend` -> `alvo_borda` -> `alvo_bfa` | OIDC; TLS termina em T2, tráfego cifrado também depois dele | T2 valida token e limita requisições; T3 deriva o perfil do token |
| `a_aprovador` -> `alvo_borda` -> `alvo_decisao` (I-S1) | OIDC com MFA | T12 exige papel de aprovador por tipo (crédito, antifraude) e `aprovador_id` diferente do solicitante |
| `alvo_bfa` -> `alvo_catalogo` | Arquivo publicado com T3 | Só leitura; mudança de URL em Agent Card passa por revisão |
| `alvo_bfa` -> agentes (A2A, SSE) | mTLS + token | Agente aceita só T3; confere o token delegado |
| Agentes -> `alvo_bfa` (webhook) | mTLS + token | T3 aceita só do agente dono do `tarefa_id`; repetição é ignorada |
| Agentes e `alvo_avaliacao` -> `alvo_consulta` | mTLS + token | **T9 aplica o filtro** com o perfil do token delegado. T15 usa identidade própria, só em ambiente com dado de teste |
| Agentes -> `alvo_mcp` (recursos, ferramentas, prompts) | mTLS + token (autorização do transporte MCP a confirmar) | Lista de ferramentas por agente; recursos só do próprio titular (CF2) |
| `alvo_mcp` -> `alvo_decisao` (F6) | mTLS + token | Só T8 tem o escopo de consumir (3.3) |
| Agentes -> `alvo_decisao` (F5) | mTLS + token | Agente só cria `pendente` e lê as suas; **não grava decisão** |
| `alvo_decisao` -> agente (callback) | mTLS + token | Callback é só aviso: o agente relê a decisão em T12 |
| `alvo_mcp` -> `x_core_bancario` | Simulado; no real, a definir com o dono do sistema | O core também autoriza pelo titular |
| `alvo_bfa`, agentes -> `alvo_snapshot_db` | Credencial por serviço, TLS | Cada serviço só na própria coleção |
| `alvo_decisao` -> `alvo_decisao_db` | Credencial exclusiva de T12, TLS | Mínimo privilégio; trilha sem alteração ou exclusão pela aplicação |
| `alvo_ingestao` -> `alvo_consulta` (F1, M1) | mTLS + token | Escopo de escrita exclusivo de T10 (3.3) |
| `alvo_consulta` -> `alvo_indice` | Credencial exclusiva de T9, TLS | Só T9 alcança T11 na rede. Suporte do ChromaDB a isso não verificado |
| `alvo_bfa`, `alvo_consulta`, `alvo_avaliacao` -> `x_llm`; T9 -> `x_embeddings` | Chave em cofre de segredos, rotacionada, por serviço | Saída de rede restrita ao provedor |
| `a_autora` -> `alvo_ingestao`, `alvo_avaliacao` | Identidade corporativa com MFA | Execução restrita e registrada |

Sem M1, as linhas `alvo_ingestao` -> `alvo_indice` e `x_embeddings` do desenho v1 exigiriam credencial própria de T10, só de escrita.

### 3.3 Avaliação de M1 e M2

**M1 (índice pertence à consulta): favorável.** Um só serviço acessa T11 e o filtro fica ao lado do dado. Condições:

- Escrita em rota separada da consulta, não exposta a agentes nem à borda, aceita só de T10.
- T9 também valida `nivel_acesso` (não confia só em T10) e troca o índice de forma atômica.
- Mudança no CSV, em especial de `nivel_acesso`, passa por revisão humana; cada carga registra autor e versão. É a defesa contra rebaixamento indevido e conteúdo envenenado.
- Custo: T9 acumula um privilégio de escrita; seu comprometimento afeta leitura e conteúdo.

**M2 (decisão de uso único): favorável e necessária.** Sem ela, a garantia de H4 em B é contornável por reuso. Condições:

- Conferir e consumir é uma só operação atômica em T12; segunda tentativa é recusada.
- O solicitante comparado vem do token delegado, não de parâmetro informado pelo agente.
- O painel do aprovador monta o que se aprova a partir de `operacao` e `parametros`, os mesmos conferidos depois; texto livre ou resumo de LLM não substitui esses campos.
- Falha após o consumo exige nova decisão ou reconciliação; nunca reexecução automática.

## 4. Tratamento por dado

Classes e níveis são os de `modelagem-de-dados v1` §4. "Em repouso" = cifragem do armazenamento com chave gerenciada.

| Dado | Tratamento em A | Tratamento em B |
|---|---|---|
| E1 Política e E2 Trecho/vetor (Corporativo) | Fictício e público no repositório; o filtro **não** protege o CSV publicado | Repositório privado; em repouso e em trânsito; vetor protegido como o texto; leitura só via T9 |
| E3 Regra de acesso, E6 Agent Card, E8 Prompt (Interno) | Código versionado; sem segredo em prompt | Alteração por revisão; sem segredo em card ou prompt |
| E4 Consulta (pode conter Pessoal, Financeiro, art. 5º, II) | Não persiste; K4, K8 | Não persiste; fora de logs e traces; mascarar identificadores antes de `x_llm` (CF3) |
| E5 Atendimento e E7 Tarefa/snapshot (Pessoal, Financeiro) | Só memória | Em repouso; credencial por dono; acesso por `pessoa_id` + perfil; expurgo pelos gatilhos da modelagem |
| E9 Solicitação Sensível (Pessoal, Financeiro, fraude) | Só memória; painel mostra o mínimo | Em repouso; acesso por papel (fraude só antifraude); trilha imutável com `aprovador_id`; acessos de leitura registrados |
| E10 Conta, saldo, fatura (Financeiro) | Não existe | Não persiste nem vai a log em T8; só ao titular; cartão e documentos mascarados na tela; não enviar a `x_llm` |
| E11 Gabarito e E12 Rodada (Corporativo) | Só perguntas fictícias; público no repositório | Acesso restrito ao time de IA; mesmo nível do trecho que reproduzem |

## 5. Requisitos de compliance

| Requisito | Aplicação | Situação |
|---|---|---|
| LGPD (Lei 13.709/2018): finalidade e necessidade (art. 6º), base legal (arts. 7º e 11) | B | Base legal a definir pelo DPO/Jurídico |
| LGPD: término e conservação (arts. 15 e 16), direitos do titular (art. 18) | B | Prazos e `pessoa_id` pendentes |
| LGPD: revisão de decisão automatizada (art. 20) | Crédito | H4 coloca decisão humana; explicar critérios ao titular segue necessário |
| LGPD: segurança (art. 46) e comunicação de incidente (art. 48) | B | Seção 3; incluir no plano de incidente (RF1.9) |
| LGPD: transferência internacional (art. 33) e regulamento da ANPD (Resolução CD/ANPD nº 19/2024) | `x_llm`, `x_embeddings` | Aplica-se com dado real; exige mecanismo de transferência e contrato |
| Sigilo bancário (LC 105/2001) | B, E5, E7, E9, E10 | Avaliar com Jurídico o envio a terceiro |
| Resolução CMN nº 4.893/2021 (segurança cibernética e contratação de nuvem); para instituição de pagamento há norma própria do BCB | B, nuvem e LLM | **Validar com especialista** vigência, enquadramento e obrigações |
| Contestação de fraude e aprovação de crédito: prazos, registro e devolução | B | Não tenho conhecimento confiável para fixar exigências; **validar com especialista**. Conferir se condicionar o *registro* da contestação à aprovação humana (desenho §5) é admissível |
| PCI DSS (padrão de mercado, não lei) | Se houver dado de cartão | Fora do escopo; número de cartão não deve entrar no sistema |
| Regulação específica de IA | B | **Validar** o estado atual da legislação; não presumido |

Em **A**, sem dado pessoal real, não há tratamento que acione essas obrigações, desde que K8 seja respeitado. Antes de usar a camada gratuita de um provedor, a autora deve ler os termos sobre uso dos dados (R3): não foram verificados aqui. Para dado real, embeddings locais eliminam um dos fluxos externos; a escolha é de IA/ML. Os prazos e afirmações legais do CSV são fictícios e não são fonte (R7).

## 6. Suposições e trade-offs

| ID | Suposição | Trade-off |
|---|---|---|
| SG1 | Autenticação real segue fora do escopo em A | O3 prova o filtro, não que cada pessoa tem o perfil certo |
| SG2 | B terá provedor de identidade corporativo e cofre de segredos | Dependências e custo ainda fora do desenho |
| SG3 | mTLS + token em todo salto interno de B | Mais operação (certificados); evita confiar na rede |
| SG4 | Só dado fictício em todo o projeto | Nada aqui comprova conformidade com dado real |

## 7. Conflitos sinalizados (visão B; não corrigidos aqui)

| ID | Conflito | Dono | Suposição adotada |
|---|---|---|---|
| CF1 | `perfil` trafega como dado da mensagem e não há provedor de identidade: qualquer chamador se declara `restrito` (LGPD art. 46; sigilo bancário) | Desenho de Arquitetura | Incluir identidade externa; perfil derivado do token (3.2) |
| CF2 | `consultar_saldo`, `consultar_fatura`, ferramentas MCP e tarefas A2A levam perfil, não titularidade: um usuário poderia acessar dado de outro | Desenho de Arquitetura e Modelagem de Dados | `pessoa_id` autenticado segue até T8 e o core |
| CF3 | A mensagem livre vai a `x_llm` na classificação e na consulta sem etapa de minimização (art. 6º, III; art. 33) | Desenho de Arquitetura | Mascarar identificadores antes de qualquer saída; só dado fictício até lá |

Nenhum conflito bloqueia a visão A.

**Outras pendências**

| Pendência | Dono | Suposição adotada |
|---|---|---|
| Prazos de retenção e base legal; validações da seção 5 | Humano (DPO/Jurídico/especialista) | Sem expurgo de E9 até definição |
| Termos de uso, retenção e local de processamento do provedor de LLM e embeddings | IA e ML / autora | Pode reter e processar fora do Brasil |
| Casos de teste: 3 perfis, perfil inválido, injeção de prompt, retomada repetida, reuso de `decisao_id`, acesso a dado de outro titular (B) | Testes e Qualidade | - |
