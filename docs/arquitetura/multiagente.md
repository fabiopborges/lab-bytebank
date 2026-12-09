# Arquitetura multiagente (visão-alvo)

O diagrama é a visão-alvo. Parte dela está implementada em localhost, no **modo distribuído** (opcional); o modo padrão executa o [grafo](grafo.md) em um único processo.

| Peça do diagrama | Situação |
|---|---|
| BFA com supervisor, catálogo de Agent Cards | Implementado ([código](../../src/bfa/)) |
| Agentes de conta, cartão e suporte por A2A | Implementado ([código](../../src/a2a_agentes/)) |
| Servidor MCP: ferramentas, recursos e prompts | Implementado ([código](../../src/servidor_mcp/)); os agentes usam só as ferramentas |
| Decisão humana | Implementado no BFA, com aprovador simulado |
| Snapshots | Parcial: pendências e tarefas em SQLite; não há fotografia antes e depois de cada passo |
| API Gateway / Load Balancer e autenticação real | Não implementado: tokens fixos, só em `127.0.0.1` |

```mermaid
flowchart LR
  P([Pessoa]) --> FE[Front-end Gradio] --> GW[API Gateway / Load Balancer]
  GW --> BFA[BFA com supervisor]
  BFA --- CAT[("Catálogo de Agent Cards<br/>nome, descrição, URL, skills, versão")]
  BFA <-->|A2A| CC[Agente conta corrente]
  BFA <-->|A2A| CA[Agente cartão]
  BFA <-->|A2A| SU[Agente suporte]
  CC & CA & SU --> RAG[Consulta fundamentada] --> IDX[(Índice)]
  CC & CA & SU -->|MCP| MCP
  subgraph MCP[Servidor MCP]
    T["Ferramentas (mutações): criar_conta, solicitar_cartao, solicitar_credito, registrar_contestacao"]
    RE["Recursos (leituras): consultar_saldo, consultar_fatura"]
    PR[Prompts por especialista]
  end
  CC & CA & SU -->|pausa antes da ação sensível| HITL["Human-in-the-Loop<br/>aprovação de crédito (qualquer valor)<br/>contestação de fraude"]
  A([Aprovador]) --> GW --> HITL
  BFA -.snapshot.-> SN[(Snapshots)]
  CC & CA & SU -.snapshot antes e depois da decisão.-> SN
```
