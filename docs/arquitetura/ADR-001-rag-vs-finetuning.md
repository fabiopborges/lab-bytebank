# ADR-001: RAG em vez de fine-tuning

**Status:** aprovado.

| Critério | RAG | Fine-tuning |
|---|---|---|
| Custo | Por consulta, sem treino | Treino a cada mudança, mais inferência |
| Atualizar política | Editar o CSV e reindexar | Novo treino |
| Fonte citável | Sim | Não |
| Acesso por perfil | Filtro antes do LLM | Conteúdo fica nos pesos |
| Melhor para | Fatos que mudam e exigem fonte | Tom, formato, classificação em alto volume |

**Decisão:** RAG, por exigência de fonte, controle de acesso e atualização, não por volume.

**Trade-offs:** as 53 linhas caberiam inteiras em um prompt, o que seria mais simples. O ganho do re-ranking não foi demonstrado. Fine-tuning poderia voltar para o classificador, com volume e dados rotulados.
