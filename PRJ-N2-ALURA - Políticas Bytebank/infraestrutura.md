# Infraestrutura e Deployment: PRJ-N2-ALURA - Políticas Bytebank

- **Versão:** v1 (2026-12-08), execução única (teto "enxuto").
- **Insumos:** `desenho v1 (entendimento v1 / PRD v1.0 + respostas do operador de 2026-12-08)`; `substrate/compendium.md` (cópia de trabalho de 2026-12-08); documentação pública do Gradio e do Colab, consultada em 2026-12-08.
- **Citação por outros agentes:** `infraestrutura v1 (desenho v1 / PRD v1.0)`.

## 1. Decisões

| Visão | Hospedagem | Provedor de cloud | Critério |
|---|---|---|---|
| A. Protótipo (executável) | Máquina local da autora; Colab só como apoio para ingestão e avaliação | **Nenhum** | Deploy em cloud fora de escopo (PRD); custo baixo (RNF5); o conteúdo indexado fica local |
| B. Alvo (documental) | Referência: contêineres e banco gerenciado, atrás de gateway e balanceador | **Não escolhido** (seção 4) | Não há volume, latência, disponibilidade, orçamento nem residência confirmada que diferenciem as opções |

Ressalva sobre a visão A: as chamadas a `x_llm` (e a `x_embeddings`, se houver) levam perguntas e trechos para fora da máquina. "Local" vale para a execução e o armazenamento, não para todo o dado.

## 2. Visão A: componente x hospedagem

| Componente | Como roda |
|---|---|
| P1 `pro_ui_gradio` | Servidor do Gradio dentro do `app.py`, com `share=False`, acessado pelo navegador da própria máquina |
| P2 `pro_grafo`, P3 `pro_agentes`, P4 `pro_consulta_rag`, P5 `pro_decisao_humana` | Módulos no mesmo processo Python do `app.py` |
| P6 `pro_snapshot` | Memória do processo; termina com ele |
| P7 `pro_ingestao` | Script executado sob demanda, antes de subir o app |
| P8 `pro_indice` | ChromaDB embarcado, persistido em pasta local fora do versionamento (é reconstruível a partir do CSV) |
| P9 `pro_avaliacao` | Script ou notebook sob demanda, local ou Colab |
| CSV de políticas e `avaliacao_qa.csv` | Arquivos versionados no repositório do projeto |
| `x_llm` | API externa; provedor e modelo não são decididos aqui (desenho §8) |
| `x_embeddings` | API externa se o modelo for proprietário; se for open source, roda dentro de P4 e P7, com download do modelo na primeira execução |

**Entrega do ambiente (RNF4, RNF1):** Python 3.10+, `requirements.txt` com versões fixadas, `.env` a partir de `.env.example`. Sem contêiner: nenhum requisito pede, e `venv` atende "ambiente limpo". Ordem: instalar, `ingestao`, `app`.

### Local x Colab

| Critério | Local | Colab (camada gratuita) |
|---|---|---|
| Persistência do índice e do repositório | Fica em disco | A VM dura no máximo 12 h e é apagada quando ociosa; assumir que o índice se perde e reindexar a cada sessão |
| Interface Gradio | Restrita à máquina com `share=False` | O Gradio cria link público automaticamente; o link vale 1 semana e qualquer pessoa com ele usa o app |
| Termos de uso | Sem restrição de plataforma | O FAQ proíbe, no gratuito, usar uma interface web como interface principal em vez do notebook |
| Ambiente | Depende da máquina da autora | Pronto no navegador |

**Resultado:** o app Gradio roda local. Colab serve para P7 e P9 em notebook.

**Por que o link público importa:** o perfil é autodeclarado e o painel do aprovador não tem autenticação (W2). Num link público, qualquer pessoa escolhe `restrito` e aprova crédito. Se uma demonstração remota for inevitável: só dados fictícios, autenticação do Gradio ligada, sessão curta, e conferir antes os termos do Colab. O tratamento de segurança é do agente de Segurança.

### Escala e disponibilidade

Um usuário por vez, sem meta de latência, volume ou disponibilidade. Não há réplica, redundância nem backup.

| Falha | Efeito e recuperação |
|---|---|
| Processo reinicia | Snapshots e pendências se perdem; reenviar o pedido. Nada é aprovado (W4) |
| Índice apagado ou corrompido | Rodar a ingestão de novo |
| Troca do modelo de embeddings | Apagar o índice e reindexar (W6) |
| LLM indisponível ou cota esgotada | Mostrar erro, sem resposta sem fonte e sem concluir ação sensível (recomendação). É a dependência que limita a demonstração (R8) |

**API Gateway e Load Balancer:** não existem na visão A. Há um processo e um usuário local. É uma exceção à borda padrão da casa (compêndio §1).

## 3. Visão B: referência de hospedagem (documental, não implantada)

| Componentes | Forma de hospedagem | Escala e disponibilidade (referência, sem meta) |
|---|---|---|
| T1 `alvo_frontend` | Contêiner | Réplicas atrás do balanceador; sessão do Gradio exige afinidade |
| T2 `alvo_borda` | Gateway e balanceador gerenciados do provedor escolhido | Redundância do próprio serviço |
| T3 `alvo_bfa`, T5 a T7 (agentes), T8 `alvo_mcp`, T9 `alvo_consulta`, T12 `alvo_decisao` | Um contêiner por serviço (ADR 002) | Sem estado local, com réplicas; T3 e agentes dependem de T14 para retomar em qualquer réplica. T3 e T9 são pontos únicos lógicos (W10): no mínimo 2 réplicas se surgir meta de disponibilidade |
| T4 `alvo_catalogo` | Arquivo de configuração versionado, publicado com T3 | Acompanha T3 |
| T10 `alvo_ingestao`, T15 `alvo_avaliacao` | Tarefa em lote sob demanda | Reexecução em caso de falha |
| T11 `alvo_indice` | ChromaDB como serviço, com volume persistente | Instância única na referência, portanto ponto de falha; recuperável por reindexação. Produto de produção não decidido (desenho) |
| T13 `alvo_decisao_db`, T14 `alvo_snapshot_db` | MongoDB gerenciado | Replica set e backup. T13 guarda decisões e não é reconstruível |
| `x_llm`, `x_embeddings`, `x_core_bancario` | Externos; o core é simulado | Cota e disponibilidade do fornecedor |

### API Gateway e Load Balancer (T2)

| Tráfego | Passa por T2? |
|---|---|
| T1 para T3 (HTTPS, resposta em SSE) | Sim. Sem buffering e com tempo limite compatível com o SSE |
| Navegador para T1 | Sim, pelo balanceador |
| Aprovador para T12 | Sim, em rota própria, com acesso separado do solicitante (suposição I-S1) |
| A2A, MCP, consulta a T9, callbacks e webhooks | Não. Rede interna, sem exposição pública; autenticação entre serviços é de Segurança (W10) |

No gateway: término de TLS, autenticação e limite de requisições (protege também o gasto com LLM). No balanceador: distribuição entre réplicas e verificação de saúde. Nenhuma regra de negócio em T2.

## 4. Provedor da visão-alvo: por que não há escolha agora

| Critério | Situação nesta demanda |
|---|---|
| Residência e LGPD | Não confirmada (R7). Mesmo se exigida, não elimina AWS, Azure, GCP nem OCI, que têm região no Brasil; on-prem também atenderia |
| Latência | Sem meta |
| Custo total | Sem volume nem teto; nenhum preço foi levantado |
| Maturidade do serviço | Os componentes usam capacidades comuns (contêiner, gateway, balanceador); MongoDB gerenciado precisa ser conferido na região do provedor |
| Vendor lock-in | Contêineres e MongoDB reduzem; gateway é o ponto mais específico de provedor |
| O que o time já opera | Não informado |

Escolher hoje seria preferência, não critério. A existência de um serviço específico na região brasileira e o preço dele **não foram verificados**. A decisão deve ser reaberta se o alvo virar projeto, com: volume, meta de disponibilidade e latência, exigência de residência, orçamento e ambiente que o banco já opera. Nesse momento cabe acionar Pesquisa e Benchmarking e Estimativa de Custo.

## 5. Suposições, trade-offs, pendências e ADR

| ID | Suposição | Trade-off |
|---|---|---|
| I-S1 | A tela do aprovador entra pela borda (o desenho mostra a ligação direta a T12) | Uma rota a mais no gateway; evita expor T12 |
| I-S2 | A autora dispõe de máquina capaz de rodar Python 3.10+ e, se for o caso, o modelo de embeddings local | Se não dispuser, Colab vira o ambiente do app, com as restrições da seção 2 |
| I-S3 | O avaliador do curso aceita execução local, sem URL pública | Quem avalia precisa instalar ou ver evidências no README |

**Trade-off geral:** execução local custa pouco e não publica o app, mas não prova escala, disponibilidade nem isolamento entre serviços (W11).

| Pendência | Dono | Suposição adotada |
|---|---|---|
| Local de processamento e retenção de dados em `x_llm` e `x_embeddings` | IA e ML / Segurança | Pode ser fora do Brasil; usar só dados fictícios |
| Compatibilidade do checkpointer do LangGraph com MongoDB (T14) | Pesquisa e Benchmarking | Compatível; não verificado |
| Rota do aprovador pela borda (I-S1) | Desenho de Arquitetura | Passa por T2 |
| Chaves no Colab e link público do Gradio | Segurança | Chave fora do notebook; sem link público |

**Sinalização para Trade-offs e ADR (nenhum ADR criado aqui):** formalizar, de preferência dentro da decisão 1 do desenho (§9, duas visões), que (a) o protótipo roda local, sem provedor de cloud e sem borda, e (b) o provedor da visão-alvo fica deliberadamente em aberto, nos termos da seção 4 (ADR 001).

## Fontes

- [Gradio: Sharing Your App](https://www.gradio.app/guides/sharing-your-app)
- [Google Colab FAQ](https://research.google.com/colaboratory/faq.html)
- [Google Cloud: região de São Paulo](https://cloud.google.com/blog/products/gcp/gcp-arrives-in-south-america-with-launch-of-sao-paulo-region?hl=en)
- [Oracle: região de Vinhedo](https://www.oracle.com/br/cloud/cloud-regions/vinhedo/)
- [AWS sa-east-1 (agregador, não oficial)](https://cloudprice.net/aws/region/sa-east-1)
- [Regiões na América Latina, usada para o Azure Brazil South (agregador, não oficial)](https://bnamericas.com/en/features/spotlight-latin-americas-public-cloud-regions)
