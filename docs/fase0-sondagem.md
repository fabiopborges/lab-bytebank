# Fase 0: sondagem dos SDKs

Testes de 2026-12-09, Python 3.14.10, em ambiente separado, com servidor e cliente por HTTP em `127.0.0.1`.

## Decisão
**Usar os SDKs oficiais**: `a2a-sdk[http-server,sqlite]==1.4.1` e `mcp==2.3.0`. JSON-RPC à mão não é necessário.

| Item | Resultado |
|---|---|
| Protocolo | A2A `1.0` e MCP `2026-07-28`, os mesmos dos exemplos |
| Dependências | `pip install --dry-run` com `requirements.txt`: só acrescenta pacotes |
| Descoberta | `/.well-known/agent-card.json` |
| Tarefa à espera de pessoa | Fica em `TASK_STATE_WORKING`; um segundo `SendMessage` com `taskId` a conclui ou recusa |
| Reinício | Com `DatabaseTaskStore` (SQLite) a tarefa pendente continua e pode ser decidida |
| Decisão repetida | Tarefa terminada recusa nova mensagem |
| Titular no MCP | `TokenVerifier` + `get_access_token().subject`; sem token, HTTP 401 |

## O que muda na implementação
1. **Webhook em localhost:** `validate_push_notification_url` recusa `127.0.0.1`. O BFA precisa de um validador próprio, com lista fixa de URLs permitidas (não desligar a validação).
2. **Webhook recebe mais que o fim:** chegam também a criação e os estados intermediários. O BFA filtra por estado, e o `Content-Type` é `application/json`.
3. **Cabeçalho `A2A-Version: 1.0`:** sem ele o servidor assume 0.3 e devolve erro.
4. **Argumento a mais é ignorado:** o schema gerado não tem `additionalProperties: false`. A Fase 1 precisa impor e testar a recusa.
5. **Mensagens de erro:** usar `ToolError` com texto escolhido por nós; exceção comum vira mensagem genérica.
6. **Audiência do token:** ligar `validate_token_resource=True`.

## Não testado
- Persistência da configuração de webhook após reinício (`DatabasePushNotificationConfigStore`).
- Nova tentativa quando o webhook falha. O polling continua como reserva.
- SSE (`SendStreamingMessage`).
- Quem pode decidir uma tarefa: o exemplo não tinha autenticação no A2A, então qualquer chamador local decidiria. A Fase 3 precisa exigir o token do BFA.

**Depois, na Fase 2:** SSE e persistência do webhook após reinício foram testados (`tests/test_agentes_a2a.py`), e o A2A passou a exigir token. Continua sem teste a nova tentativa de webhook.
