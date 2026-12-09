# Protocolos A2A e MCP

**Estado:** o [servidor MCP](../../src/servidor_mcp/servidor.py) e os [três agentes A2A](../../src/a2a_agentes/) estão implementados em localhost e ligados ao chatbot pelo [BFA](../../src/bfa/), no modo distribuído (opcional).

## Como os agentes decidem (implementado)
| Passo | Regra |
|---|---|
| Quem chama | Só quem tem o token do BFA; sem ele, apenas o Agent Card é público |
| Perfil | Vem em `message.metadata.perfil`; ausente ou inválido vira `publico` |
| Pedido sensível | `metadata.acao_sensivel` ou os termos da mensagem; o chamador não consegue rebaixar |
| Pendência | `TASK_STATE_WORKING`, com `protocolo` próprio da tarefa |
| Decisão | Novo `SendMessage` na mesma tarefa, com parte `data`: `decisao`, `decisao_id` (o protocolo), `acao`, `argumentos` |
| Titular | Token no cabeçalho `X-Bytebank-Titular-Token`, que não fica gravado na tarefa |
| Execução | Só se o servidor MCP achar a aprovação registrada; qualquer falha mantém a pendência |

Exemplos prontos: [mensagens A2A e schemas MCP](#exemplos-de-mensagens-a2a-e-schemas-mcp).

| Critério | A2A | MCP |
|---|---|---|
| Foco | Agente conversa com agente | Agente usa ferramentas e dados |
| Estado | Tarefas com ciclo de vida | Sem sessão (revisão 2026-07-28): cada pedido leva versão e capacidades em `_meta` |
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

Os campos pedidos no projeto são **nome** (`name`), **descrição** (`description`), **URL** (`supportedInterfaces[].url`), **skills** (`skills`) e **versão** (`version`).

```json
[
  {
    "name": "agente-conta-corrente",
    "description": "Conta, tarifas, Pix e empréstimo",
    "version": "1.0.0",
    "supportedInterfaces": [
      {
        "url": "https://agentes.bytebank.example/conta",
        "protocolBinding": "JSONRPC",
        "protocolVersion": "1.0"
      }
    ],
    "capabilities": {
      "streaming": true,
      "pushNotifications": true
    },
    "defaultInputModes": [
      "text/plain"
    ],
    "defaultOutputModes": [
      "text/plain",
      "application/json"
    ],
    "skills": [
      {
        "id": "politicas_conta",
        "name": "Políticas de conta",
        "description": "Responde sobre conta corrente citando a fonte",
        "tags": [
          "conta_corrente"
        ]
      },
      {
        "id": "solicitar_credito",
        "name": "Empréstimo",
        "description": "Abre pedido de empréstimo, sempre com decisão humana",
        "tags": [
          "conta_corrente"
        ]
      }
    ]
  },
  {
    "name": "agente-cartao-credito",
    "description": "Cartões, fatura e limite",
    "version": "1.0.0",
    "supportedInterfaces": [
      {
        "url": "https://agentes.bytebank.example/cartao",
        "protocolBinding": "JSONRPC",
        "protocolVersion": "1.0"
      }
    ],
    "capabilities": {
      "streaming": true,
      "pushNotifications": true
    },
    "defaultInputModes": [
      "text/plain"
    ],
    "defaultOutputModes": [
      "text/plain",
      "application/json"
    ],
    "skills": [
      {
        "id": "politicas_cartao",
        "name": "Políticas de cartão",
        "description": "Responde sobre cartões citando a fonte",
        "tags": [
          "cartao_credito"
        ]
      },
      {
        "id": "solicitar_cartao",
        "name": "Solicitar cartão",
        "description": "Abre pedido de cartão, sempre com decisão humana",
        "tags": [
          "cartao_credito"
        ]
      }
    ]
  },
  {
    "name": "agente-suporte",
    "description": "Canais, segurança, LGPD e demais temas",
    "version": "1.0.0",
    "supportedInterfaces": [
      {
        "url": "https://agentes.bytebank.example/suporte",
        "protocolBinding": "JSONRPC",
        "protocolVersion": "1.0"
      }
    ],
    "capabilities": {
      "streaming": true,
      "pushNotifications": true
    },
    "defaultInputModes": [
      "text/plain"
    ],
    "defaultOutputModes": [
      "text/plain",
      "application/json"
    ],
    "skills": [
      {
        "id": "politicas_suporte",
        "name": "Políticas de suporte",
        "description": "Responde sobre atendimento e segurança citando a fonte",
        "tags": [
          "suporte"
        ]
      },
      {
        "id": "registrar_contestacao",
        "name": "Contestar transação",
        "description": "Abre contestação, sempre com decisão humana",
        "tags": [
          "suporte"
        ]
      }
    ]
  }
]
```

## Exemplos de mensagens A2A e schemas MCP

Cenário: pedido de cartão Platinum, que exige decisão humana. Nomes de métodos e campos seguem a **A2A 1.0.0** e o **MCP, revisão 2026-07-28**, consultados em 2026-12-09. Os exemplos são testados contra os serviços reais (`tests/test_servidor_mcp.py` e `tests/test_agentes_a2a.py`). As URLs `bytebank.example` são ilustrativas: os serviços rodam em `127.0.0.1`.

### A2A 1: supervisor envia a tarefa ao agente de cartão (`SendMessage`)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "SendMessage",
  "params": {
    "message": {
      "messageId": "msg-001",
      "role": "ROLE_USER",
      "parts": [
        {
          "text": "Quero o cartão Platinum"
        }
      ]
    },
    "configuration": {
      "acceptedOutputModes": [
        "text/plain"
      ],
      "taskPushNotificationConfig": {
        "url": "https://bfa.bytebank.example/a2a/webhook",
        "authentication": {
          "scheme": "Bearer",
          "credentials": "<token>"
        }
      }
    }
  }
}
```

### A2A 2: o agente devolve a tarefa ainda em andamento

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "task": {
      "id": "tarefa-7f3a",
      "contextId": "atendimento-91c2",
      "status": {
        "state": "TASK_STATE_WORKING",
        "message": {
          "messageId": "msg-002",
          "role": "ROLE_AGENT",
          "parts": [
            {
              "text": "Em análise humana. Nada foi aprovado."
            },
            {
              "data": {
                "protocolo": "dec-5521"
              }
            }
          ]
        }
      }
    }
  }
}
```

### A2A 3: aviso por webhook depois da decisão

`POST https://bfa.bytebank.example/a2a/webhook`, com `Content-Type: application/json` (o que o `a2a-sdk` 1.4.1 envia). Aprovada termina em `TASK_STATE_COMPLETED`; recusada, em `TASK_STATE_REJECTED` (escolha deste desenho).

```json
{
  "statusUpdate": {
    "taskId": "tarefa-7f3a",
    "contextId": "atendimento-91c2",
    "status": {
      "state": "TASK_STATE_COMPLETED",
      "timestamp": "2026-12-09T14:30:00Z"
    }
  }
}
```

### MCP 1: schema de uma ferramenta (mutação), item de `tools/list`

```json
{
  "name": "solicitar_cartao",
  "description": "Abre o pedido de cartão já aprovado por uma pessoa",
  "inputSchema": {
    "type": "object",
    "required": [
      "modalidade",
      "decisao_id"
    ],
    "additionalProperties": false,
    "properties": {
      "modalidade": {
        "type": "string",
        "enum": [
          "silver",
          "gold",
          "platinum"
        ]
      },
      "decisao_id": {
        "type": "string",
        "description": "Aprovação de uso único"
      }
    }
  },
  "outputSchema": {
    "type": "object",
    "required": [
      "pedido_id",
      "situacao"
    ],
    "properties": {
      "pedido_id": {
        "type": "string"
      },
      "situacao": {
        "type": "string"
      }
    }
  }
}
```

### MCP 2: chamada e resultado (`tools/call`)

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "solicitar_cartao",
    "arguments": {
      "modalidade": "platinum",
      "decisao_id": "dec-5521"
    },
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "agente-cartao-credito",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "resultType": "complete",
    "isError": false,
    "content": [
      {
        "type": "text",
        "text": "{\"pedido_id\": \"ped-0192\", \"situacao\": \"registrado\"}"
      }
    ],
    "structuredContent": {
      "pedido_id": "ped-0192",
      "situacao": "registrado"
    }
  }
}
```

A aprovação vale uma vez e só para o mesmo titular, ação e argumentos. Fora disso o resultado é `isError: true`, sem executar nada.

### MCP 3: leitura de um recurso (`resources/read`)

O titular vem do token da conexão, nunca dos parâmetros.

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "resources/read",
  "params": {
    "uri": "bytebank://conta/saldo",
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "agente-cartao-credito",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "resultType": "complete",
    "cacheScope": "private",
    "ttlMs": 0,
    "contents": [
      {
        "uri": "bytebank://conta/saldo",
        "mimeType": "application/json",
        "text": "{\"saldo\": 1523.40, \"moeda\": \"BRL\"}"
      }
    ]
  }
}
```

### MCP 4: prompt do especialista (`prompts/get`)

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "prompts/get",
  "params": {
    "name": "especialista_cartao",
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "agente-cartao-credito",
        "version": "1.0.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "result": {
    "resultType": "complete",
    "description": "Instruções do especialista em cartão",
    "messages": [
      {
        "role": "user",
        "content": {
          "type": "text",
          "text": "Responda somente com as políticas recuperadas e nunca afirme que um pedido foi aprovado."
        }
      }
    ]
  }
}
```

Referências: [A2A](https://a2a-protocol.org/latest/specification/) e MCP ([ferramentas](https://modelcontextprotocol.io/specification/latest/server/tools), [recursos](https://modelcontextprotocol.io/specification/latest/server/resources), [prompts](https://modelcontextprotocol.io/specification/latest/server/prompts)).

## Memória
| Tipo | O que guarda | No chatbot |
|---|---|---|
| Semântica | Fatos | Índice de políticas |
| Episódica | O que aconteceu | Atendimentos e solicitações, por pessoa e perfil |
| Procedural | Como agir | Prompts e regras do grafo |

## Observabilidade e avaliação contínua
O protótipo registra etapas sem conteúdo. A avaliação deve ser repetida a cada mudança de prompt, modelo, embeddings ou CSV. Em produção, entrariam traces distribuídos e revisão humana por amostra.
