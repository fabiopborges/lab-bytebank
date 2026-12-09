# Human-in-the-Loop: cartão Platinum

**Gatilho:** toda aprovação de crédito (qualquer valor) e toda contestação de fraude. Marca o LLM **ou** a regra de termos (`src/agents/sensivel.py`).

```mermaid
sequenceDiagram
  actor P as Solicitante
  participant G as Grafo
  actor A as Aprovador
  P->>G: Quero o cartão Platinum
  G->>G: classifica, consulta a política
  G->>G: interrupt_before decisao_humana (snapshot)
  G-->>P: em análise + protocolo + orientação (não é decisão)
  A->>G: código + aprovar ou recusar (uma única vez)
  G->>G: retoma do snapshot
  P->>G: consulta o protocolo
  G-->>P: aprovada (simulação) ou recusada
```

## Passo a passo
1. **`interrupt_before=["decisao_humana"]`:** o grafo para antes do nó de decisão.
2. **Snapshot:** o checkpointer guarda o estado sob o `thread_id`, que é o protocolo.
3. **Decisão humana:** o aprovador aprova ou recusa.
   A orientação mostrada ao solicitante vem da política: a busca usa um assunto fixo por tipo de pedido (crédito ou fraude), nunca texto da pessoa, e o texto não pode prometer aprovação.
4. **Retomada:** o grafo continua do snapshot. Aprovada, informa a aprovação (simulação).
5. **Cancelamento:** recusada, a solicitação é encerrada sem executar nada.

- Sem decisão, com erro ou com reinício do processo, nada é aprovado.
- O aprovador vê só protocolo, tipo, mensagem e data.
- **Limite conhecido:** não há garantia de que todo pedido em texto livre seja reconhecido. Nos 20 casos sensíveis rotulados, a regra de termos sozinha deixa passar 8; somada ao LLM, não houve pedido sem reconhecimento nesses 20 casos (uma rodada).
- Registrar a contestação só após aprovação pode não ser admissível: exige parecer jurídico antes de produção.
