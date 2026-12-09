# ADR-002: embeddings locais e vector store

**Status:** aprovado.

| Critério | `multilingual-e5-small` (escolhido) | `bge-m3` | API proprietária |
|---|---|---|---|
| Execução | Local, CPU | Local, mais pesado | Externa |
| Dimensão (*) | 384 | 1024 | 1536 ou mais |
| Janela em tokens (*) | 512 | 8192 | milhares |
| Multilíngue | Sim | Sim | Sim |

(*) Conferir nas páginas oficiais dos modelos antes de publicar.

**Decisão:** modelo local, para o corpus não sair do ambiente na indexação. A pergunta e os trechos escolhidos ainda vão ao LLM externo. Plano B: `bge-m3`, se a recuperação falhar.

| Vector store | A favor | Contra |
|---|---|---|
| **ChromaDB** | Local, persistente, filtro dentro da busca | Escala não comprovada |
| FAISS | Rápido em processo | Filtro e persistência ficam por conta do código |
| Supabase (pgvector) | Gerenciado | Leva o conteúdo para fora |
