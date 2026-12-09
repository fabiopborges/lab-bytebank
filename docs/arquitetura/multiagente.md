# Arquitetura multiagente (visão-alvo, documental)

**Não implementada.** O protótipo executa o [grafo](grafo.md) em um único processo.

```mermaid
flowchart LR
  P([Pessoa]) --> FE[Front-end Gradio] --> GW[API Gateway / Load Balancer]
  GW --> BFA[BFA com supervisor]
  BFA --- CAT[(Catálogo de Agent Cards)]
  BFA <-->|A2A| CC[Agente conta corrente]
  BFA <-->|A2A| CA[Agente cartão]
  BFA <-->|A2A| SU[Agente suporte]
  CC & CA & SU --> RAG[Consulta fundamentada] --> IDX[(Índice)]
  CC & CA & SU -->|MCP| MCP
  subgraph MCP[Servidor MCP]
    T[Ferramentas: criar_conta, solicitar_cartao, solicitar_credito, registrar_contestacao]
    RE[Recursos: consultar_saldo, consultar_fatura]
    PR[Prompts por especialista]
  end
  CC & CA & SU -->|pausa antes da ação sensível| HITL[Decisão humana]
  A([Aprovador]) --> GW --> HITL
  BFA -.snapshot.-> SN[(Snapshots)]
  CC & CA & SU -.snapshot antes e depois da decisão.-> SN
```
