**Veredito:** 7 jornada(s) identificada(s).

# Jornadas do Usuário: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v2 (2026-12-08), atualizada para o desenho v3.
- **Insumos:** `desenho v3 (entendimento v1 / PRD v1.0 + decisões do operador H1 a H7)`.
- **Visões:** A = protótipo local (executável); B = arquitetura-alvo (documental, não comprovada por código).
- **Specs:** `diagramas/sequencia-<journey_id>_spec.json`.

| journey_id | Visão | Quem | Resultado observável | Origem |
|---|---|---|---|---|
| `pro-consulta` | A | Pessoa que pergunta | Resposta com fontes ou "não encontrei", conforme o perfil | RF3.5, RF3.6, RF3.8, RF4.8 a RF4.10, RF4.12, RF4.13, RNF2, RNF3 |
| `pro-decisao-humana` | A | Solicitante e aprovador(a) | Protocolo, orientação e resultado só após decisão humana | RF4.6, H4, H7 |
| `pro-base-avaliacao` | A | Autora | Base indexada e tabela de qualidade | RF3.1 a RF3.4, RF3.7, RF3.9 a RF3.14 |
| `alvo-consulta` | B | Pessoa que pergunta | Resposta com fontes | RF4.1, E-1 |
| `alvo-cartao-platinum` | B | Solicitante e aprovador(a) | Cartão solicitado ou cancelado | RF4.6, E-3, H4 |
| `alvo-contestacao-fraude` | B | Solicitante e aprovador(a) | Contestação registrada ou cancelada | E-3, H4 |
| `alvo-base-avaliacao` | B | Autora | Base indexada e qualidade medida | Mesmos RFs de `pro-base-avaliacao` |

## Visão A: protótipo

### A1. Perguntar sobre uma política (`pro-consulta`)

1. A pessoa escreve a pergunta e escolhe o perfil na tela (`pro_ui_gradio`).
2. `pro_grafo` identifica o assunto (via `x_llm`) e escolhe o especialista (`pro_agentes`).
3. O especialista chama `pro_consulta_rag`, que busca em `pro_indice` somente o que o perfil pode ver.
4. `x_llm` re-ordena os trechos e redige a resposta.
5. A tela mostra resposta, assunto e fontes.

**Sem trecho permitido ou relevante:** mensagem padrão de "não encontrei", sem fontes e sem revelar que há conteúdo restrito.

### A2. Pedir algo sensível (`pro-decisao-humana`)

Exemplo: cartão Platinum. Vale para toda aprovação de crédito e toda contestação de fraude.

1. A pessoa pede o cartão; `pro_grafo` marca a ação como sensível se o `x_llm` **ou** a regra de termos indicar.
2. O especialista consulta a política em `pro_consulta_rag`, com o mesmo filtro de perfil.
3. `pro_grafo` pausa, guarda o estado em `pro_snapshot` e registra a pendência em `pro_decisao_humana`.
4. A tela mostra primeiro o aviso de análise humana com protocolo (nada aprovado) e, abaixo, a orientação da política, que não é uma decisão.
5. O(a) aprovador(a) informa o código e decide uma única vez; `pro_grafo` retoma.
6. A pessoa consulta a situação pelo protocolo: em análise, aprovada (simulação), recusada ou não encontrado. Não há aviso ativo.

**Se era só uma dúvida:** a orientação responde e o protocolo pode ser desconsiderado.
**Sem decisão, com erro ou estado perdido:** nada é aprovado. Se a consulta falhar, a pendência é criada mesmo assim.

### A3. Preparar a base e medir a qualidade (`pro-base-avaliacao`)

1. A autora executa `pro_ingestao`, que lê o CSV, divide, categoriza, gera embeddings localmente e grava em `pro_indice`.
2. A autora executa `pro_avaliacao`.
3. A avaliação testa recuperação e acesso em `pro_consulta_rag` e executa gabarito, intenção e casos sensíveis em `pro_grafo`, o mesmo caminho do atendimento.
4. O `x_llm` responde sem RAG e julga; sai a tabela de resultados, com a checagem de falso positivo.

## Visão B: arquitetura-alvo

### B1. Perguntar sobre uma política (`alvo-consulta`)

1. A pessoa se autentica (`x_identidade`); a pergunta passa por `alvo_frontend`, `alvo_borda` e `alvo_bfa`.
2. `alvo_bfa` mascara identificadores, classifica, guarda o snapshot, lê `alvo_catalogo` e delega ao agente (exemplo: `alvo_agente_conta`).
3. O agente consulta `alvo_consulta`, o único que acessa `alvo_indice`.
4. `alvo_bfa` sintetiza e devolve resposta e fontes.

### B2. Pedir cartão Platinum (`alvo-cartao-platinum`)

1. O pedido autenticado chega a `alvo_bfa`, que delega a `alvo_agente_cartao`.
2. O agente consulta a política, guarda o snapshot, registra a solicitação em `alvo_decisao` e devolve "pendente"; a pessoa vê "em análise" e a orientação.
3. O(a) aprovador(a), autenticado(a), decide pela `alvo_borda`; a decisão é gravada e o agente é avisado.
4. Aprovada: o agente relê a decisão, retoma e chama `solicitar_cartao` em `alvo_mcp`, que confere e consome a decisão antes de acionar `x_core_bancario` (simulado). Recusada: a tarefa é cancelada.
5. O agente avisa `alvo_bfa` por webhook; a pessoa consulta a situação quando voltar.

**Aviso perdido:** na consulta de situação, `alvo_bfa` pede o estado ao agente, que relê a decisão.

### B3. Contestar fraude (`alvo-contestacao-fraude`)

Mesmos passos de B2, com `alvo_agente_suporte` e `registrar_contestacao`. Se a transação for de cartão, quem executa é `alvo_agente_cartao`.

### B4. Preparar a base e medir a qualidade (`alvo-base-avaliacao`)

1. A autora executa `alvo_ingestao`, que envia o lote a `alvo_consulta`; esta substitui o índice.
2. A autora executa `alvo_avaliacao`, que usa `alvo_consulta` e `alvo_bfa` e pede julgamento ao `x_llm`.

## RFs sem jornada própria

| RFs | Motivo |
|---|---|
| RF1.1 a RF1.9, RF2.1 a RF2.10, RF4.14, RF4.16 | Documentos, justificativas e portfólio; sem interação com o sistema |
| RF4.2 a RF4.5, RF4.15 | Itens de desenho da visão B; aparecem nos diagramas ou no texto do desenho |
| RF4.11 | Visualização do grafo é artefato de desenvolvimento |
| RF3.15 (extra) | Repetição de A3 com outros tamanhos de trecho; resultado esperado igual (D3) |
| RF4.7, E-2: `criar_conta`, `consultar_saldo`, `consultar_fatura`, prompts | **Lacuna assumida pelo desenho:** só documentais, sem jornada |

## Suposições e trade-offs

| ID | Suposição | Trade-off |
|---|---|---|
| JS1 | Jornadas agrupadas por resultado observável; carga e avaliação são uma só jornada da autora | Menos diagramas; os dois resultados ficam na mesma visão |
| JS2 | Cada visão tem suas próprias jornadas | Repetição entre A e B; não se confunde o implementado com o documental |
| JS3 | As sequências sensíveis desenham o caminho aprovado | Diagramas legíveis; recusa, falta de decisão e aviso perdido ficam só no texto |
| JS4 | Em B, a consulta usa o agente de conta, o crédito usa o de cartão e a contestação o de suporte, como exemplos | Os três agentes aparecem; empréstimo, aumento de limite e contestação de cartão não são desenhados |
| JS5 | Contestação em A é variante de A2, sem sequência própria | Uma sequência a menos; a contestação em A não é visível no diagrama |
| JS6 | Herdada (D-S4, D-S5): pedido sensível também recebe orientação; falso positivo é aceito | A dúvida é respondida, mas abre pendência (W15) e o caminho usa mais chamadas ao LLM |
| JS7 | Herdada (D-S6): situação consultada pela pessoa, sem notificação | Mais simples; o resultado só é visto se ela voltar |

## Lacunas da v1

J1 (resultado em A: consulta por protocolo), J2 (resultado em B: consulta de situação), J3 (política antes da pausa) e J4 (RF3.7 em `pro_avaliacao`) foram resolvidas no desenho.

## Orientação para Geração de Diagramas

- Derivar `sequencia-pro-*` e `sequencia-alvo-*` separadamente, sem unir as visões num Container geral.
- Integrações do desenho que nenhuma jornada percorre: `alvo_agente_conta` para `alvo_mcp`, `alvo_decisao`, `alvo_snapshot_db` e `alvo_bfa` (webhook); `alvo_decisao` para `alvo_agente_conta` (callback).
