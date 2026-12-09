# Riscos e Mitigação: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v2 (2026-12-08). Atualização curta sobre a v1: só o que muda com o `desenho v3`, o ADR 240 reescrito e a aprovação dos demais ADRs.
- **Insumos:** `entendimento v1 / PRD v1.0`; `desenho v3`; `testes-e-qualidade v1` (sobre o desenho v1); `seguranca v1`; `ia-ml v1`; `custo v1`; ADRs 238, 239, 241, 242 e 243 (**Aprovados** por Fabio Borges em 2026-12-08); ADR 240 (**Proposto**).
- **Visões:** A = protótipo local (executável); B = arquitetura-alvo (documental).
- **Aceites:** "Aceito (ADR n)" é risco assumido em ADR aprovado. "Aceite proposto" ainda depende da pessoa indicada; o que está só no ADR 240 não foi aceito.

**Prioridade:** P1 = impacto alto e probabilidade média ou alta; P2 = alto e baixa, ou médio e média ou alta; P3 = demais. Impacto (I) e probabilidade (P) são julgamento deste agente (A alta/alto, M média/médio, B baixa/baixo), não medição.

**`[NEGÓCIO]`** marca o que engenharia não decide sozinha (seção 4).

## 1. P1: tratar primeiro

| ID | Risco | I x P | Resposta | Quem |
|---|---|---|---|---|
| RK22 `[NEGÓCIO]` | **Texto gerado soa como decisão:** o caminho sensível agora mostra a orientação junto do protocolo, e a pessoa pode entender que o pedido foi aprovado ou a contestação registrada (ADR 240) | A x M | **Mitigar:** texto fixo antes e rótulo "não é uma decisão" (desenho §2.3); revisar à mão todas as orientações dos casos sensíveis e reprovar as que afirmem aprovação, execução ou registro (critério proposto a Testes). **Aceite proposto** do resíduo: rótulo reduz, não elimina | Autora; revisor do ADR 240 |
| RK02 `[NEGÓCIO]` | **Dado real enviado à camada gratuita do Gemini**, que usa o conteúdo para melhorar produtos, com possível revisão humana. Só há aviso na tela e no README; **nada impede tecnicamente** (ADR 241) | A x M | **Mitigar:** aviso, app só local, sem log, só perguntas fictícias na avaliação e na demonstração. Propor a Desenho e Segurança um bloqueio por padrão (CPF, cartão, e-mail, telefone) antes do envio, que não está no desenho v3 e não pega nome nem relato livre. Resíduo **aceito (ADR 241)**, só com dado fictício; se essa premissa cair, o ADR cai junto | Fabio Borges (aceite); DPO antes de qualquer dado real |
| RK03 `[NEGÓCIO]` | **Contestação de fraude só é registrada após aprovação humana, sem validação jurídica** (W13). Pode não ser admissível, e afetar prazos e direitos do cliente | A x M (P não avaliada; M para priorizar) | **Mitigar:** parecer de Jurídico ou especialista antes de implementar B. Até lá, B não é dada como aprovada e a contestação de A é declarada simulação. Se o parecer for contrário, Desenho separa o registro (imediato) da decisão sobre o mérito e revê o ADR 240 | Jurídico/especialista; operador aciona |
| RK04 | **Pedido sensível escapa das duas barreiras** e não chega ao aprovador (W3). Nada é aprovado, mas O5 falha | A x M | **Mitigar:** 20 casos ou mais, com escrita informal e erros de digitação; zero falso negativo; ampliar a lista a cada falha. Relatar que a amostra não prova 100% | Autora |
| RK05 | **Metas declaradas como cumpridas sem prova:** Testes não reavaliou o desenho v3; O1 usa 8 pares; juiz é o mesmo modelo que gera; O4 e O5 dependem de conjuntos ainda não criados | A x M | **Mitigar:** rodar o plano de `testes-e-qualidade` §6 sobre a v3; gabarito antes da execução; revisar 100% dos vereditos; publicar "7/8" e 3 rodadas; o que não for medido sai como "documentado, não medido" | Autora |
| RK06 `[NEGÓCIO]` | **Prazo e equipe de uma pessoa:** 4 MVPs em 11 a 15 dias; RAG no app (H1), HITL executável e conjuntos rotulados aumentam o esforço; MVP 4 pode sair raso | A x M | **Mitigar:** priorizar MVP 3 (PRD §11); ordem de corte: itens "extra", depois acabamento do MVP 1. Não cortar testes de acesso nem de ação sensível | Autora |

## 2. P2

| ID | Risco | I x P | Resposta | Quem |
|---|---|---|---|---|
| RK01 `[NEGÓCIO]` | **Falso positivo abre pendência para simples dúvida** (W15): carga no aprovador, e quem consultar o protocolo pode ver "recusada". Era P1: a v3 passa a responder a dúvida | M x A | **Mitigar:** texto fixo manda desconsiderar o protocolo; publicar a taxa de marcação indevida; ajustar a lista sem perder caso sensível; reprovar pergunta informativa sem orientação (desenho §4). **Aceite proposto** do resíduo. A orientação ainda pode ser "não encontrei" ou "indisponível" | Autora; revisor do ADR 240 |
| RK07 | **Descontinuação de modelos e mudança da camada gratuita** (W14); datas em 2.1 | M x A | **Mitigar:** id do modelo em um único ponto; conferir a página de descontinuações antes da entrega; reavaliar a cada troca | Autora |
| RK08 | **Vazamento de `interno`/`restrito`:** o filtro é a única barreira (W1) | A x B | **Mitigar:** uma só função; testes de §6.2 nos 3 perfis, perfil inválido, caminho `k=4` e pedido de "ignore o filtro"; checagem redundante (`observabilidade` A1) | Autora |
| RK09 `[NEGÓCIO]` | **Perfil autodeclarado e código de aprovador compartilhado** em A (W2): quem acessa vira `restrito` e, com o código, aprova | A x B | **Aceito (ADR 239)**, só local e com dado fictício: `127.0.0.1`, `share=False`, declarar no README. Mitigação adicional: desabilitar a página de API do Gradio (`seguranca` K9, não citado no desenho). Sem demonstração remota | Fabio Borges (aceite) |
| RK10 | **Chave de API exposta** no repositório público ou em notebook | A x B | **Mitigar:** `.env` fora do git, conferência antes de publicar, verificação de segredos ativa; chave vazada é revogada (K2, K3) | Autora |
| RK11 `[NEGÓCIO]` | **B tratada como pronta:** sem código (W11), pontos únicos (W10), core sem contrato; base legal, retenção, transferência internacional, sigilo bancário e normas do BC/CMN não validados; identidade e índice de produção não escolhidos | A x B | **Mitigar:** rotular B como documental em README e diagramas; condicionar implementação a parecer de DPO/Jurídico (inclui explicação de critérios de crédito, LGPD art. 20), nova revisão de Segurança e Testes e metas de volume e disponibilidade | Operador; DPO/Jurídico |
| RK12 | **Cota gratuita esgota** durante avaliação ou demonstração (W7): 3 chamadas por pergunta, agora também no caminho sensível (antes 1); O1 pelo grafo soma a classificação; ~15/min e 500/dia, número **não oficial**. `custo v1` não reflete isso | M x M | **Mitigar:** conferir a cota na conta; avaliar em lotes e fora do dia da demonstração; guardar evidências. Alternativa paga custa centavos, mas muda H6 | Autora |
| RK13 | **Corte de relevância sem calibração** (W12): abstém demais ou de menos | M x M | **Mitigar:** calibrar com perguntas fora do conjunto de avaliação; testar os casos de abstenção | Autora |
| RK14 | **Injeção de prompt** na pergunta, no conteúdo ou contra o juiz (W9) | M x M | **Mitigar:** K6 (dado delimitado, saída validada, LLM sem ferramentas, filtro fora do LLM). Resíduo **aceito (ADR 242)** | Fabio Borges (aceite) |
| RK15 `[NEGÓCIO]` | **Avaliador do curso diverge das escolhas:** PRD x enunciado, modelo trocado, linhas `restrito` acrescentadas, A2A/MCP só no desenho | M x M | **Mitigar:** confirmar com o avaliador (`entendimento` Q6); declarar no README cada desvio e o motivo | Autora |
| RK16 | **Pacote inconsistente:** artefatos sobre desenhos anteriores estão defasados (`desenho` §8 e §11) e o ADR 240 não foi revisado | M x A | **Mitigar:** na montagem, vale o desenho v3 e cada divergência é marcada; revisão humana do ADR 240 antes de dar o pacote por final | Documentação Final; líder técnico |

### 2.1 Datas de modelos (registradas em `ia-ml` e `custo`, não reconferidas aqui)

| Data | Evento | Efeito no projeto |
|---|---|---|
| 2026-11-30 | Plataforma Evals da OpenAI encerrada | Nenhum: juiz próprio |
| 2026-12-01 | `gemini-2.5-flash` descontinuado, com redirecionamento (resumo de busca ou terceiros) | Tutoriais com esse nome podem usar outro modelo sem aviso |
| 2026-12-11 | `gpt-5-mini` e `gpt-5-nano` saem | Não usar |
| 2026-12-15 | Fim do fine-tuning self-serve na OpenAI | Nenhum: RAG (ADR 242) |
| Dezembro de 2026 | Fim anunciado da manutenção de segurança do `langchain-classic` | Não usar `QAEvalChain` |
| 2027-01-01 | Preço do `gemini-3.8-flash` dobra | Só se for adotado |
| 2027-01-14 | `gpt-4o-mini` (PRD e enunciado) desligado | Já substituído |
| 2027-05-07 | `gemini-3.1-flash-lite`: desligamento a partir daqui | Não usar como alternativa |

Para o `gemini-3.5-flash-lite` escolhido, os insumos não registram data de desligamento. Isso não garante que não haja: conferir.

## 3. P3

| ID | Risco | I x P | Resposta | Quem |
|---|---|---|---|---|
| RK17 | Reinício apaga pendências (W4); solicitante não é avisado | B x M | **Aceito (ADR 238)** em A: nada é aprovado; reenviar | Fabio Borges (aceite) |
| RK18 | Sem vigência nem precedência entre políticas (W8): resposta omite exceção | M x B | **Mitigar:** testar pares 3x4 e 7x8; gerar mencionando exceções; reindexar a cada mudança | Autora |
| RK19 | Sem classe "fora de domínio" (W5): `suporte` genérico distorce O4 | B x M | **Aceite proposto:** abstenção cobre a resposta; relatar matriz de confusão | Líder técnico |
| RK20 | CSV fictício tomado como fonte legal; linhas `restrito` e gabarito visíveis no repositório público | B x M | **Mitigar:** declarar no README; não citar o CSV como base legal na governança | Autora |
| RK21 | Em B, decisão tomada fica sem execução se ninguém consultar a situação (ADR 243) | M x B | **Aceito (ADR 243)** no alvo documental. Antes de implementar B, propor reconciliação periódica das decisões não consumidas | Fabio Borges (aceite); Desenho |

## 4. Para Comunicação com Stakeholders: decisões de negócio

| Risco | Pergunta a decidir | Recomendação | Quando |
|---|---|---|---|
| RK03 | A contestação pode esperar aprovação humana para ser registrada? | Pedir parecer; não afirmar que o fluxo é admissível | Antes de implementar B |
| RK22 e RK01 | Aprova-se o ADR 240: orientação gerada junto do protocolo e pendências abertas por simples dúvida? | Aprovar com a revisão manual das orientações e a taxa publicada | Antes da demonstração |
| RK02 | Já aceito (ADR 241): informar, não redecidir | Manter só dado fictício e uso local | Antes do primeiro uso |
| RK06 | O que se corta se o prazo apertar? | Preservar MVP 3 e os testes de acesso e HITL | No início |
| RK09 | Já aceito (ADR 239): informar, não redecidir | Só local | Antes da publicação |
| RK11 | O alvo pode ser apresentado como solução pronta? | Não: é proposta documental | Em toda apresentação |
| RK15 | Qual documento o avaliador segue? | Perguntar | No início |

## 5. Herança: o que o desenho já endereçou

"Endereçado" é no papel: nada foi testado, e Testes e Segurança não reavaliaram a v2 nem a v3.

| Sinalização | Situação na v3 | Resíduo |
|---|---|---|
| Q1 abstenção sem gatilho | Endereçado (§2.2) | RK13 |
| Q2 HITL só por LLM | Endereçado (§2.3) | RK01, RK04, RK22 |
| Q3 painel expõe outros perfis | Endereçado (§4) | RK09 |
| Q4 avaliação não chama o grafo | Endereçado: O1, O2, O4 e O5 pelo grafo | RK05 |
| Q5 fluxo humano incompleto | Endereçado (§4) | RK17 |
| Q6 falhas do LLM | Endereçado (§2.4) | RK12 |
| Q7 callback e webhook | Parcial | RK21 |
| Q8 reuso de decisão; Q9 acesso ao índice | Endereçados (M2, M1) | RK11 |
| RNF1, 7 e 8 "não atende" | Endereçados (§4, configuração e entrega) | RK10 |
| CF1 a CF3 de Segurança (B) | Endereçados (§5) | Máscara não pega nome nem relato livre (RK02, RK11) |

## 6. Suposições e limites

- Não foram lidos como fonte de riscos: `infraestrutura`, `modelagem-de-dados`, `observabilidade` e `jornadas`; só o que os demais artefatos citam deles.
- RK22 e RK01 vêm da leitura do desenho, não de execução. O snapshot passa a guardar a orientação, filtrada pelo perfil de quem perguntou; ela não vai ao aprovador (coberto por RK08).
- Datas, cotas, termos e afirmações legais são os dos insumos; nada foi reconsultado.
- A entrada de Testes usada é `testes-e-qualidade.md` (não existe `qualidade.md` na pasta).
