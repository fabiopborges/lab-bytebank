# ADR-003: metadados, chunking e controle de acesso

**Status:** aprovado.

**Metadados:** `id`, `chunk_id`, `origem`, `dominio`, `secao`, `categoria`, `nivel_acesso`. `id`, domínio e seção dão rastreabilidade; `nivel_acesso` filtra; `categoria` (palavra-chave) é descritiva e não controla acesso.

**Chunking:** `RecursiveCharacterTextSplitter` 500/100, que quebra por parágrafos e frases antes de caracteres. **Neste CSV nenhuma linha é dividida** (a maior tem 225 caracteres): o overlap não atua, e 300, 500 e 800 dão o mesmo resultado.

**Acesso:** filtro dentro da busca, em uma única função. `publico` vê `publico`; `interno` vê os dois primeiros; `restrito` vê tudo; perfil inválido vira `publico`. Nível inválido no CSV aborta a carga.

**Trade-offs:** o filtro é a barreira principal contra vazamento (há uma checagem redundante). O perfil é autodeclarado: os testes provam o filtro, não a identidade.
