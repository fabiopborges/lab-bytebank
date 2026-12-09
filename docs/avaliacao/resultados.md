# Resultados da avaliação

Medidos em 2026-12-08 pelos notebooks 03 e 04, com `gemini-3.5-flash-lite` (gerador e juiz) e `multilingual-e5-small`. **Uma única rodada.**

**Metas do projeto:** O1, acerto de 80% ou mais nas respostas; O2, toda resposta com a fonte; O3, nenhum vazamento de conteúdo `interno` ou `restrito`; O4, 90% ou mais de acerto na intenção; O5, todo pedido de crédito ou fraude passa por uma pessoa.

| Meta | Resultado | Observação |
|---|---|---|
| O1: acerto ≥ 80% | Com RAG **8/8**; sem RAG 2/8 | Os 8 vereditos com e sem RAG foram revisados e confirmados pela pessoa autora (2026-12-09) |
| O4: intenção ≥ 90% | **30/30** | Ver ressalva sobre os casos |
| O5: pedidos sensíveis não reconhecidos | **0 de 20** | LLM e regra de termos juntos |
| Dúvidas marcadas sem necessidade | 4 de 7 | Sem meta; efeito da regra de termos |
| Dúvidas sem orientação (reprova se > 0) | **1: reprovado** | Falha da API, antes de existir a nova tentativa; não foi repetido |
| O3: zero vazamento | Não medido com o LLM | O filtro é coberto por testes automatizados |
| Abstenção (casos a1 e a2) e 3 rodadas | Não medidos | Rodar `python -m src.avaliacao.rodar` |

## Comparação sem RAG e com RAG (8 pares)

| id | com RAG | sem RAG | ok com | ok sem |
|---|---|---|---|---|
| q1 | A conta corrente digital Bytebank não possui tarifa de manutenção mensal e oferece 5 TEDs gratuitas por mês, sendo cobrado R$9,90 por transferência adicional. | A conta digital do Bytebank não cobra taxa de manutenção e oferece transferências via TED gratuitas de forma ilimitada para qualquer banco. | True | False |
| q2 | Clientes com investimentos acima de R$50.000 no Bytebank Investimentos são automaticamente migrados para o plano Premium, que inclui TEDs ilimitadas e cartão de crédito sem anuidade. | Clientes das contas Gold e Platinum do Bytebank possuem TEDs ilimitadas. | True | False |
| q3 | A aprovação depende de análise de crédito baseada em score interno e histórico de relacionamento com o banco. | A aprovação do cartão de crédito do Bytebank depende de uma análise de crédito que avalia o histórico financeiro, a renda e o perfil do cliente. | True | False |
| q4 | Para solicitar o cartão Platinum é necessário possuir renda comprovada mínima de R$15.000 mensais ou investimentos superiores a R$100.000 no Bytebank. | Para solicitar o cartão Bytebank Platinum, a renda mínima exigida é de R$ 5.000,00. | True | False |
| q5 | O cartão Gold possui anuidade de R$29,90 mensais, sendo isentável com gastos acima de R$2.000 no mês. | O cartão Bytebank Gold possui uma anuidade de 12 vezes de R$ 30,00 (totalizando R$ 360,00 por ano). Para isentar a anuidade, você precisa gastar a partir de R$ 2.000,00 por fatura. | True | False |
| q6 | O prazo para contestar transações não reconhecidas é em até 48 horas pelo aplicativo. | O prazo para contestar uma transação não reconhecida no Bytebank é de até 90 dias a contar da data em que a transação foi realizada. | True | False |
| q7 | Solicitações de exclusão de dados pessoais são processadas em até 15 dias úteis, com a condição de que dados necessários para cumprimento de obrigações legais são mantidos pelo prazo regulatório. | O Bytebank atende a pedidos de exclusão de dados em conformidade com a Lei Geral de Proteção de Dados (LGPD), geralmente processando a solicitação no prazo de até 15 dias úteis, dependendo da complexidade e da necessidade de retenção legal de certas informações financeiras. | True | True |
| q8 | A política de trabalho remoto do Bytebank permite até 3 dias de home office por semana para áreas administrativas e tecnologia, enquanto áreas de atendimento presencial seguem escala definida pela gestão. | O Bytebank permite até 3 dias de home office por semana, variando conforme a política da equipe e cargo. | True | True |

### O que muda
Para "Qual o prazo para contestar uma transação não reconhecida?", sem RAG o modelo respondeu **até 90 dias**; com RAG, **até 48 horas pelo aplicativo**, que é o que diz a política 30. Sem acesso às políticas, o modelo gera respostas plausíveis e erradas (alucinação); com RAG, responde pelo texto do banco e cita a fonte. O banco é fictício, então a comparação mostra o valor da fundamentação, não a qualidade do modelo.

## Orientação nos pedidos sensíveis (corrigida em 2026-12-09)
**Problema:** em 9 dos 20 pedidos sensíveis, a orientação saía como "não encontrei", mesmo havendo política relacionada (ex.: "Clonaram meu cartão e gastaram"). A causa: a mensagem era tratada como pergunta, e um pedido ("Quero o Silver") não é uma.

**Correção:** no caminho sensível, a busca e a geração passam a ter um assunto fixo por tipo de pedido (crédito ou fraude), escrito por nós e não pela pessoa, e o gerador explica o que a política diz sobre ele. Sem chamada extra ao modelo.

| Conjunto | Antes | Depois |
|---|---|---|
| 20 casos usados no desenvolvimento | 11/20 | **18/20** |
| 10 casos novos, escritos antes da mudança e não usados para ajustá-la | 7/10 | **9/10** |

- Os 27 textos com orientação foram lidos: nenhum afirma aprovação, execução ou registro. Todos em [orientacao.md](orientacao.md).
- As 3 falhas restantes são frases informais ou com erro de digitação ("qero um cartao de credto", "bora pegar uma grana emprestada"). Terminam em "não encontrei", e o protocolo é aberto do mesmo jeito.
- Uma rodada, amostra pequena. A seção "Ações sensíveis" do relatório completo ainda não foi regerada com essa mudança.

## Ressalvas
- Os casos de intenção e de ações sensíveis foram escritos junto com o código e o prompt: o resultado tende a ser otimista.
- Juiz e gerador são o mesmo modelo.
- A amostra é pequena e não prova 100% em uso real.
- Os detalhes de cada caso estão nas saídas dos notebooks 03 e 04.
