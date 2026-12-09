# Protocolos A2A e MCP (desenho, não implementado)

| Critério | A2A | MCP |
|---|---|---|
| Foco | Agente conversa com agente | Agente usa ferramentas e dados |
| Estado | Tarefas com ciclo de vida | Sessão com o servidor; cada chamada é pontual |
| Complexidade | Descoberta, tarefas, notificações | Menor: ferramentas, recursos, prompts |
| No Bytebank | Supervisor e especialistas | Especialistas e operações bancárias |

## Conectividade A2A
| Mecanismo | Como funciona | Uso |
|---|---|---|
| Polling | Cliente pergunta o estado | Reserva, quando um aviso se perde |
| SSE | Servidor transmite a resposta | Consultas curtas nos 3 agentes |
| Webhook | Servidor avisa ao terminar | Tarefas que esperam uma pessoa (crédito, contestação) |

### Mecanismo adotado por agente
| Agente | Consultas | Tarefas com pessoa | Reserva |
|---|---|---|---|
| Conta corrente | SSE | Webhook (empréstimo) | Polling |
| Cartão de crédito | SSE | Webhook (cartão, limite) | Polling |
| Suporte | SSE | Webhook (contestação de fraude) | Polling |

## Agent Cards
```json
[
  {"name": "agente-conta-corrente", "description": "Conta, tarifas, Pix e empréstimo", "url": "https://agentes.bytebank.example/conta", "version": "1.0.0", "skills": [{"id": "politicas_conta"}, {"id": "solicitar_credito"}]},
  {"name": "agente-cartao-credito", "description": "Cartões, fatura e limite", "url": "https://agentes.bytebank.example/cartao", "version": "1.0.0", "skills": [{"id": "politicas_cartao"}, {"id": "solicitar_cartao"}]},
  {"name": "agente-suporte", "description": "Canais, segurança, LGPD e demais temas", "url": "https://agentes.bytebank.example/suporte", "version": "1.0.0", "skills": [{"id": "politicas_suporte"}, {"id": "registrar_contestacao"}]}
]
```

## Exemplos ilustrativos
Conferir os nomes de método e campos na versão vigente das especificações antes de implementar.

Mensagem A2A (JSON-RPC):
```json
{"jsonrpc": "2.0", "id": "1", "method": "message/send",
 "params": {"message": {"role": "user", "messageId": "m-001",
   "parts": [{"kind": "text", "text": "Quero o cartão Platinum"}]}}}
```

Ferramenta MCP (muta dados):
```json
{"name": "solicitar_cartao", "description": "Abre a solicitação aprovada",
 "inputSchema": {"type": "object", "required": ["modalidade", "decisao_id"],
   "properties": {"modalidade": {"enum": ["silver", "gold", "platinum"]}, "decisao_id": {"type": "string"}}}}
```

Recurso MCP (só leitura; o titular vem do token, nunca do pedido):
```json
{"uri": "bytebank://conta/saldo", "name": "consultar_saldo", "mimeType": "application/json"}
```

## Memória
| Tipo | O que guarda | No chatbot |
|---|---|---|
| Semântica | Fatos | Índice de políticas |
| Episódica | O que aconteceu | Atendimentos e solicitações, por pessoa e perfil |
| Procedural | Como agir | Prompts e regras do grafo |

## Observabilidade e avaliação contínua
O protótipo registra etapas sem conteúdo. A avaliação deve ser repetida a cada mudança de prompt, modelo, embeddings ou CSV. Em produção, entrariam traces distribuídos e revisão humana por amostra.
