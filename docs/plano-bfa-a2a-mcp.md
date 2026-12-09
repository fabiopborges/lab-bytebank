# Plano de implementação: BFA, A2A e MCP

Objetivo: transformar em código o que hoje é só desenho ([multiagente.md](arquitetura/multiagente.md), [protocolos_a2a_mcp.md](arquitetura/protocolos_a2a_mcp.md)), sem perder o que já funciona.

**Não é requisito do enunciado**, que pede o desenho. É uma evolução opcional, feita em um branch.

## Ponto de partida
Tudo roda em um processo. O código já separa as peças que precisaremos separar:

| Hoje (código) | Vira |
|---|---|
| `_classificar` e `_rotear` em `src/agents/graph.py` | Supervisor do BFA |
| `_especialista` + `ConsultaRAG` | Um serviço A2A por agente (conta, cartão, suporte) |
| `RegistroDecisoes` e `interrupt_before` | Decisão humana mantida pelo BFA, com snapshots persistentes |
| Ações sensíveis (só texto de orientação) | Ferramentas MCP que executam **após** a aprovação |
| `app.py` chamando `Atendimento` direto | Gradio chamando o BFA por HTTP |

## Andamento
Fases 0 a 3 implementadas. Da Fase 4, estão prontos a integração, o script de subida e a documentação; **a reexecução da avaliação está pendente**, por erros e limite de requisições do Gemini gratuito, e por isso ainda não há medida de que não houve regressão. Duas mudanças em relação ao plano:
- A persistência das pendências usa uma tabela SQLite no BFA ([pendencias.py](../src/bfa/pendencias.py)), e não o checkpoint do LangGraph. O modo local continua com `InMemorySaver`.
- O BFA usa a porta 8200.

## Pendência: reexecutar a avaliação (registrada em 2026-12-09)
É o único item aberto da Fase 4. A primeira tentativa foi interrompida: só terminou a rodada de respostas no modo distribuído, com erros do Gemini, e o resultado não foi publicado.

Com o app desligado (ele disputa a mesma cota), rodar na raiz do projeto:

```bash
mkdir -p docs/avaliacao/fase4
python -m src.avaliacao.rodar docs/avaliacao/fase4/resultados-distribuido.md --distribuido
python -m src.avaliacao.orientacao docs/avaliacao/fase4/orientacao-distribuido.md --distribuido
```

- A primeira rodada levou 44 minutos; as duas devem levar de 1 a 2 horas (estimativa).
- Comparar com as metas da Fase 4 abaixo. Caso marcado como "não medido" não conta: repetir em outro horário.
- Revisar os vereditos à mão, porque o juiz é o mesmo modelo que responde.
- Não sobrescrever `docs/avaliacao/resultados.md` nem `orientacao.md`, que têm a revisão já feita.
- Opcional: as mesmas rodadas sem `--distribuido`, para comparar com o modo local.

## Fases

### Fase 0: sondagem (tamanho P)
Decide com teste, não com suposição.
- Instalar `a2a-sdk` (1.4.1 no PyPI) e `mcp` (2.3.0) em um ambiente separado e subir um exemplo mínimo de cada no Python 3.14.
- Confirmar **qual versão do protocolo cada SDK implementa**. Os exemplos do repositório seguem A2A 1.0.0 e MCP 2026-07-28; se o SDK divergir, ajustamos os exemplos, não o contrário.
- Confirmar o caminho de descoberta do Agent Card e como o SDK trata tarefa que espera uma pessoa.
- **Decisão:** usar os SDKs ou JSON-RPC escrito à mão (mais código, menos dependência).

**Saída:** nota de uma página com versões, decisão e riscos encontrados.

### Fase 1: servidor MCP (tamanho M)
Primeiro porque não depende dos outros e tem o maior valor de segurança.
- **Dados fictícios:** novo `data/clientes_ficticios.json` (saldo, fatura, pedidos). Hoje não existe dado de cliente.
- **Recursos (só leitura):** `consultar_saldo`, `consultar_fatura`. O titular vem do **token da conexão**, nunca dos parâmetros.
- **Ferramentas (mutação):** `solicitar_cartao`, `solicitar_credito`, `registrar_contestacao`, `criar_conta`. Cada uma exige um `decisao_id` **aprovado e de uso único**; sem ele, devolve `isError: true` e não executa nada.
- **Prompts:** um por especialista, tirados dos prompts atuais.
- Transporte local (stdio ou HTTP em `127.0.0.1`).
- **Testes:** ferramenta sem aprovação não muda nada; reutilizar `decisao_id` falha; titular A não lê dado do titular B.

**Pronto quando:** os exemplos JSON de `protocolos_a2a_mcp.md` passam como teste de contrato contra o servidor real.

### Fase 2: agentes como serviços A2A (tamanho G)
- Um serviço por agente (portas 8101 a 8103, só `127.0.0.1`), cada um com seu **Agent Card** (os três já escritos na documentação).
- Cada serviço reaproveita `ConsultaRAG` e o filtro de acesso e passa a chamar o MCP como cliente.
- **Consultas curtas:** resposta direta ou por SSE.
- **Tarefas que esperam uma pessoa:** a tarefa fica pendente e o aviso final sai por **webhook** (polling como reserva), como no desenho.
- O índice do ChromaDB é aberto só para leitura, para os três serviços não competirem na escrita.

**Pronto quando:** cada agente responde sozinho a `SendMessage` e devolve fontes e estado da tarefa.

### Fase 3: BFA com supervisor (tamanho G)
- Serviço HTTP (FastAPI) que recebe a mensagem, **classifica** (reaproveitando `_classificar`), consulta o **catálogo de Agent Cards** e despacha ao agente por A2A.
- Dono da **decisão humana**: pendências, painel do aprovador, decisão única.
- Troca `InMemorySaver` por persistência em SQLite: **pendências sobrevivem a reinício** (limite conhecido hoje).
- O perfil de acesso passa a vir de um **token**, e não da escolha na tela. É o que fecha a lacuna "perfil autodeclarado".
- O Gradio vira cliente do BFA (HTTP), sem importar o grafo.

**Pronto quando:** o fluxo "Quero o cartão Platinum" funciona de ponta a ponta: BFA → agente de cartão → pausa → aprovação → ferramenta MCP → aviso por webhook.

### Fase 4: integração, avaliação e documentação (tamanho M)
- Script único para subir tudo (`scripts/subir_tudo.py`) e teste de ponta a ponta.
- **Reexecutar a avaliação.** Nenhuma meta pode piorar: O1 (8/8), O3 (zero vazamento), O4 (30/30), O5 (zero pedido sensível sem pessoa) e a orientação (27/30).
- Atualizar `visao-geral.md`, `multiagente.md`, README e `evidencias/execucao.md`; novas capturas.
- Trocar "só desenho" por "implementado" apenas no que foi **provado por teste**.

## Regras para não quebrar o que existe
1. **Modo local preservado:** variável `BYTEBANK_MODO=local|distribuido`. O padrão continua `local`, que é o que foi submetido.
2. Trabalho em branch; só entra na `main` com testes e avaliação sem regressão.
3. Todas as portas em `127.0.0.1`; tokens entre serviços; nenhum dado real.
4. Sem chamada extra ao LLM: o custo e o limite da camada gratuita do Gemini ficam como estão.

## Riscos
| Risco | Mitigação |
|---|---|
| SDKs incompatíveis com Python 3.14 ou com a versão dos protocolos | Fase 0; plano B: recriar o ambiente em 3.12 ou escrever JSON-RPC à mão |
| Os protocolos mudam (as versões atuais são recentes) | Registrar a versão usada e testar o contrato |
| Mais processos, mais pontos de falha | Falha fechada: sem resposta do agente, nada é aprovado e o BFA devolve a mensagem segura |
| Superfície de rede nova | Só localhost, token entre serviços, testes de autorização |
| Ficar maior que o benefício | Cada fase entrega algo útil sozinha; parar após a Fase 1 ou 2 é possível |

## Decisões que precisam de você
1. **Vale fazer agora?** O projeto já foi submetido e o enunciado não pede o código. Faria sentido como evolução de portfólio.
2. **SDKs oficiais ou JSON-RPC à mão?** Recomendo os SDKs, se a Fase 0 mostrar compatibilidade.
3. **Escopo mínimo:** só a Fase 1 (MCP) já mostra o ganho mais concreto, ações executadas só com aprovação. As Fases 2 e 3 são as mais trabalhosas.
