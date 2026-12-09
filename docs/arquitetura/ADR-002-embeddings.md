# ADR-002: embeddings locais e vector store

**Status:** aprovado.

| Critério | `multilingual-e5-small` (escolhido) | `bge-m3` | API proprietária |
|---|---|---|---|
| Execução | Local, CPU | Local, mais pesado | Externa |
| Dimensão | 384 | 1024 | Varia por modelo |
| Janela em tokens | 512 | 8192 | Varia por modelo |
| Multilíngue | Sim | Sim | Sim |

Valores conferidos em 2026-12-09: e5-small no modelo instalado; `bge-m3` na [página do modelo](https://huggingface.co/BAAI/bge-m3).

**Decisão:** modelo local, para o corpus não sair do ambiente na indexação. A pergunta e os trechos escolhidos ainda vão ao LLM externo. Plano B: `bge-m3`, se a recuperação falhar.

| Vector store | A favor | Contra |
|---|---|---|
| **ChromaDB** | Local, persistente, filtro dentro da busca | Escala não comprovada |
| FAISS | Rápido em processo | Filtro e persistência ficam por conta do código |
| Supabase (pgvector) | Gerenciado | Leva o conteúdo para fora |
