# Desenho de Arquitetura: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v3 (2026-12-08). Revisão curta autorizada pelo operador, só para o falso positivo da detecção sensível (RK01). Mudanças na seção 11; a seção 10 é o histórico v1 → v2.
- **Insumos:** `entendimento v1 / PRD v1.0`; `desenho v1`; `testes-e-qualidade v1`, `ia-ml v1`, `seguranca v1`, `modelagem-de-dados v1`, `jornadas v1`, `infraestrutura v1`, `observabilidade v1` (todos sobre o desenho v1); `substrate/compendium.md` (cópia de trabalho de 2026-12-08).
- **Insumos da v3:** `desenho v2`; `riscos v1` (RK01); ADR 240 (Proposto).
- **Citação por outros agentes:** `desenho v3 (entendimento v1 / PRD v1.0 + decisões do operador H1 a H7)`.

**Decisões do operador humano:**

| # | Decisão | Efeito |
|---|---|---|
| H1 | O app Gradio responde via RAG; os 3 agentes consultam o RAG com filtro por perfil | Confirma S2 |
| H2 | BFA, agentes como serviços, A2A e MCP só no desenho: alvo documental e protótipo em um processo | Confirma S1 |
| H3 | 3 níveis de acesso; incluir linhas `restrito` no CSV para teste | **Altera S3** |
| H4 | HITL em 100% das aprovações de crédito e contestações de fraude; não há "limite X" | Confirma S4 |
| H5 | Rodada única de correção do desenho | Gera a v2 |
| H6 | LLM `gemini-3.5-flash-lite`, **só com dados fictícios** (a camada gratuita usa os dados); embeddings locais conforme `ia-ml v1` (`intfloat/multilingual-e5-small`) | `x_embeddings` deixa de existir. Substitui o `gpt-6-luna` recomendado por IA/ML |
| H7 | Revisão curta do falso positivo: HITL segue em 100%, nada é aprovado sem humano, nenhuma pergunta fica sem a orientação de política, e a avaliação precisa detectar a falha | Gera a v3 |

## 1. Domínio (DDD)

| Contexto | Capacidade | Linguagem ubíqua | Agregados principais |
|---|---|---|---|
| BC1 Conhecimento de Políticas | C1 | política, trecho, domínio, seção, categoria, nível de acesso | Política |
| BC2 Consulta Fundamentada | C3 + C2 | pergunta, perfil, resposta, fonte, abstenção | Consulta |
| BC3 Triagem e Roteamento | C4 | intenção, roteamento, especialista, síntese | Atendimento |
| BC4 Atendimento Especializado (conta, cartão, suporte) | C4 | solicitação de conta, cartão, crédito, contestação | Tarefa do especialista |
| BC5 Decisão Humana | C5 | solicitação, protocolo, pendência, aprovação, recusa | Solicitação Sensível |
| BC6 Qualidade das Respostas | C6 | gabarito, acerto, factualidade, conformidade de acesso | Rodada de Avaliação |

- C2 fica em BC2: o nível de acesso só tem efeito na recuperação e autenticação real está fora do protótipo.
- BC4 vira 3 serviços na visão-alvo (E-1). C7 e C8 não geram componente.

**Contratos entre contextos**

| De / para | Contrato |
|---|---|
| BC1 para BC2 | Trecho + `{id, origem, dominio, secao, categoria, nivel_acesso}`. **A:** índice publicado (BC1 escreve, BC2 lê). **B:** lote por API, e só BC2 acessa o índice (M1) |
| BC4 e BC6 para BC2 | `consultar(pergunta, perfil)` devolve `{encontrado, resposta, source_documents[], candidatos[{id, score}]}`; `candidatos` só para avaliação (RF3.8) |
| BC3 para BC4 | Tarefa com mensagem, identidade/perfil e `acao_sensivel`; retorno com resposta, fontes e estado |
| BC4 para BC5 | Solicitação Sensível; retorno `aprovada` ou `recusada` |
| BC6 para BC3 | Mesma entrada do atendimento, para medir intenção e ação sensível |

## 2. Regras estruturais (valem nas duas visões)

### 2.1 Controle de acesso

Filtro `nivel_acesso` dentro da consulta ao vector store, antes de qualquer LLM, numa única função com perfil validado (enum). Texto do usuário ou do LLM nunca compõe o filtro.

| Perfil | Enxerga |
|---|---|
| `publico` (padrão, também para perfil ausente ou inválido) | `publico` |
| `interno` | `publico`, `interno` |
| `restrito` | `publico`, `interno`, `restrito` |

- Agentes filtram só por perfil, não por domínio: erro de classificação não pode virar "não encontrei". `seguranca` e `rh` são respondidos via `suporte` (S5).
- `nivel_acesso` fora dos três valores aborta a carga.
- Um `thread_id` novo por mensagem; histórico e snapshot nunca passam de um perfil a outro.

### 2.2 "Não encontrei" (dois gatilhos)

1. Nenhum candidato atinge o **corte de relevância** no score do re-ranking (0 a 10): não chama a geração. Corte em configuração; valor inicial proposto 5, a calibrar **fora** do conjunto de avaliação.
2. A geração devolve `{encontrado, resposta}`; com `encontrado=false`, a resposta gerada é descartada.

Nos dois casos (e sem nenhum candidato): mensagem padrão, `source_documents` vazio, sem revelar que há conteúdo restrito. Abstenção fica fora do denominador de O2. A síntese é feita por código, sem LLM.

### 2.3 Ação sensível (H4)

Toda aprovação de crédito (cartão de qualquer modalidade, aumento de limite, empréstimo) e toda contestação de fraude.

**Detecção por duas barreiras independentes; basta uma:**

| Barreira | Como |
|---|---|
| LLM | Campo `acao_sensivel` da classificação; na dúvida, sensível |
| Regra em código | Texto em minúsculas e sem acento. Crédito: um termo de pedido (`quero`, `queria`, `preciso`, `solicit`, `pedir`, `peco`, `me pede`, `aument`, `liberar`) **e** um de objeto (`cartao`, `platinum`, `gold`, `silver`, `limite`, `credito`, `emprest`). Fraude: `contestar`, `contesto`, `nao reconheco`, `nao fiz`, `clonaram`, `fraude`, `golpe` |

- Falso positivo é aceito: a pergunta é respondida mesmo assim, e o custo é uma pendência a mais para o aprovador. A lista é ponto de partida, ajustada pelos casos de teste.
- **Garantia de 100%:** o texto "aprovada" só sai do nó de decisão humana (A) e a ferramenta sensível só executa com decisão aprovada e não consumida (B). Sem decisão, com erro ou com estado perdido, nada é aprovado.
- **O que não é garantido:** que todo pedido em texto livre seja reconhecido e chegue ao aprovador. Isso só é medido (seção 4, avaliação).
- **O caminho sensível também responde com a política**, nas duas visões. O especialista consulta o RAG (mesmo filtro e mesma abstenção) e só então o grafo pausa. A tela mostra, nesta ordem:
  1. texto fixo em código: "Sua mensagem pode envolver pedido de crédito ou contestação e foi enviada para análise humana (protocolo X). Nada foi aprovado nem executado. Se era só uma dúvida, desconsidere o protocolo.";
  2. "Orientação da política (não é uma decisão):" seguida da resposta e das fontes, ou da mensagem padrão de "não encontrei".
- Falha na consulta não impede a pendência: o texto fixo sai com "orientação indisponível agora; procure o atendimento".
- A resposta gerada não vai ao aprovador, nem à consulta por protocolo, nem ao resultado da decisão. O snapshot a contém, já filtrada pelo perfil de quem perguntou.

### 2.4 Falhas (fail-closed)

| Falha | Comportamento |
|---|---|
| Classificação com erro ou saída inválida | Se a regra em código marcar, consulta a política (via `suporte`) e cria pendência; senão, mensagem de erro e orientação a atendimento humano. Nunca segue como `nenhuma` |
| Re-ranking inválido | Usa os 4 primeiros por similaridade (já filtrados); vale o gatilho 2 |
| Geração com erro ou cota esgotada | Mensagem de erro sem detalhe técnico; nenhuma resposta sem fonte |
| Índice vazio ou de outro modelo de embeddings | A aplicação não sobe |

Chamadas ao LLM com tempo limite e uma nova tentativa.

**Base de teste (H3):** linhas fictícias `restrito` a partir do id 51, sem alterar as 50 originais; proposta pronta em `testes-e-qualidade v1` §6.1. Como o repositório é público, elas ficam visíveis a qualquer um: declarar no README.

## 3. Pipeline RAG (comum; base de RF2.1)

| # | Etapa | Desenho |
|---|---|---|
| 1 | Fonte | `politicas_bytebank.csv` |
| 2 | Carga | 1 documento por linha; `origem` = nome do arquivo (RF2.9) |
| 3 | Chunking | `RecursiveCharacterTextSplitter`, 500: divide por separadores naturais antes de caractere (RF2.2) |
| 4 | Overlap | 100. **Sem efeito neste CSV** (D3): nenhuma linha é dividida |
| 5 | Embeddings | `multilingual-e5-small` local, revisão fixada, prefixos `query: ` e `passage: `, vetores normalizados; categoria por palavra-chave (`geral` se nenhuma casar) |
| 6 | Vector store | ChromaDB, métrica de cosseno; reindexar recria a coleção inteira |
| 7 | Retriever | `similarity`, filtro por perfil, 8 candidatos (`k=4` no teste isolado de RF3.7) |
| 8 | Re-ranking | `gemini-3.5-flash-lite` pontua os 8 numa chamada; ficam os 4 melhores, sujeitos ao corte (2.2) |
| 9 | Geração | Mesmo modelo, só com os trechos recebidos, tratados como dado e não instrução |
| 10 | Fontes | `source_documents` (id, domínio, seção, nível) |

Provedor, id do modelo e revisão dos embeddings ficam num único ponto de configuração.

**Vector store (RF2.4):**

| Opção | A favor | Contra | Resultado |
|---|---|---|---|
| ChromaDB | Local, persistência e filtro por metadado na consulta, stack pedida | Escala não comprovada (não há meta) | **Escolhido** |
| FAISS | Rápido em processo | Metadado, filtro e persistência pesam mais no código | Não |
| Supabase (pgvector) | Banco gerenciado | Serviço externo; leva o conteúdo para fora | Não |

## 4. Visão A: protótipo local (executável)

Um processo Python (`app.py`), mais scripts sob demanda. Sem A2A, MCP, BFA, borda ou cloud.

### Atores e externos

| id | Rótulo | Tipo |
|---|---|---|
| `a_solicitante` | Pessoa que pergunta (perfil simulado) | Pessoa |
| `a_aprovador` | Aprovador(a) de crédito/antifraude | Pessoa |
| `a_autora` | Pessoa especialista em IA | Pessoa |
| `x_llm` | API Gemini (`gemini-3.5-flash-lite`) | Sistema externo |

### Componentes

| id | Rótulo | Contexto | Responsabilidade |
|---|---|---|---|
| `pro_ui_gradio` | P1 Interface Gradio | BC3 | Pergunta, perfil, resposta, intenção, fontes; consulta por protocolo; painel do aprovador |
| `pro_grafo` | P2 Grafo de atendimento (LangGraph) | BC3 | Classifica, aplica a regra de termos, roteia, sintetiza |
| `pro_agentes` | P3 Nós especialistas | BC4 | Consultam P4 sempre; se sensível, preparam também a solicitação |
| `pro_consulta_rag` | P4 Consulta fundamentada | BC2 | Embedding local, filtro, recuperação, re-ranking, abstenção, geração |
| `pro_decisao_humana` | P5 Nó e registro de decisão humana | BC5 | `interrupt_before`; lista de pendências em memória; decisão única; situação |
| `pro_snapshot` | P6 Checkpointer em memória | BC5 | Pausa, retomada e depuração |
| `pro_ingestao` | P7 Script de ingestão | BC1 | Etapas 1 a 6 |
| `pro_indice` | P8 ChromaDB local | BC1 publica, BC2 lê | Índice |
| `pro_avaliacao` | P9 Avaliação offline | BC6 | RF3.7, RF3.9 a RF3.12, intenção e ações sensíveis |

**Estado do grafo:** `mensagem`, `classificacao`, `resposta_agente`, `resposta_final` (RF4.8), mais `perfil`, `fontes`, `acao_sensivel`, `decisao_humana`.

**Classificação:** uma chamada com saída Pydantic: `classificacao` (`conta_corrente`, `cartao_credito`, `suporte`; fora de domínio vai a `suporte`) e `acao_sensivel` (`nenhuma`, `aprovacao_credito`, `contestacao_fraude`), combinada com a regra de 2.3.

**Arestas:** `classificar` -> especialista -> (`decisao_humana` se sensível, senão `sintese`) -> `sintese`.

**Entrada única:** P2 expõe `atender(mensagem, perfil)`, que devolve `{texto_tela, classificacao, acao_sensivel, fontes, protocolo}`. P1 e P9 usam a mesma função, inclusive quando o grafo pausa. Após a decisão, `resposta_final` traz só o resultado da decisão.

### Painel do aprovador e pendências

- Só abre com o código `APPROVER_CODE` (do `.env`). É barreira de simulação, não autenticação.
- Mostra apenas protocolo, tipo, mensagem enviada e data. Nunca trechos, resposta do RAG ou perfil.
- `protocolo` = `thread_id` aleatório. Só pendência existente pode ser decidida, **uma única vez** (verificação e mudança de estado sob trava). Só o valor `aprovada` aprova.
- O solicitante consulta a situação pelo protocolo e recebe texto fixo: em análise, aprovada (simulação), recusada ou protocolo não encontrado. Não há aviso ativo.
- Reiniciar o processo apaga as pendências; nada é aprovado.

### Avaliação (P9)

| Mede | Chama | Conjunto (de Testes e Qualidade) |
|---|---|---|
| O1, O2 e RF3.9 | **`pro_grafo`** (julga o `texto_tela`) e `x_llm` (sem RAG e juiz) | 8 pares ou mais e casos de abstenção |
| O3 | `pro_consulta_rag` (candidatos) e `pro_grafo` (tela) | Casos de acesso |
| Falso positivo (RK01) | `pro_grafo` | Perguntas informativas: gabarito, RF3.7, demonstração e as 4 frases de `riscos v1` §1.1 |
| RF3.7 (`k=4`) e scores de RF3.8 | `pro_consulta_rag`, mesma função de filtro | 3 perguntas ou mais |
| O4 | `pro_grafo` | 30 rotuladas ou mais; 27/30 |
| O5 | `pro_grafo` | 20 casos ou mais; zero falso negativo; conferir que o grafo pausa |

**Critério do falso positivo:** reprova se alguma pergunta informativa sair sem a orientação (resposta com fontes ou "não encontrei" padrão), marcada ou não como sensível. A taxa de marcação indevida é publicada, sem meta. Onde há linha esperada, conferir a fonte: contestação, linha 30; bloqueio, linha 12; renda do Platinum, linha 8 só para `interno` ou superior.

O juiz é um prompt próprio (sem `QAEvalChain`) no mesmo modelo, único escolhido: declarar o viés de autoavaliação e revisar 100% dos vereditos. Acertar a amostra não prova 100% em uso real.

### Integrações

| De | Para | Modo | Carrega |
|---|---|---|---|
| `a_solicitante` | `pro_ui_gradio` | Navegador local | Pergunta, perfil, protocolo |
| `a_aprovador` | `pro_ui_gradio` | Navegador local | Código, decisão |
| `pro_ui_gradio` | `pro_grafo` | Em processo | Mensagem e perfil; retomada por protocolo |
| `pro_ui_gradio` | `pro_decisao_humana` | Em processo | Listar pendências, registrar decisão, ler situação |
| `pro_grafo` | `x_llm` | HTTPS | Classificação |
| `pro_grafo` | `pro_agentes` | Aresta condicional | Estado |
| `pro_agentes` | `pro_consulta_rag` | Em processo | Pergunta, perfil (informativo e sensível) |
| `pro_consulta_rag` | `pro_indice` | Em processo | Vetor e filtro; até 8 trechos |
| `pro_consulta_rag` | `x_llm` | HTTPS | Re-ranking e geração com trechos permitidos |
| `pro_grafo` | `pro_decisao_humana` | Em processo | Registrar pendência; aplicar decisão |
| `pro_grafo` | `pro_snapshot` | Em processo | Estado por `thread_id` |
| `a_autora` | `pro_ingestao`, `pro_avaliacao` | Linha de comando/notebook | Execução |
| `pro_ingestao` | `pro_indice` | Escrita em lote | Trechos, vetores, metadados |
| `pro_avaliacao` | `pro_consulta_rag` | Em processo | Gabarito, perfil |
| `pro_avaliacao` | `pro_grafo` | Em processo | Gabarito, casos de intenção e sensíveis; recebe texto da tela, classificação e pausa |
| `pro_avaliacao` | `x_llm` | HTTPS | Resposta sem RAG e julgamento |

### Sequências

- **SA. Ingestão:** autora -> P7 -> lê CSV, divide, categoriza, gera embeddings localmente -> P8.
- **SB. Pergunta:** solicitante -> P1 -> P2 (classifica) -> P3 -> P4 (filtro, 8, re-ranking, abstenção ou geração) -> síntese -> tela.
- **SC. Cartão Platinum:** pedido -> P2 (duas barreiras) -> P3 consulta P4 e prepara a solicitação -> pausa antes de P5, snapshot e pendência -> tela mostra "em análise", protocolo e orientação -> aprovador informa código e decide uma vez -> retomada -> aprovada (simulação) ou cancelada -> solicitante consulta pelo protocolo. Contestação segue igual.

### Configuração e entrega (RNF1, RNF4, RNF7, RNF8)

- **RNF1:** `GOOGLE_API_KEY` e `APPROVER_CODE` em `.env`; `.env.example` sem valores; `.env`, `chroma_db/` e saídas de notebook fora do git. No Colab, cofre de segredos.
- **Exposição:** Gradio em `127.0.0.1` com `share=False`; sem flagging, analytics, telemetria do ChromaDB ou tracing externo; sem log de texto; aviso "simulação, não informe dado real". Colab serve só a P7 e P9.
- **RNF4:** `requirements.txt` com versões fixadas, incluindo `langchain-google-genai`, `langchain-huggingface` e `sentence-transformers`. Ordem: instalar, configurar, ingerir, subir o app. O modelo de embeddings é baixado na primeira execução.
- **RNF7:** commits `tipo(mvp): descrição`; tags `v1-mvp1` a `v1-mvp4`.
- **RNF8:** a autora entrega `rag_pipeline.drawio`/`.png` (10 etapas da seção 3) e `multiagente.drawio`/`.png` (RF4.1 e E-1, conforme seção 5), além do README com storytelling. O README declara a troca do modelo do enunciado, as linhas `restrito` acrescentadas e o que é só documental.

## 5. Visão B: arquitetura-alvo (documental, não comprovada por código)

Um serviço por contexto (ADR 002); BC4 em 3 serviços.

### Atores e externos

`a_solicitante`, `a_aprovador`, `a_autora`, `x_llm` (mesmo modelo só com dado fictício; dado real exige plano pago ou outro contrato), `x_identidade` (provedor de identidade corporativo, OIDC; produto não escolhido) e `x_core_bancario` (fora do escopo, simulado).

### Componentes

| id | Rótulo | Contexto | Responsabilidade |
|---|---|---|---|
| `alvo_frontend` | T1 Front-end Gradio | BC3 | Atendimento e consulta de situação |
| `alvo_borda` | T2 API Gateway / Load Balancer | infraestrutura | Borda da casa: TLS, validação de token, limite de requisições; também a rota do aprovador |
| `alvo_bfa` | T3 BFA com supervisor | BC3 | Mascara, classifica, delega, sintetiza, guarda a situação |
| `alvo_catalogo` | T4 Catálogo de Agent Cards | BC3 | Registro estático (nome, descrição, URL, skills, versão) |
| `alvo_agente_conta` | T5 Agente conta corrente | BC4 | Serviço isolado |
| `alvo_agente_cartao` | T6 Agente cartão | BC4 | Serviço isolado |
| `alvo_agente_suporte` | T7 Agente suporte | BC4 | Serviço isolado |
| `alvo_mcp` | T8 Servidor MCP | BC4 | Ferramentas, recursos, prompts |
| `alvo_consulta` | T9 Consulta fundamentada | BC2 | Único acesso ao índice; gera embeddings; filtro, re-ranking, geração |
| `alvo_ingestao` | T10 Ingestão em lote | BC1 | Carga, chunking, categoria; entrega a T9 |
| `alvo_indice` | T11 ChromaDB (modo servidor) | BC2 | Índice; produto de produção não decidido |
| `alvo_decisao` | T12 Decisão humana (com tela do aprovador) | BC5 | Solicitação, decisão, consumo, auditoria |
| `alvo_decisao_db` | T13 Base de solicitações (MongoDB) | BC5 | Trilha |
| `alvo_snapshot_db` | T14 Snapshots e histórico (MongoDB) | BC3/BC4 | Coleção e credencial por serviço dono |
| `alvo_avaliacao` | T15 Avaliação offline | BC6 | Usa T9 e T3 |

Kafka não entra: nenhum requisito pede eventos ou volume.

### Identidade, titularidade e minimização

- **CF1:** `pessoa_id`, perfil e papel vêm do token emitido por `x_identidade`, **nunca do corpo da mensagem**. Segue como token assinado e delegado até T9, T8 e T12. Entre serviços, mTLS e token (`seguranca v1` §3.2).
- **CF2:** T8 só lê ou altera dado do titular do token (`consultar_saldo`, `consultar_fatura`, ferramentas) e o repassa ao core. Tarefa A2A e histórico são chaveados por `pessoa_id` + perfil.
- **CF3:** T3 mascara CPF, número de cartão, e-mail e telefone antes de qualquer envio a `x_llm` ou aos agentes. Máscara por padrão de texto não pega nome nem relato livre.

### Índice e decisão

- **M1 (aplicada):** só T9 acessa T11. T10 entrega o lote a T9 por rota de escrita separada, aceita só de T10; T9 valida `nivel_acesso` e substitui o índice por inteiro, de forma atômica. Custo: T9 acumula escrita.
- **M2 (aplicada):** a decisão vale **uma vez**, só para a mesma `operacao`, `parametros` e solicitante. T8 confere e consome em chamada atômica a T12. Falha após o consumo exige nova decisão, sem reexecução automática.
- T12 exige papel de aprovador e `aprovador_id` diferente do solicitante.

### MCP (T8)

| Tipo | Itens |
|---|---|
| Ferramentas (mutação) | `criar_conta`, `solicitar_cartao`; propostas deste desenho: `solicitar_credito`, `registrar_contestacao`. As três últimas exigem `decisao_id` (M2) |
| Recursos (leitura) | `consultar_saldo`, `consultar_fatura` |
| Prompts | Instruções por especialista |

`criar_conta`, recursos e prompts ficam sem jornada própria: são só documentais.

### A2A (RF4.4) e entrega do resultado

SSE para consultas curtas nos 3 agentes; webhook para tarefas com humano (empréstimo; cartão e limite; contestação).

- **J2:** não há push à pessoa. T1 consulta a situação em T3 (por T2) quando ela voltar; T3 lê o resultado gravado pelo webhook.
- **Aviso perdido:** callback e webhook têm novas tentativas limitadas. Se a situação consultada ainda for "pendente", T3 pede o estado da tarefa ao agente, que relê a decisão em T12 (fonte da verdade). O callback é só aviso: o agente sempre relê antes de agir.

### Memória (RF4.5)

Semântica: `alvo_indice`. Episódica: `alvo_snapshot_db` e `alvo_decisao_db`, por pessoa e perfil. Procedural: prompts em `alvo_mcp` e regras dos grafos.

### Integrações

| De | Para | Modo | Carrega |
|---|---|---|---|
| `a_solicitante` | `alvo_frontend` | HTTPS | Pergunta, pedido, consulta de situação |
| `alvo_frontend` | `x_identidade` | OIDC | Login |
| `alvo_frontend` | `alvo_borda` | HTTPS | Mensagem e token |
| `a_aprovador` | `alvo_borda` | HTTPS (login com MFA) | Decisão |
| `alvo_borda` | `x_identidade` | OIDC | Validação de token e papel |
| `alvo_borda` | `alvo_bfa` | HTTPS; resposta em SSE | Requisição do solicitante |
| `alvo_borda` | `alvo_decisao` | HTTPS, rota própria | Requisição do aprovador |
| `alvo_bfa` | `x_llm`, `alvo_catalogo` | HTTPS; leitura | Classificação; Agent Cards |
| `alvo_bfa` | agentes | A2A (SSE; estado da tarefa sob demanda) | Tarefa, token delegado |
| agentes | `alvo_bfa` | A2A (webhook) | Resultado de tarefa longa |
| agentes | `alvo_consulta` | API HTTP | Pergunta, token delegado |
| agentes | `alvo_mcp` | MCP | Recursos, ferramentas, prompts |
| agentes | `alvo_decisao` | API | Criar solicitação; reler decisão |
| `alvo_decisao` | agentes | Callback HTTP | Aviso de decisão |
| `alvo_mcp` | `alvo_decisao` | API | Conferir e consumir |
| `alvo_mcp` | `x_core_bancario` | Simulado | Operação do titular |
| `alvo_bfa`, agentes | `alvo_snapshot_db` | MongoDB | Snapshots e situação |
| `alvo_decisao` | `alvo_decisao_db` | MongoDB | Solicitações |
| `alvo_consulta` | `alvo_indice` | Síncrono | Busca e escrita |
| `alvo_consulta` | `x_llm` | HTTPS | Re-ranking e geração |
| `a_autora` | `alvo_ingestao`, `alvo_avaliacao` | Lote | Execução |
| `alvo_ingestao` | `alvo_consulta` | API em lote | Trechos e metadados |
| `alvo_avaliacao` | `alvo_consulta`, `alvo_bfa`, `x_llm` | HTTP; identidade própria, só com dado de teste | Gabarito, casos rotulados, julgamento |

**Snapshots:** em T3, após classificar, após a resposta do agente e ao receber o webhook; no agente, antes da ação sensível e na retomada. **HITL:** antes de `solicitar_cartao` (T6), `solicitar_credito` (T5, T6) e `registrar_contestacao` (T7, ou T6 se a transação for de cartão).

### Sequências

- **SD. Consulta:** login -> T1 -> T2 (valida) -> T3 (mascara, classifica, T4) -> agente -> T9 -> T11 e `x_llm` -> agente -> T3 -> T1.
- **SE. Cartão Platinum:** T3 -> T6 -> T9 (orientação, J3) -> snapshot -> solicitação em T12 -> tarefa pendente com orientação; T3 mostra "em análise" e a orientação (mesmo texto de 2.3) -> aprovador via T2 -> T12 grava -> callback T6 -> T6 relê -> `solicitar_cartao` em T8 -> T8 confere e consome -> core simulado -> webhook T3 -> pessoa consulta a situação. Recusada: T6 cancela. Contestação segue igual em T7.

## 6. Restrições de negócio para cloud (sem escolha de provedor)

| Componentes | Restrição |
|---|---|
| T9, T11, T13, T14 | Conteúdo `interno`/`restrito`, perguntas e decisões (LGPD, sigilo bancário). Residência no Brasil a confirmar (R7) |
| `x_llm` | Conteúdo sai do ambiente; com dado real exige contrato, sem treino, e avaliação de transferência internacional |
| Demais | Sem restrição declarada nem meta de latência ou disponibilidade |

## 7. Riscos e pontos fracos

| ID | Ponto fraco | Impacto | Direção |
|---|---|---|---|
| W1 | Filtro de acesso é a única barreira contra vazamento | Alto | Uma função; testar os 3 perfis; checagem redundante de `observabilidade v1` A1 |
| W2 | Perfil autodeclarado e código de aprovador compartilhado em A | Alto fora do protótipo | Só local e fictício |
| W3 | Pedido sensível escapar das duas barreiras e não chegar ao aprovador | Alto para O5 | Nada é aprovado; medir e ampliar a lista |
| W4 | Pendências em memória se perdem | Baixo em A | Reenviar; nunca aprova |
| W5 | Sem classe "fora de domínio" | Médio para O4 | Abstenção cobre a resposta |
| W6 | Em A, carga e consulta compartilham o índice | Médio | Modelo registrado na coleção; divergência impede subir |
| W7 | 3 chamadas por pergunta, mais juiz e casos rotulados, em camada gratuita | Médio (cota não verificada) | Rodar avaliação em lotes; Custo |
| W8 | Sem vigência nem precedência entre políticas (L7) | Médio | Testar pares 3x4 e 7x8 |
| W9 | Injeção de prompt | Médio | LLM sem ferramentas, saída validada, filtro fora do LLM; reduz, não elimina |
| W10 | B: T3, T9, T11 e T12 são pontos únicos; cadeia síncrona longa | Médio, documental | Tratar antes de implementar |
| W11 | B não validado por código; `x_core_bancario` sem contrato nem tratamento de erro | Médio | Não declarar como resolvido |
| W12 | Corte de relevância sem calibração: abstém demais ou de menos | Médio para O1 e O2 | Calibrar fora do conjunto de avaliação |
| W13 | Registrar contestação só após aprovação humana pode não ser admissível (`seguranca v1` §5) | A confirmar | Especialista/Jurídico antes de implementar B |
| W14 | Modelos descontinuam e a camada gratuita muda | Médio | Id em configuração; reavaliar a cada troca |
| W15 | Falso positivo abre pendência para uma simples dúvida: carga no aprovador, e quem consultar o protocolo pode ver "recusada" | Médio | Aviso no texto fixo; medir a taxa e ajustar a lista sem perder caso sensível |

**Suposições vetáveis:** (D-S1) o protótipo executa o HITL, não só documenta; (D-S2) `solicitar_credito` e `registrar_contestacao` são nomes propostos aqui; (D-S3) no alvo a interrupção fica no agente que executa; (D-S4) pedido sensível também recebe a orientação da política, abaixo do texto fixo; (D-S5) corte inicial 5 e lista de termos de 2.3; (D-S6) situação por consulta, sem notificação ativa.

## 8. Encaminhamentos

- **Pesquisa e Benchmarking:** nada novo para A. Antes de implementar B: checkpointer em MongoDB, índice de produção e provedor de identidade.
- **Geração de Diagramas C4:** acionar por quem orquestra, conforme a seção 10, com visões A e B separadas.
- **Artefatos sobre o desenho v1 ficam defasados** onde citam `x_embeddings`, a escrita direta de T10 em T11, o RAG no caminho sensível ou a conferência sem consumo: segurança, modelagem, infraestrutura, observabilidade, testes, jornadas, IA/ML e custo. Quem monta o pacote confere.
- **Modelagem de Dados:** campo `origem`. **Entendimento:** S3 alterada por H3.

## 9. Decisões que merecem ADR (máx. 6, em ordem de prioridade)

| # | Decisão | Alternativas |
|---|---|---|
| 1 | **Duas visões:** protótipo local em um processo (sem cloud nem borda) e alvo documental, com provedor em aberto. Registra a exceção ao ADR 002 e à stack da casa | Microsserviços reais; só o protótipo |
| 2 | **Acesso:** pré-filtro por metadado, 3 níveis, padrão `publico`; no alvo, perfil e titular vêm do token | Filtrar depois ou por prompt; coleção por nível; perfil no corpo |
| 3 | **HITL fail-closed:** duas barreiras de detecção, decisão humana obrigatória e de uso único (M2) | Só LLM; botão explícito de solicitação; limite de valor; interrupção no supervisor |
| 4 | **`gemini-3.5-flash-lite` gratuito (só fictício) e embeddings `multilingual-e5-small` local** (H6) | `gpt-6-luna`; `bge-m3`; embeddings por API |
| 5 | **RAG em vez de fine-tuning** (RF2.7) | Fine-tuning; híbrido; CSV inteiro no prompt |
| 6 | **Contratos no alvo:** A2A entre supervisor e agentes, MCP para ferramentas, HTTP para consulta; só a consulta acessa o índice (M1) | HTTP em tudo; consulta como ferramenta MCP; índice compartilhado |

## 10. Delta v1 → v2

### Componentes

- **Removido:** `x_embeddings` (visões A e B, com todas as suas integrações).
- **Adicionado:** `x_identidade` (externo, só B).
- **Mudam de descrição:** `pro_decisao_humana` ("Nó e registro de decisão humana"); `alvo_indice` (passa a BC2, modo servidor); `x_llm` (Gemini).

### Integrações

| Mudança | Integração |
|---|---|
| Adicionada | `pro_ui_gradio` -> `pro_decisao_humana`; `pro_avaliacao` -> `pro_grafo` |
| Adicionada | `alvo_frontend` -> `x_identidade`; `alvo_borda` -> `x_identidade`; `a_aprovador` -> `alvo_borda`; `alvo_borda` -> `alvo_decisao`; `alvo_ingestao` -> `alvo_consulta`; `alvo_avaliacao` -> `alvo_bfa` |
| Removida | `a_aprovador` -> `alvo_decisao`; `alvo_ingestao` -> `alvo_indice`; tudo que envolve `x_embeddings` |

Para o Container de B, as integrações que nenhuma jornada percorre estão na tabela da seção 5: `alvo_agente_cartao` e `alvo_agente_suporte` -> `alvo_consulta`; `alvo_agente_conta` -> `alvo_mcp`, `alvo_decisao`, `alvo_snapshot_db` e `alvo_bfa` (webhook); `alvo_decisao` -> `alvo_agente_conta`.

### Sequências (`diagramas/sequencia-*_spec.json`)

Notação: `vN` = manter a mensagem de ordem N da v1 (com o ajuste indicado). **N** = mensagem nova, como `de -> para | rótulo | protocolo | tipo` (acrescentar `acesso` quando indicado). `assincrona` é `false` salvo "assíncrona". Renumerar `ordem` na sequência listada. Remover o campo `condicao` junto com as mensagens de embeddings.

**`sequencia-pro-consulta_spec.json`:** v1, v2 (rótulo "Entrega mensagem e perfil"), v3, v4, v5, **remover v6**, v7, v8 (rótulo "Re-ranqueia e gera, ou se abstém"), v9, v10, v11, v12, v13.

**`sequencia-pro-decisao-humana_spec.json`:**
1. v1
2. v2 (rótulo "Entrega mensagem e perfil")
3. v3
4. N `pro_grafo -> pro_grafo | Aplica a regra de termos sensíveis | em processo | self`
5. v4
6. **remover v5, v6, v7, v8**; N `pro_agentes -> pro_grafo | Devolve pedido sensível sem consultar políticas | em processo | retorno`
7. v9
8. N `pro_grafo -> pro_decisao_humana | Registra pendência com protocolo | em processo | chamada, acesso grava`
9. v10 (rótulo "Informa em análise e protocolo")
10. N `pro_ui_gradio -> a_solicitante | Mostra em análise e protocolo | navegador local | retorno`
11. v11 (rótulo "Informa código e decide a pendência", assíncrona)
12. N `pro_ui_gradio -> pro_decisao_humana | Registra decisão se ainda pendente | em processo | chamada, acesso grava`
13. v12 (rótulo "Retoma pelo protocolo")
14. v13
15. v14 (rótulo "Aplica a decisão registrada")
16. v15
17. v16 (rótulo "Confirma o resultado ao painel")
18. N `a_solicitante -> pro_ui_gradio | Consulta a situação pelo protocolo | navegador local | chamada`, assíncrona
19. N `pro_ui_gradio -> pro_decisao_humana | Lê a situação da solicitação | em processo | chamada, acesso le`
20. N `pro_ui_gradio -> a_solicitante | Mostra a situação | navegador local | retorno`

**`sequencia-pro-base-avaliacao_spec.json`:** v1, v2 (rótulo "Lê, divide, categoriza e gera embeddings"), **remover v3**, v4, v5, v6, v7 (rótulo "Consulta gabarito e teste k=4 com perfil"), v8, v9, v10; depois:
- N `pro_avaliacao -> pro_grafo | Executa casos de intenção e sensíveis | em processo | chamada`
- N `pro_grafo -> x_llm | Classifica intenção e ação sensível | HTTPS | chamada`
- N `pro_grafo -> pro_avaliacao | Devolve classificação e pausa | em processo | retorno`
- v11

**`sequencia-alvo-consulta_spec.json`:**
1. v1
2. N `alvo_frontend -> x_identidade | Autentica a pessoa | OIDC | chamada`
3. v2 (rótulo "Encaminha mensagem e token")
4. N `alvo_borda -> x_identidade | Valida o token | OIDC | chamada`
5. v3
6. N `alvo_bfa -> alvo_bfa | Mascara identificadores | em processo | self`
7. v4 (rótulo "Classifica intenção e ação sensível")
8. v5, v6
9. v7 (rótulo "Delega tarefa com identidade delegada")
10. v8, **remover v9**, v10, v11, v12, v13, v14, v15

**`sequencia-alvo-cartao-platinum_spec.json`:**
1. v1
2. N `alvo_frontend -> x_identidade | Autentica a pessoa | OIDC | chamada`
3. v2 (rótulo "Encaminha mensagem e token")
4. N `alvo_borda -> x_identidade | Valida o token | OIDC | chamada`
5. v3
6. N `alvo_bfa -> alvo_bfa | Mascara identificadores | em processo | self`
7. v4 (rótulo "Classifica intenção e ação sensível")
8. v5 (rótulo "Delega tarefa com identidade delegada"), v6, v7, v8, v9, v10
9. **substituir v11** por três: N `a_aprovador -> alvo_borda | Aprova ou recusa a solicitação | HTTPS | chamada`, assíncrona; N `alvo_borda -> x_identidade | Valida identidade e papel do aprovador | OIDC | chamada`; N `alvo_borda -> alvo_decisao | Encaminha a decisão | HTTPS | chamada`
10. v12, v13 (rótulo "Avisa que há decisão")
11. N `alvo_agente_cartao -> alvo_decisao | Relê a decisão | API síncrona | chamada`
12. v14, v15, v16 (rótulo "Confere e consome a decisão"), v17, v18
13. N `alvo_bfa -> alvo_snapshot_db | Grava o resultado da tarefa | MongoDB | chamada, acesso grava`
14. N `a_solicitante -> alvo_frontend | Consulta a situação do pedido | HTTPS | chamada`, assíncrona
15. N `alvo_frontend -> alvo_borda | Encaminha consulta de situação | HTTPS | chamada`
16. N `alvo_borda -> alvo_bfa | Roteia consulta de situação | HTTPS | chamada`
17. N `alvo_bfa -> alvo_snapshot_db | Lê a situação | MongoDB | chamada, acesso le`
18. N `alvo_bfa -> alvo_frontend | Devolve a situação | HTTPS | retorno`

**`sequencia-alvo-contestacao-fraude_spec.json`:** mesmos passos de cartão Platinum, com `alvo_agente_suporte` no lugar de `alvo_agente_cartao`. A numeração v1 difere a partir da 12:
- Itens 1 a 8 iguais (v1 a v10).
- Substituir v11 pelas três mensagens do item 9.
- N `alvo_decisao -> alvo_decisao_db | Grava solicitação e decisão | MongoDB | chamada, acesso grava` (faltava na v1).
- v12 (rótulo "Avisa que há decisão").
- N `alvo_agente_suporte -> alvo_decisao | Relê a decisão | API síncrona | chamada`.
- v13, v14, v15 (rótulo "Confere e consome a decisão"), v16, v17.
- Itens 13 a 18 do cartão Platinum.

**`sequencia-alvo-base-avaliacao_spec.json`:**
1. v1
2. **remover v2 e v3**; N `alvo_ingestao -> alvo_consulta | Envia lote de trechos e metadados | API em lote | chamada`
3. N `alvo_consulta -> alvo_indice | Gera vetores e substitui o índice | síncrono | chamada, acesso grava`
4. v4, v5
5. N `alvo_avaliacao -> alvo_bfa | Executa casos de intenção e sensíveis | API HTTP | chamada`
6. v6

**Notas dos specs:** nas duas sequências de decisão do alvo e na do protótipo, acrescentar ao campo `nota`: "Caminho aprovado; sem decisão, nada é executado."

## 11. Delta v2 → v3

### O que mudou

- Caminho sensível passa a consultar o RAG e mostrar a orientação abaixo do texto fixo (§2.3, §2.4, §4, §5; D-S4; W15 novo).
- Detecção, lista de termos, decisão humana e M2 **não mudam**.
- O1 e O2 passam a ser medidos pelo grafo, e há critério para falso positivo (§4, avaliação).
- Nenhum componente ou integração é criado ou removido. `alvo_agente_cartao` e `alvo_agente_suporte` -> `alvo_consulta` passam a aparecer em jornadas.

### Sequências

Os números são o campo `ordem` dos specs atuais (v2). Inserir onde indicado e renumerar. `assincrona` é `false` em todas as mensagens novas. `sequencia-pro-consulta` e `sequencia-alvo-consulta` não mudam.

**`sequencia-pro-decisao-humana_spec.json`:**
1. Depois da 5, inserir:
   - `pro_agentes -> pro_consulta_rag | Consulta políticas com o perfil | em processo | chamada`
   - `pro_consulta_rag -> pro_indice | Busca trechos filtrados por perfil | em processo | chamada, acesso le`
   - `pro_consulta_rag -> x_llm | Re-ranqueia e gera, ou se abstém | HTTPS | chamada`
   - `pro_consulta_rag -> pro_agentes | Devolve orientação e fontes | em processo | retorno`
2. Na 6, rótulo "Devolve orientação e pedido sensível".
3. Na 9, rótulo "Informa análise, protocolo e orientação".
4. Na 10, rótulo "Mostra análise, protocolo e orientação".

**`sequencia-alvo-cartao-platinum_spec.json`:**
1. Depois da 8, inserir:
   - `alvo_agente_cartao -> alvo_consulta | Consulta políticas com o perfil | API HTTP | chamada`
   - `alvo_consulta -> alvo_indice | Busca trechos filtrados por perfil | síncrono | chamada, acesso le`
   - `alvo_consulta -> x_llm | Re-ranqueia e gera, ou se abstém | HTTPS | chamada`
   - `alvo_consulta -> alvo_agente_cartao | Devolve orientação e fontes | API HTTP | retorno`
2. Na 12, rótulo "Devolve tarefa pendente com orientação".
3. Na 13, rótulo "Informa análise e mostra orientação".

**`sequencia-alvo-contestacao-fraude_spec.json`:** os mesmos três passos, com `alvo_agente_suporte` no lugar de `alvo_agente_cartao`.

**`sequencia-pro-base-avaliacao_spec.json`:**
1. Na 6, rótulo "Testa k=4, scores e acesso por perfil".
2. Na 10, rótulo "Executa gabarito, intenção e sensíveis".
3. Depois da 11, inserir:
   - `pro_grafo -> pro_agentes | Roteia ao especialista | aresta condicional | chamada`
   - `pro_agentes -> pro_consulta_rag | Consulta políticas com o perfil | em processo | chamada`
4. Na 12, rótulo "Devolve texto, classificação e pausa".

**`sequencia-alvo-base-avaliacao_spec.json`:** na 5, rótulo "Testa recuperação e acesso por perfil"; na 6, rótulo "Executa gabarito, intenção e sensíveis".

### ADR 240 (a editar por Trade-offs e ADR; não alterado aqui)

| Trecho | Mudança |
|---|---|
| Insumos | `desenho v3`; `riscos v1` RK01 |
| Alternativas descartadas | Sai "Consultar o RAG antes da pausa". Entra "Caminho sensível sem RAG (v2)": perguntas informativas ficavam sem resposta |
| Decisão | Trocar "Pedido sensível não consulta o RAG" por: o caminho sensível responde com a política, abaixo de texto fixo que declara que nada foi aprovado; a resposta gerada não vai ao aprovador nem ao resultado da decisão |
| Consequências | Trocar o item do falso positivo: a dúvida é respondida, mas abre pendência (W15). Acrescentar o risco assumido de o texto gerado soar como decisão, contido por rótulo fixo, e de o snapshot guardar a orientação filtrada por perfil |

### Defasados por esta revisão

`riscos` (RK01 e §1.1), `documentacao-final` (pendências), `entrega-handoff`, ADR 240 e o que descrever o caminho sensível sem RAG (jornadas, testes, observabilidade, custo: o caminho sensível passa de 1 para 3 chamadas ao LLM).
