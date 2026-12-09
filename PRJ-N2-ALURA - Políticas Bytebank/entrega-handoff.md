# Entrega e Handoff: PRJ-N2-ALURA - Políticas Bytebank

**Status: LIBERADO com ressalvas (seção 5), por Fabio Borges em 2026-12-08.**
Versão v2 (2026-12-08), sobre o desenho v3. Nenhum código existe nem foi testado. ADRs 238 a 244 **Aprovados** (o 244 foi registrado depois da liberação) (revisor registrado nos arquivos: Fabio Borges, 2026-12-08).

**Registro da liberação:** o Orquestrador recebeu diretamente de Fabio Borges a resposta "Libero com ressalvas" em 2026-12-08 e registrou o status acima.


## 1. Por onde começar

Caminhos relativos à pasta da demanda; os ADRs ficam em `adrs/` na raiz do projeto.

| Ordem | Ler | Para quê |
|---|---|---|
| 1 | `comunicacao-stakeholders.md` (v2) | Resumo para não técnicos |
| 2 | `desenho.md` (v3) | Referência vigente. Onde outro documento divergir, vale este |
| 3 | ADRs abaixo | O porquê de cada decisão |
| 4 | `documentacao-final.md` (v2) | Pacote consolidado e desalinhamentos D-01 a D-14 |
| 5 | `riscos.md` (v2) | Riscos e mitigação |
| 6 | `jornadas.md` (atualizado para o desenho v3) e `visao-prototipo/diagramas/` | Passos e C4 do que será construído |

`visao-alvo/` é documental: não gera implementação neste backlog.

### ADRs

| ADR | Decisão | Épicos | Atenção na implementação |
|---|---|---|---|
| 238 | Protótipo local e alvo documental | todos | Exceções, só no protótipo, ao ADR 002 e à borda padrão |
| 239 | Pré-filtro por metadado, 3 níveis, padrão `publico` | E3 | Única barreira contra vazamento |
| 240 | HITL fail-closed, duas barreiras, decisão de uso único; caminho sensível também mostra a política | E4, E6 | Orientação pode soar como decisão (RK22); contestação sem parecer jurídico (W13) |
| 241 | `gemini-3.5-flash-lite` gratuito e embeddings locais | E2, E3, E6 | Só dado fictício |
| 242 | RAG em vez de fine-tuning | E2, E3 | Ganho do re-ranking não demonstrado |
| 243 | Contratos do alvo e índice exclusivo da consulta | E7 | Decisão pode ficar sem execução (RK21) |
| 244 | Supervisor dentro do BFA (visão-alvo) | E7 | Ponto único de falha (W10) |

## 2. Épicos iniciais (proposta, ainda não lançados em Jira/Linear)

Responsável pela execução: a autora. A ordem segue a dependência técnica; os MVPs são os do PRD.

| ID | Épico | MVP | Depende de | Pronto quando | Fonte |
|---|---|---|---|---|---|
| E0 | Confirmar com o avaliador qual documento segue (Q6) e confirmar Q5 e Q7 | antes de tudo | - | Respostas registradas | entendimento §12 |
| E1 | Base do repositório: configuração, segredos fora do git, versões, id do modelo em um só ponto; conferir cota e descontinuação | - | - | K2, K3 e RK07 atendidos | desenho §4; seguranca §2 |
| E2 | Ingestão e índice: CSV com linhas `restrito` fictícias, chunking, categoria, embeddings locais, ChromaDB | 3 | E1 | Nível inválido aborta a carga | desenho §3, §4 |
| E3 | Consulta fundamentada: filtro, 8 candidatos, re-ranking para 4, fontes, abstenção, falhas fechadas | 3 | E2 | Matriz de acesso passa nos 3 perfis; toda resposta gerada tem fonte | desenho §2 a §4; testes §6 |
| E4 | Grafo e decisão humana: intenção, regra de termos, especialistas, orientação da política, pausa, protocolo, decisão única | 4 | E3 | Zero falso negativo no conjunto sensível; texto fixo antes da orientação; falha na consulta não impede a pendência | ADR 240; desenho §2.3, §4 |
| E5 | Interface Gradio local com painel do aprovador e aviso de simulação | 4 | E4 | K1, K4, K8 e K9 atendidos | desenho §4; seguranca §2 |
| E6 | Avaliação pelo grafo: gabarito antes da execução, intenção, sensíveis, falso positivo, revisão manual das orientações | 3 e 4 | E3, E4 | Nenhuma pergunta informativa sem orientação; taxa de marcação indevida publicada; O1 a O5 medidos ou "documentado, não medido" | ADR 240; desenho §4; riscos RK22 |
| E7 | Documentos da autora: governança, planilhas, glossário, Agent Cards, comparação A2A x MCP, `.drawio`/`.png`, README, portfólio | 1, 2 e 4 | Paralelo; README fecha por último | README declara troca de modelo, linhas `restrito`, o que é só documental, simulação e chunking sem efeito | documentacao-final §11 |

Transversal em E3 a E5: log estruturado sem texto de pergunta, trecho, resposta ou chave, e checagem redundante de acesso (observabilidade §3).

Se o prazo apertar (RK06): preservar o MVP 3 e os testes de acesso e de ação sensível.

## 3. Quem responde o quê

Dúvidas chegam a Entrega e Handoff, que só encaminha.

| Área | Agente de referência | Documento |
|---|---|---|
| Escopo e requisitos | Entendimento e Escopo | `entendimento.md` |
| Componentes, fluxos, regra de termos | Desenho de Arquitetura | `desenho.md` |
| Dados | Modelagem de Dados | `modelagem-de-dados.md` |
| Segurança e compliance | Segurança e Compliance | `seguranca.md` |
| Infraestrutura | Infraestrutura e Deployment | `infraestrutura.md` |
| Custo | Estimativa de Custo | `custo.md` |
| Observabilidade | Observabilidade | `observabilidade.md` |
| Testes e qualidade | Testes e Qualidade | `testes-e-qualidade.md` |
| Modelos, RAG, avaliação com juiz | IA e ML | `ia-ml.md` |
| Jornadas | Jornadas do Usuário | `jornadas.md` |
| Decisões e ADRs | Trade-offs e ADR | `adrs/adr-238` a `adr-244` |
| Riscos | Riscos e Mitigação | `riscos.md` |

Fora do time de agentes: base legal, retenção e contestação de fraude são de DPO e Jurídico; volume, orçamento, provedor e plantão são do negócio.

## 4. Gate de saída do Orquestrador

| # | Item | Situação | Evidência |
|---|---|---|---|
| 1 | Suposições e trade-offs escritos | **Atendido** | `jornadas.md` agora tem JS1 a JS7; os demais já registravam |
| 2 | Nenhuma dúvida sem resposta ou sem escalar | **Atendido com ressalva** | ADR 240 aprovado; Q5 e Q7 registradas como não confirmadas; RK02 e RK21 com resíduo aceito nos ADRs 241 e 243. D-07 (alerta A3) e o critério de RK22 proposto a Testes seguem sem resposta do dono, apenas registrados |
| 3 | Pacote final com os documentos de entrada | **Atendido com ressalva** | Documentos presentes; desalinhamentos na seção 5 |
| 4 | Aprovação humana | **Atendido, com ressalvas** | Resposta "Libero com ressalvas" dada por Fabio Borges ao Orquestrador em 2026-12-08 |

**Resultado:** pacote liberado com ressalvas.

## 5. Ressalvas conhecidas

- Testes, Segurança e Custo não reavaliaram o desenho v3. Modelagem, infraestrutura, observabilidade e IA e ML também seguem na v1.
- Diagramas regerados sem inspeção visual.
- `documentacao-final.md`, `riscos.md` e `comunicacao-stakeholders.md` (v2) foram escritos antes da aprovação do ADR 240: ainda o tratam como Proposto, pedem a decisão e mantêm RK22 e RK01 como "aceite proposto".
- `documentacao-final.md` ainda chama `jornadas.md` de v1 defasado (D-05) e cita este handoff como defasado (D-14).
- `jornadas.md` foi atualizado depois da ciência do operador, que o considerava não reavaliado.
- **Suposição não confirmada (Q5, S5):** `rh`, `seguranca` e fora de domínio caem em `suporte`. Pode distorcer O4.
- **Suposição não confirmada (Q7, S10):** o time especifica; governança, planilhas, README e código são da autora.
- Visão B é documental; contestação de fraude depende de parecer jurídico antes de implementar.

## 6. Depois da confirmação

Status registrado pelo Orquestrador.

## 7. Suposições e limites deste handoff

- A divisão em épicos é proposta deste agente, sem estimativa por épico.
- O fato de os diagramas não terem sido inspecionados vem do relato do coordenador.
- Trade-off: o resumo evita reabrir tudo para planejar, mas cada épico exige a fonte indicada.
