# Observabilidade: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto"). Frente 1 (solução).
- **Insumos:** `entendimento v1 / PRD v1.0`; `desenho v1`; `infraestrutura v1`.
- **Citação por outros agentes:** `observabilidade v1 (desenho v1 / infraestrutura v1)`.

## 1. Alcance

Observabilidade de produção está **fora de escopo** (entendimento §7). Por isso:

| Visão | O que este documento pede | Ferramenta |
|---|---|---|
| A. Protótipo | Mínimo recomendado: log local, verificações com limite e avaliação offline | Log estruturado em console ou arquivo; nenhum serviço novo |
| B. Alvo | Plano de evolução, documental e não implementado | Instrumentação OpenTelemetry com contexto W3C Trace Context; produto de coleta e alerta não escolhido |

Os insumos não têm meta de latência, volume ou disponibilidade. Os limites marcados com **(P)** são propostas iniciais deste documento, a calibrar, e não metas do negócio. Os demais derivam do PRD ou do desenho.

## 2. O que acorda alguém

Invariantes de tolerância zero. No protótipo, "acordar" significa falhar o teste ou a avaliação e a autora não publicar o resultado como cumprido.

| ID | Evento (uma ocorrência basta) | Origem | Destinatário no alvo (P) |
|---|---|---|---|
| A1 | Trecho de nível acima do perfil em candidatos, prompt, `source_documents` ou resposta | O3, R1, W1 | Segurança e DPO, imediato |
| A2 | Ação sensível concluída sem `decisao_id` aprovada e conferida | O5, H4 | Segurança e área de crédito/antifraude, imediato |
| A3 | Resposta com conteúdo e sem `source_documents` (exceto o "não encontrei" padrão) | O2, RNF2 | Time de IA, imediato |
| A4 | Decisão registrada sem aprovador, ou aprovador igual ao solicitante | O5, W2 | Segurança, imediato |

**Como detectar A1 e A2:** checagem em código, independente do filtro e da classificação por LLM. A1 compara o `nivel_acesso` de cada trecho com o perfil antes do envio ao LLM e bloqueia a resposta se divergir. A2 concilia operações sensíveis executadas no MCP com as decisões aprovadas.

## 3. Visão A: protótipo (mínimo recomendado)

Um registro por etapa com `thread_id`, `request_id`, etapa, duração, status, perfil, ids e níveis dos trechos, intenção, `acao_sensivel` e número de chamadas ao LLM. **Não registrar** texto da pergunta, dos trechos, da resposta nem chaves (R1, RNF1).

Além de A1 a A3:

| Componente | Métrica | Limite | Aviso (sempre à autora) |
|---|---|---|---|
| P1 Gradio | Erros mostrados na tela | Qualquer erro | Mensagem na tela e log |
| P2 Grafo | Falha na saída estruturada da classificação; duração total | 1 falha; duração > 30 s (P) | Log de erro; sem concluir ação |
| P3 Especialistas | Taxa de "não encontrei" na bateria de teste | Qualquer ocorrência em pergunta que o gabarito diz ser respondível pelo perfil | Reprova o caso |
| P4 Consulta | Chamadas ao LLM por pergunta (W7); duração por etapa; erro ou cota (R8) | > 3 chamadas somando a classificação; etapa > 15 s (P); 1 erro | Aviso no log; erro na tela, sem resposta sem fonte |
| P5/P6 Decisão e snapshot | Pendências abertas | Qualquer pendência ao encerrar o app (será perdida, W4) | Aviso no console |
| P7 Ingestão | Trechos indexados x linhas do CSV | Diferença de 1 ou mais (D3: um trecho por linha) | Script termina com erro |
| P8 Índice | Coleção vazia; modelo de embeddings diferente do da carga (W6) | Qualquer um | App não sobe |
| P9 Avaliação | Acerto (O1); intenção (O4); casos sensíveis detectados (W3, O5) | < 7/8; < 90% em conjunto rotulado; 1 falso negativo sensível | Relatório marca "reprovado"; sem conjunto, marca "não medido" (R6) |

## 4. Visão B: métricas e alertas (evolução)

### 4.1 Base comum a T1, T3, T5 a T9 e T12

| Métrica | Limite (P) | Destinatário (P) |
|---|---|---|
| Taxa de erro (5xx e timeouts) | > 5% em 5 min, com ao menos 20 requisições | Plantão de operação |
| Latência p95 | Antes de haver linha de base: > 80% do timeout configurado por 10 min. Depois: > 2x a linha de base | Plantão |
| Throughput | Zero sucessos em 5 min havendo requisições; ou volume > 3x a linha de base | Plantão |
| Saturação (CPU, memória) | > 80% por 10 min | Plantão |
| Disponibilidade | Nenhuma réplica saudável por 1 min | Plantão, imediato |

"Plantão de operação" é um papel a definir; os insumos não indicam equipe.

### 4.2 Específicas por componente

| Componente | Métrica | Limite (P, salvo indicação) | Destinatário (P) |
|---|---|---|---|
| T1 Front-end | Conexões SSE interrompidas antes da resposta | > 5% em 10 min | Plantão |
| T2 Borda | Requisições barradas por limite (429); falhas de autenticação; 5xx na borda | > 5%; > 3x a linha de base; > 5%, em 5 min | Plantão; falhas de autenticação a Segurança |
| T3 BFA | Falha de classificação; roteamento para `suporte` (W5) | > 2% em 15 min; > 2x a linha de base no dia | Time de IA |
| T3 BFA | Webhooks de resultado não processados | Qualquer um após as tentativas | Plantão |
| T4 Catálogo | Falha ao carregar ou validar Agent Card | 1 ocorrência | Plantão |
| T5 a T7 Agentes | Tarefas A2A com falha; retomada de snapshot com falha | > 5% em 10 min; 1 falha de retomada | Plantão e área dona |
| T8 MCP | Ferramenta sensível recusada por `decisao_id` ausente ou inválida (tentativa bloqueada, distinta de A2) | 1 ocorrência | Segurança |
| T8 MCP | Erro por ferramenta ou recurso | > 5% em 5 min | Plantão |
| T9 Consulta | "Não encontrei"; zero candidatos | > 2x a linha de base no dia; > 5 consecutivas com perfil `restrito` | Time de IA |
| T9 Consulta | Erros e cota de `x_llm` e `x_embeddings`; consumo de tokens | Erro > 5% em 5 min; cota > 80%; consumo diário > orçamento (a definir) | Plantão e dono do orçamento |
| T10 Ingestão | Falha do lote; trechos indexados x esperados | 1 falha; qualquer diferença | Time de IA |
| T11 Índice | Latência e erro de busca; ocupação do volume; coleção vazia | Mesmos de 4.1; > 80%; imediato | Plantão |
| T12 Decisão | Idade da pendência mais antiga; falha no callback ao agente | > 1 dia útil (negócio precisa confirmar); 1 falha após as tentativas | Área de crédito/antifraude; Plantão |
| T13, T14 MongoDB | Erro de escrita; atraso de réplica; disco; backup | 1 erro; > 30 s; > 80%; 1 backup falho (T13 não é reconstruível) | Plantão |
| T15 Avaliação | O1, O4, conformidade de acesso, falso negativo sensível (W3) | < 80% (PRD); < 90% (PRD); qualquer violação; 1 caso | Time de IA; violação a Segurança |

## 5. Trace distribuído (alvo)

Um `trace_id` nasce em T2 (T1 se já instrumentado) e segue em `traceparent` por HTTP, A2A, MCP e callbacks. Atributos: `request_id`, `task_id` A2A, `thread_id`, `decisao_id`, perfil e ids dos trechos, nunca conteúdo.

**Consulta (SD):**

```
T1 -> T2 -> T3
  T3: classificação (x_llm) -> leitura T4 -> snapshot T14
  T3 -A2A/SSE-> agente T5|T6|T7
    agente -HTTP-> T9
      T9: x_embeddings (ou embedding local) -> busca filtrada T11
          -> checagem A1 -> re-ranking (x_llm) -> geração (x_llm)
  T3: snapshot T14 -> síntese -> T2 -> T1
```

**Ação sensível (SE), com espera humana:** o trace não fica aberto durante a espera. São dois ou três traces ligados por *span links* e pelo `decisao_id`.

```
Trace 1: T1 -> T2 -> T3 -> T6 -> T9 (como acima) -> snapshot T14
         -> interrupt -> T12 -> T13 -> "pendente" -> T3 -> T1
Trace 2: aprovador -> T2 -> T12 -> T13 -> callback T6 -> T14 (retomada)
         -> T8 solicitar_cartao -> T12 (confere decisao_id) -> core simulado
         -> webhook T3 -> T14
Trace 3: entrega do resultado de T3 a T1 (mecanismo não definido no desenho)
```

Contestação e crédito seguem o mesmo caminho em T5, T6 ou T7. A rota do aprovador por T2 é a suposição I-S1.

**Fora do caminho de requisição:** T10 e T15 têm trace próprio por execução. Não há Kafka no desenho, portanto não há propagação por eventos.

**No protótipo:** `thread_id` e `request_id` no log reconstroem o mesmo caminho, inclusive pausa e retomada.

## 6. Avaliação contínua (apoio a RF4.16)

Pontos para a autora redigir o parágrafo: observabilidade de produção é evolução, não entrega; o protótipo registra etapas sem conteúdo; a avaliação offline (P9) deve ser repetida a cada mudança de prompt, modelo, embeddings ou CSV; na evolução, amostra de respostas com revisão humana complementa o LLM-juiz (R5).

## 7. Suposições, trade-offs e pendências

| ID | Suposição | Trade-off |
|---|---|---|
| OB-S1 | Limites (P) servem de ponto de partida | Podem gerar ruído ou silêncio até haver linha de base |
| OB-S2 | Log sem texto de pergunta, trecho ou resposta | Protege dado sensível; dificulta depurar resposta ruim, que precisa ser reproduzida |
| OB-S3 | Protótipo avisa só por tela, console e relatório | Sem alerta ativo; aceitável com um usuário local |
| OB-S4 | Checagem A1 redundante ao filtro | Mais código; cobre o ponto único de falha W1 |

| Pendência | Dono |
|---|---|
| Como o resultado da decisão chega à pessoa depois do webhook em T3 (SE, passo 6) | Desenho de Arquitetura |
| Retenção e acesso a logs, traces e trilha de decisão (LGPD) | Segurança e Compliance |
| Prazo máximo aceitável para a decisão humana; equipe de plantão; orçamento de tokens | Humano (negócio) |
| Produto de coleta, painel e alerta do alvo | Reabrir junto com a escolha de provedor (infraestrutura §4) |
