# Time de IA do Bytebank

Planilha com a aba de carreira em Y: [Google Sheets](https://docs.google.com/spreadsheets/d/e/2PACX-1vT45aBomFO189QcSYNPN8jdCEV93HYSizMHmkXoiedlsWCagAy3jqOh_R_Hqt0ovzHrMn6WFuhbNZJ6/pubhtml).

| Cargo | Nível | Relação com o projeto | Carreira em Y |
|---|---|---|---|
| Engenheiro(a) de dados | Pl | Carga, metadados e índice | Especialista |
| Analista de dados | Jr/Pl | Indicadores de qualidade | Gestão ou especialista |
| Cientista de dados | Pl/Sr | Avaliação e calibração | Especialista |
| DPO | Sr | Dados pessoais e LGPD | Gestão |
| Engenheiro(a) de IA | Pl/Sr | RAG, agentes, HITL | Especialista |
| Líder de IA | Sr | Prioridades e riscos | Gestão |

## Carreira em Y

Todos começam em uma base técnica comum. A partir do nível sênior, cada cargo pode seguir **gestão** (pessoas, prioridades, orçamento e riscos) ou **especialista** (profundidade técnica, padrões e mentoria, sem gerir pessoas). Os dois caminhos têm senioridade e remuneração equivalentes, e é possível trocar.

```mermaid
flowchart BT
  B["Base técnica comum: Júnior → Pleno → Sênior"]
  B --> G1["GESTÃO: Coordenação"] --> G2["Gerência"] --> G3["Diretoria"]
  B --> E1["ESPECIALISTA: Staff"] --> E2["Principal"] --> E3["Distinguished"]
  G2 -. troca de caminho .- E2
```

| Cargo | Caminho de gestão | Caminho de especialista | Tendência |
|---|---|---|---|
| Engenheiro(a) de dados | Coordenação de engenharia de dados → Gerência de dados: equipe, prioridades de ingestão e orçamento | Sênior → Staff em engenharia de dados: arquitetura de pipelines, metadados e qualidade do índice | Especialista |
| Analista de dados | Coordenação de analytics → Gerência de indicadores: metas de atendimento e comunicação com a diretoria | Sênior → Especialista em métricas: desenho de indicadores, análise de causa e experimentos | Gestão ou especialista |
| Cientista de dados | Coordenação de ciência de dados → Gerência: portfólio de experimentos e aceite de modelos | Sênior → Principal em ciência de dados: avaliação de LLMs, calibração e vieses | Especialista |
| DPO | Gerência de privacidade → Diretoria de riscos e conformidade: programa de LGPD e relação com a ANPD | Especialista em privacidade e IA: avaliações de impacto, anonimização e revisão técnica de decisões automatizadas | Gestão |
| Engenheiro(a) de IA | Liderança técnica → Gerência de engenharia de IA: equipe, roadmap e LLMOps | Sênior → Arquiteto(a) ou Principal de IA: agentes, RAG, protocolos e padrões | Especialista |
| Líder de IA | Gerência de IA → Diretoria de dados e IA: estratégia, orçamento e governança | Retorno ao eixo técnico como Principal ou Arquiteto(a) de IA: referência e mentoria, sem gestão de pessoas | Gestão |

A tendência indica o caminho mais comum, não uma restrição.

## RACI
R executa, A responde, C é consultado, I é informado.

| Atividade | Líder | Eng. IA | Eng. dados | Cientista | DPO | Analista |
|---|---|---|---|---|---|---|
| Atualizar políticas no índice | A | C | R | I | C | I |
| Mudar modelo ou prompt | A | R | I | C | C | I |
| Publicar avaliação | A | C | I | R | I | C |
| Incidente com dado pessoal | I | R | C | I | A | I |

## Plano de resposta a incidente
1. **Detectar:** vazamento de nível, ação sensível sem decisão ou resposta sem fonte (tolerância zero).
2. **Conter:** desligar o atendimento automático e encaminhar ao atendimento humano.
3. **Avaliar:** o DPO decide se há dado pessoal e se cabe comunicar a ANPD e os titulares (LGPD, art. 48), com o prazo vigente.
4. **Corrigir:** causa raiz, teste que reproduz o caso, nova avaliação.
5. **Registrar:** relatório sem culpabilização.
