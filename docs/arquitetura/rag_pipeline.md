# Pipeline RAG

```mermaid
flowchart LR
  F[1 CSV de políticas] --> C[2 Carga: 1 documento por linha]
  C --> K[3 Chunking recursivo 500] --> O[4 Overlap 100]
  O --> E[5 Embeddings locais e5-small] --> V[(6 ChromaDB)]
  Q([Pergunta + perfil]) --> R[7 Busca por similaridade com filtro de acesso, 8 trechos]
  V --> R --> RR[8 Re-ranking pelo LLM, até 4]
  RR -->|nada acima do corte| N([Não encontrei])
  RR --> G[9 Geração só com os trechos] --> S([10 Resposta + source_documents])
```

## Justificativas
| Etapa | Escolha | Por quê |
|---|---|---|
| Chunking | Recursivo (parágrafos e frases antes de caracteres), 500 | Preserva a unidade de sentido de cada política e serve a textos longos futuros. Neste CSV nenhuma linha é dividida |
| Overlap | 100 | Evita cortar uma regra ao meio em textos longos; hoje não atua |
| Embeddings | `intfloat/multilingual-e5-small`, aberto e local | Dados bancários são sensíveis: o corpus não sai do ambiente na indexação. Proprietário exigiria enviar tudo a terceiros |
| Vector store | ChromaDB | Local, persistente e com filtro por metadado dentro da busca |
| Re-ranking | LLM, até 4 de 8 | A similaridade sozinha traz trechos próximos mas inúteis |

| Vector store | A favor | Contra |
|---|---|---|
| **ChromaDB** | Local, persistência e filtro nativos | Escala não comprovada |
| FAISS | Muito rápido | Metadados, filtro e persistência ficam no código |
| Supabase (pgvector) | Gerenciado, SQL | Leva o conteúdo para fora do ambiente |
