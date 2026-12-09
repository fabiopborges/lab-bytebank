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
- **Gestão:** responde por pessoas, prioridades, orçamento e riscos.
- **Especialista:** responde por profundidade técnica, padrões e mentoria, sem gerir pessoas.

Os dois caminhos têm senioridade equivalente e permitem troca.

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
