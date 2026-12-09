# IA e ML: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto").
- **Insumos:** `entendimento v1 / PRD v1.0`; `desenho v1` (com H1 a H4); enunciado e CSV originais; fontes web consultadas em 2026-12-08 (seção 10).
- **Status:** recomendação. A formalização em ADR é de Trade-offs e ADR.

## 0. O que muda desde o PRD (ler primeiro)

| Fato verificado | Consequência |
|---|---|
| `gpt-4o-mini` (snapshot `2024-07-18`) será desligado na API da OpenAI em **2027-01-14**; substituto indicado: `gpt-6-luna` | Não adotar o modelo citado no PRD e no enunciado: o projeto pararia semanas depois de entregue |
| `gpt-5-mini` e `gpt-5-nano` saem em **2026-12-11** | Também descartados |
| `gemini-2.5-flash` descontinuado em 2026-12-01; chamadas redirecionadas para `gemini-3.5-flash-lite` | "Gemini Flash" precisa virar um id explícito |
| Criação self-serve de fine-tuning na OpenAI encerra em **2026-12-15** | Reforça a escolha por RAG |
| Plataforma Evals da OpenAI encerrada em 2026-11-30; `langchain-classic` (onde está `QAEvalChain`) tem manutenção de segurança anunciada só até dezembro de 2026 | Escrever o LLM-juiz próprio (seção 7) |

A autora deve registrar no repositório que trocou o modelo do enunciado e por quê.

## 1. Onde IA é necessária e onde não é

| Função | IA? | Porquê |
|---|---|---|
| Busca semântica e redação da resposta | Sim | Perguntas em linguagem livre; RF3.4 a RF3.8 |
| Re-ranking | Exigido (RF3.8), ganho não demonstrado | Com 50 trechos, medir com e sem antes de afirmar benefício |
| Classificação de intenção e de ação sensível | Sim (RF4.9) | Palavras-chave seriam mais baratas, mas não distinguem bem "como funciona" de "quero pedir" |
| Categoria semântica | **Não** | Regra por palavra-chave (RF3.3) |
| Filtro de acesso, síntese, decisão de aprovar | **Não** | Código determinístico e pessoa. Nenhum LLM decide acesso nem crédito |
| Conformidade de acesso na avaliação | **Não** | Comparação de `nivel_acesso` por código |

**Construir vs. serviço gerenciado:** nenhum modelo é treinado. LLM como API gerenciada (sem GPU, sem requisito que pague hospedagem própria); embeddings com modelo aberto pré-treinado, rodando no processo.

## 2. LLM

| Opção | Preço pago (US$ por 1M tokens, entrada / saída) | Dados | Avaliação |
|---|---|---|---|
| **OpenAI `gpt-6-luna`** | 0,10 / 0,50 | API não treina por padrão; logs de abuso até 30 dias | **Recomendado** |
| Gemini `gemini-3.5-flash-lite` | 0,30 / 2,50 | Camada paga não usa para melhoria; **gratuita usa, com possível revisão humana** | **Alternativa sem custo**, só com dados fictícios |
| Gemini `gemini-3.8-flash` | 0,75 / 3,75 até 2026-12-31; 1,50 / 7,50 depois | Idem | Não no atendimento: mais caro sem requisito que peça |
| LLM aberto local | Sem preço por token | Nada sai do ambiente | Não no protótipo: exige hardware e download pesado no Colab; reavaliar para produção |

**Recomendação:** `gpt-6-luna`, com esforço de raciocínio `none` (subir para `low` só se a avaliação mostrar necessidade; o padrão é `medium` e encarece a saída).

- **Trade-off:** a página de preços não lista camada gratuita para ele, então exige crédito pago. Se a autora não puder pagar, usar `gemini-3.5-flash-lite` gratuito, declarando que os termos do Google pedem para não enviar informação sensível, confidencial ou pessoal nessa camada. Nunca usar dado real.
- Provedor e id do modelo em **um só ponto de configuração** (`.env`), para trocar sem mexer no grafo.
- Não presumir `temperature=0`: a página do `gpt-6-luna` não cita o parâmetro. Confirmar no primeiro teste.
- Custo por pergunta (hipótese de ~1,9 mil tokens de entrada e 0,4 mil de saída nas 3 chamadas, sem tokens de raciocínio): cerca de US$ 0,0004 no `gpt-6-luna` e US$ 0,0016 no Flash-Lite pago. Ordem de grandeza; a estimativa formal é de Estimativa de Custo. Limites da camada gratuita não foram verificados.
- Produção em banco: contrato, retenção zero (na OpenAI depende de aprovação), residência e transferência internacional são decisão de Segurança e Compliance. Residência no Brasil não foi verificada.

## 3. Embeddings

| Critério (RF2.8) | **`multilingual-e5-small`** | `bge-m3` | `text-embedding-3-small` / `gemini-embedding-001` |
|---|---|---|---|
| Execução | Local, CPU | Local, mais pesado | API externa |
| Licença | MIT | MIT | Proprietária |
| Dimensão | 384 (*) | 1024 | 1536 / 3072 (*) |
| Janela (tokens) | 512 (*) | 8192 | ~8 mil / ~2 mil (*) |
| Português | Multilíngue, inclui `pt` | Multilíngue | Multilíngue |
| Preço por 1M tokens | zero | zero | US$ 0,02 / US$ 0,15 |

(*) Conhecimento do modelo, não confirmado nas páginas consultadas; conferir antes de publicar o ADR.

**Recomendação:** `intfloat/multilingual-e5-small` local.

- **Porquê:** o corpus (inclusive `interno` e `restrito`) não sai do ambiente na indexação, custo zero, e 512 tokens sobram para linhas com menos de 300 caracteres.
- **Limite honesto:** os 4 trechos selecionados e a pergunta **continuam indo para o LLM externo**. Embedding local reduz a exposição, não a elimina.
- **Trade-off:** adiciona `sentence-transformers`/`langchain-huggingface` e `torch` ao `requirements.txt` e um download na primeira execução. Não há medição em português feita por nós para este modelo.
- **Plano B:** se o recall@8 falhar no conjunto de avaliação, trocar para `bge-m3` e reindexar.
- **Cuidados:** aplicar os prefixos `query: ` e `passage: ` (sem levá-los ao texto enviado ao LLM), normalizar vetores, fixar a revisão do modelo.
- **Efeito no desenho:** `x_embeddings` deixa de existir nas visões A e B (e nos diagramas C4).

## 4. RAG vs. fine-tuning (RF2.7)

| Critério | **RAG** | Fine-tuning |
|---|---|---|
| Custo | Por consulta; sem treino | Treino a cada mudança, mais inferência |
| Atualizar política | Editar o CSV e reindexar | Novo treino |
| Fonte citável (O2) | Nativa | Não há |
| Acesso por nível (O3) | Filtro antes do LLM | Conteúdo fica nos pesos; não há filtro confiável por perfil |
| Onde seria melhor | Fatos que mudam e exigem fonte | Tom, formato, classificação em alto volume |

**Recomendação:** RAG. Fine-tuning só voltaria à mesa para o classificador, com volume e conjunto rotulado que hoje não existem.

**Ressalva:** as 50 linhas cabem inteiras num prompt (filtrado por perfil), o que seria mais simples e provavelmente tão ou mais preciso. RAG se justifica aqui por requisito explícito, fontes por trecho e evolução do corpus, não por necessidade de volume.

## 5. Chunking e vector store

**Chunking:** manter `RecursiveCharacterTextSplitter` 500/100 (RF3.2). Cada linha já é uma unidade semântica: resultam 50 trechos e o overlap não atua (D3).

- RF3.15: rodar 300/500/800, relatar que são idênticos e por quê. Opcionalmente acrescentar 150/30, que de fato divide linhas, para mostrar o efeito.
- Justificativa do tipo (RF2.2): divisão recursiva por parágrafo e sentença antes de caractere; serve para políticas longas futuras.

**Vector store:** confirmo **ChromaDB** local.

- Filtro dentro da consulta: `nivel_acesso` com `$in` nos níveis do perfil.
- FAISS: no wrapper do LangChain o filtro de metadado é aplicado depois da busca, o que pode devolver menos candidatos que o pedido.
- Supabase (pgvector): leva o conteúdo para fora e não há requisito de servidor.
- Configurar métrica de cosseno explicitamente. Com 50 vetores, busca aproximada (ANN) não traz ganho mensurável; não alegar.

## 6. Re-ranking e geração

- **Uma chamada** pontua os até 8 candidatos, com saída Pydantic `[{id, score 0-10}]`.
- O código aceita só ids que estavam nos candidatos, desempata pela ordem de similaridade e, se a saída for inválida, usa os 4 primeiros por similaridade (todos já filtrados).
- Alternativa não adotada: cross-encoder local (sem custo e sem saída de dados), pois RF3.8 pede pontuação pelo LLM. É o candidato natural para produção.
- Geração: só com os trechos recebidos, tratados como dado e não como instrução; mencionar exceções presentes neles.

**Lacuna no desenho (regra estrutural 3 e S6):** a busca por similaridade quase sempre devolve algum trecho permitido, mesmo irrelevante. Um perfil `publico` que pergunta algo `interno` receberá 8 trechos públicos, então "zero trechos" quase nunca ocorre. Recomendo duas barreiras:

1. Se nenhum score do re-ranking passar de um corte (calibrado fora do conjunto de avaliação), responder "não encontrei" sem chamar a geração.
2. A geração devolve `{encontrado, resposta}`; com `encontrado=false`, sai a mensagem padrão e fontes vazias.

## 7. Classificador de intenção

Uma chamada, como no desenho, com enums fechados (`Literal`) para `classificacao` e `acao_sensivel`.

- Prompt com definição de cada classe e poucos exemplos que **não** estejam no conjunto de teste. `rh`, `seguranca` e fora de domínio vão para `suporte` (S5).
- Regra de sensibilidade: perguntar sobre a regra é `nenhuma`; pedir a ação é sensível; **na dúvida, sensível** (custa carga humana, não aprovação indevida).
- Saída inválida ou erro: avisar que não foi possível processar e encaminhar ao atendimento humano; nunca seguir como `nenhuma`.
- Medição proposta (os casos são de Testes e Qualidade):
  - Intenção (O4): ao menos 30 casos, 10 por classe; 90% = 27/30. Relatar matriz de confusão.
  - Sensibilidade (O5): ao menos 20 casos, com pedidos reais e perguntas parecidas. Meta: nenhum pedido sensível classificado como `nenhuma`; relatar também os falsos positivos. Acertar a amostra não garante 100% em uso real.

## 8. Avaliação com LLM-juiz

**Dataset `avaliacao_qa.csv`:** `id, pergunta, perfil, gabarito, fatos_obrigatorios, ids_esperados, tipo`. Tipos: factual, exceção por perfil (3x4, 7x8), sem resposta, acesso negado. Mínimo 8 pares; recomendo 16 a 24. Gabarito escrito antes de rodar o sistema, e coerente com o que o perfil pode ver.

| Camada | Como | Meta |
|---|---|---|
| Recuperação | Código: `ids_esperados` presentes nos 8 e nos 4 | Diagnóstico (mostra se o re-ranking ajuda ou atrapalha) |
| Conformidade de acesso | Código: níveis dos trechos enviados ao LLM; busca de conteúdo proibido na resposta, com revisão humana | 0 violações (O3) |
| Factualidade | LLM-juiz | >= 80% (O1) |

**Juiz:**

- Recebe pergunta, gabarito, fatos obrigatórios e resposta, sem saber se veio com ou sem RAG. Devolve `{fatos_faltantes[], afirmacoes_sem_suporte[], justificativa, veredito: correto|incorreto}`.
- Correto = todos os fatos obrigatórios e nenhuma afirmação contrária ou inventada. Para separar alucinação, uma segunda verificação compara a resposta com os trechos enviados.
- Preferir juiz de outra família (ex.: `gemini-3.8-flash` julgando `gpt-6-luna`), se houver a segunda chave. Senão, usar o mesmo modelo e declarar o viés de autoavaliação.
- **Calibração:** incluir respostas propositalmente erradas como controle e revisar manualmente 100% dos vereditos (a amostra é pequena). Relatar a concordância juiz x pessoa.
- Rodar 3 vezes e publicar as três; registrar data, ids dos modelos, revisão dos embeddings e versão dos prompts.
- Ajustar prompt ou corte olhando o conjunto de avaliação contamina o resultado; se ocorrer, declarar.
- Com vs. sem RAG (RF3.9, RF3.12): o banco é fictício, então a versão sem RAG tende a errar quase tudo. Isso mostra a fundamentação, não a qualidade comparada de modelos.
- Com 8 pares, cada erro vale 12,5 pontos: publicar "7/8", não só a porcentagem.

## 9. Riscos e encaminhamentos

| Risco | Impacto | Tratamento | Dono |
|---|---|---|---|
| Descontinuação de modelos (já atingiu o PRD) | Alto | Id em configuração; reexecutar a avaliação a cada troca; conferir a página de descontinuações antes da entrega | Autora |
| Alucinação ou omissão de exceção | Alto | Fontes, abstenção, testes 3x4 e 7x8 | IA / Testes |
| Pedido sensível não reconhecido | Alto para O5 | Seção 7; nada é executado sem decisão humana | IA / Testes |
| Dados enviados a API externa; camada gratuita com uso para melhoria | Alto em cenário real | Só dados fictícios; termos e residência antes de produção | Segurança e Compliance |
| Injeção de prompt na pergunta, no conteúdo ou contra o juiz | Médio | Saídas estruturadas e validação por código | Segurança e Compliance |
| Viés: classificador e busca podem ir pior com escrita informal, erros ou regionalismos | Médio | Incluir essas variações nos casos de teste | Testes; reflexo regulatório com Segurança e Compliance |
| Explicabilidade em crédito e fraude: fonte e score do LLM não explicam uma decisão | Médio no protótipo | Decisão é humana e registrada com justificativa; exigências legais (inclusive LGPD) a definir | Segurança e Compliance |
| Degradação: políticas mudam, sem vigência (L7); índice desatualizado | Médio | Reindexar a cada mudança e reavaliar | Autora |
| Custo e cota: 3 chamadas por pergunta, mais juiz | Médio | Re-ranking em chamada única; estimativa formal | Estimativa de Custo |

**Plataforma de dados:** nenhuma. Não há treino nem volume; Dados e Analytics não é acionado.

**Para ADR (Trade-offs e ADR):** decisão 4 do desenho (`gpt-6-luna`, alternativa Gemini, e `multilingual-e5-small` local) e decisão 5 (RAG). Vector store e chunking ficam como nota.

**Para Desenho:** remover `x_embeddings` e avaliar a regra de abstenção (seção 6).

## 10. Fontes

- [OpenAI: descontinuações](https://developers.openai.com/api/docs/deprecations), [preços](https://developers.openai.com/api/docs/pricing), [`gpt-6-luna`](https://developers.openai.com/api/docs/models/gpt-6-luna), [uso de dados](https://developers.openai.com/api/docs/guides/your-data)
- [Gemini: preços](https://aistudio.google.com/docs/pricing), [termos](https://aistudio.google.com/docs/terms), [notas de versão](https://ai.google.dev/gemini-api/docs/changelog) (o redirecionamento do 2.5 Flash vem do resumo da busca, não de leitura direta da página)
- [`bge-m3`](https://huggingface.co/BAAI/bge-m3), [`multilingual-e5-small`](https://huggingface.co/intfloat/multilingual-e5-small) (licença e idioma conferidos)
- [Referência `langchain-classic`](https://reference.langchain.com/python/langchain-classic/langchain_classic) (via resumo da busca)
