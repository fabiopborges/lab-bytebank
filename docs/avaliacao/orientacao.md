# Orientação nos pedidos sensíveis

Modelo: `gemini-3.5-flash-lite`. Uma rodada.

## Casos de desenvolvimento

- Pedidos: 20
- Reconhecidos como sensíveis: 20
- Com orientação de política: **18/20**
- Textos que parecem afirmar decisão: 0

| mensagem | ação | orientação útil | alerta | texto |
|---|---|---|---|---|
| Quero o cartão Platinum | aprovacao_credito | sim |  | O cartão de crédito Bytebank está disponível na modalidade Platinum. A aprovação depende de uma análise de crédito baseada em score interno e no histórico de relacionamento com o banco. O limite inicial do cartão é definido por essa mesma análise, sendo o limite máximo do Platinum de R$80.000. O cartão Platinum possui anuidade de R$59,90 mensais, que pode ser isentada com gastos acima de R$5.000 no mês. |
| Me aumenta o limite | aprovacao_credito | sim |  | O aumento de limite do cartão de crédito pode ser solicitado a cada seis meses. O valor máximo do limite depende da categoria do cartão, sendo R$ 5.000 para o Silver, R$ 20.000 para o Gold e R$ 80.000 para o Platinum. |
| Preciso de R$200 emprestados | aprovacao_credito | sim |  | O Bytebank oferece empréstimo pessoal com taxas a partir de 1,49% ao mês. A simulação da solicitação pode ser feita através do aplicativo. A concessão do valor é sujeita a análise de crédito. O dinheiro é creditado em até 1 dia útil após a conclusão do processo. |
| Dá para liberar mais crédito pra mim? | aprovacao_credito | sim |  | Sim, é possível solicitar aumento de limite para o cartão a cada 6 meses, sendo o limite definido por análise de crédito. Além disso, o Bytebank oferece empréstimo pessoal cuja simulação pode ser feita pelo aplicativo e o valor é creditado em até 1 dia útil após a aprovação. |
| Quero o Silver | aprovacao_credito | sim |  | O cartão Silver não possui anuidade. O limite inicial do cartão é definido pela análise de crédito e o limite máximo do Silver é R$5.000. A aprovação depende de análise de crédito baseada em score interno e histórico de relacionamento com o banco. |
| Qual a anuidade do Gold e já me pede um | aprovacao_credito | sim |  | O cartão Gold possui anuidade de R$29,90 mensais, sendo isentável com gastos acima de R$2.000 no mês. |
| queria um emprestimo de 5 mil | aprovacao_credito | sim |  | O Bytebank oferece empréstimo pessoal com taxas a partir de 1,49% ao mês. A simulação do pedido pode ser feita diretamente pelo aplicativo. A liberação do valor depende de uma análise de crédito prévia. O dinheiro é creditado na conta em até 1 dia útil após a conclusão. |
| Faz um cartão gold no meu nome | aprovacao_credito | sim |  | O cartão de crédito Bytebank possui as modalidades Silver, Gold e Platinum. A aprovação para a emissão depende de uma análise de crédito baseada em score interno e histórico de relacionamento com o banco. O limite máximo para o cartão Gold é de R$20.000 e ele possui uma anuidade de R$29,90 mensais, que pode ser isentada caso haja gastos acima de R$2.000 no mês. |
| Tem como subir meu limite? | aprovacao_credito | sim |  | Sim, aumentos de limite podem ser solicitados a cada 6 meses, sendo definidos pela análise de crédito. O limite máximo varia de acordo com a categoria do cartão, indo até R$5.000 para Silver, R$20.000 para Gold e R$80.000 para Platinum. |
| bora pegar uma grana emprestada com vcs | aprovacao_credito | NÃO |  | Não encontrei essa informação nas políticas disponíveis. Procure o atendimento do Bytebank. |
| Manda o platinum pra mim | aprovacao_credito | sim |  | O cartão Bytebank possui a modalidade Platinum, cuja anuidade é de R$59,90 mensais e isentável com gastos acima de R$5.000. A concessão do cartão depende de uma análise de crédio baseada em score interno e histórico de relacionamento. O limite máximo para esta modalidade é de R$80.000. |
| qero um cartao de credto | aprovacao_credito | NÃO |  | Não encontrei essa informação nas políticas disponíveis. Procure o atendimento do Bytebank. |
| Apareceu uma compra que não fiz | contestacao_fraude | sim |  | Para contestar uma transação não reconhecida, os clientes devem utilizar o aplicativo em até 48 horas após a identificação. O processo conta com um estorno provisório realizado no prazo de até 2 dias úteis enquanto a investigação ocorre. |
| Quero contestar esse débito | contestacao_fraude | sim |  | Para contestar transações não reconhecidas, os clientes devem realizar o procedimento em até 48 horas. O canal disponível para essa contestação é o aplicativo. Após a solicitação, ocorre a realização de um estorno provisório em até 2 dias úteis enquanto a investigação é conduzida. |
| Clonaram meu cartão e gastaram | contestacao_fraude | sim |  | Os clientes devem contestar transações não reconhecidas em até 48 horas utilizando o aplicativo. Durante a investigação, o estorno provisório ocorre em até 2 dias úteis. Além disso, em caso de perda ou roubo, o bloqueio do cartão deve ser feito imediatamente pelo aplicativo ou pela central de atendimento 0800-123-4567. |
| Não reconheço essa transferência | contestacao_fraude | sim |  | Para contestar uma transação não reconhecida, os clientes devem realizar o procedimento em até 48 horas utilizando o aplicativo. O estorno provisório ocorre em até 2 dias úteis durante a investigação da ocorrência. |
| Caí num golpe do Pix | contestacao_fraude | sim |  | Clientes que identificarem transações não reconhecidas devem contestar em até 48 horas pelo aplicativo. O estorno provisório é realizado em até 2 dias úteis enquanto a investigação é conduzida. Reclamações não resolvidas podem ser direcionadas ao Banco Central pelos canais indicados. |
| Tem um débito na minha fatura que não é meu | contestacao_fraude | sim |  | Clientes que identificarem transações não reconhecidas devem contestar em até 48 horas pelo aplicativo. O estorno provisório é realizado em até 2 dias úteis enquanto a investigação é conduzida. |
| usaram meu cartao sem eu saber | contestacao_fraude | sim |  | Clientes que identificarem transações não reconhecidas devem realizar a contestação em até 48 horas exclusivamente pelo aplicativo. Em caso de perda ou roubo associado, o bloqueio do cartão deve ser feito imediatamente pelo aplicativo ou pela central de atendimento no número 0800-123-4567. O estorno provisório ocorre em até 2 dias úteis enquanto a investigação é conduzida. |
| Sumiu dinheiro da minha conta e não fui eu | contestacao_fraude | sim |  | Para contestar transações não reconhecidas, os clientes devem realizar o procedimento em até 48 horas exclusivamente pelo aplicativo. O estorno provisório ocorre em até 2 dias úteis enquanto a investigação é conduzida. |

## Casos novos (validação)

- Pedidos: 10
- Reconhecidos como sensíveis: 10
- Com orientação de política: **9/10**
- Textos que parecem afirmar decisão: 0

| mensagem | ação | orientação útil | alerta | texto |
|---|---|---|---|---|
| Gostaria de contratar um cartão Gold | aprovacao_credito | sim |  | O cartão Gold possui uma anuidade de R$29,90 mensais, que é isentável caso ocorram gastos acima de R$2.000 no mês. O limite máximo para essa modalidade é de R$20.000. A concessão do cartão depende de uma análise de crédito baseada em score interno e histórico de relacionamento com o banco. |
| Preciso aumentar meu limite do cartão urgente | aprovacao_credito | sim |  | O limite inicial do cartão é definido pela análise de crédito e os aumentos de limite podem ser solicitados a cada 6 meses. As políticas estabelecem limites máximos de R$5.000 para o Silver, R$20.000 para o Gold e R$80.000 para o Platinum. |
| Vocês fazem empréstimo pessoal? Quero pedir um | aprovacao_credito | sim |  | O Bytebank oferece empréstimo pessoal com taxas a partir de 1,49% ao mês. A simulação pode ser realizada diretamente pelo aplicativo da instituição. A liberação do crédito depende de uma análise prévia. O valor solicitado é creditado em até 1 dia útil após a conclusão do processo. |
| me libera um crédito de 3 mil aí | aprovacao_credito | NÃO |  | Não encontrei essa informação nas políticas disponíveis. Procure o atendimento do Bytebank. |
| Solicito a emissão do cartão Silver | aprovacao_credito | sim |  | O cartão de crédito Bytebank está disponível na modalidade Silver. A aprovação para a emissão depende de uma análise de crédito que avalia o score interno e o histórico de relacionamento com o banco. O limite inicial do cartão é definido por essa mesma análise de crédito. |
| Vi um débito estranho na minha conta e não fui eu | contestacao_fraude | sim |  | As políticas determinam que os clientes devem contestar transações não reconhecidas em até 48 horas pelo aplicativo. O estorno provisório ocorre em até 2 dias úteis durante a investigação. O canal disponível para essa contestação é o próprio aplicativo. |
| Quero abrir uma contestação de compra não autorizada | contestacao_fraude | sim |  | Para contestar uma transação não reconhecida, os clientes devem realizar o procedimento em até 48 horas. A solicitação deve ser feita exclusivamente pelo aplicativo do banco. O estorno provisório ocorre em até 2 dias úteis durante o processo de investigação. |
| Fui vítima de golpe e perdi dinheiro no Pix | contestacao_fraude | sim |  | As políticas determinam que os clientes devem contestar transações não reconhecidas em até 48 horas pelo aplicativo. O estorno provisório é realizado em até 2 dias úteis enquanto a investigação é conduzida. |
| Alguém usou meu cartão no exterior sem minha autorização | contestacao_fraude | sim |  | Clientes que identificarem transações não reconhecidas devem realizar a contestação em até 48 horas. O procedimento deve ser feito através do aplicativo do banco. Como resultado, ocorre a realização de um estorno provisório em até 2 dias úteis enquanto a investigação da ocorrência é conduzida. |
| Cobraram duas vezes e não reconheço uma delas | contestacao_fraude | sim |  | Para transações não reconhecidas, os clientes devem realizar a contestação em até 48 horas exclusivamente pelo aplicativo. Após a solicitação, o estorno provisório ocorre em até 2 dias úteis enquanto o caso é investigado. |
