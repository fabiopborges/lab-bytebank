# Princípios éticos e conformidade

## Princípios
| Princípio | Como o projeto aplica |
|---|---|
| Privacidade (LGPD) | Só dado fictício; log sem texto de pergunta ou resposta; filtro de acesso antes do LLM |
| Imparcialidade | Testar escrita informal e com erros; nenhum modelo decide crédito |
| Transparência | A tela avisa que é simulação e mostra as fontes e a intenção detectada |
| Explicabilidade | Cada resposta cita id, domínio e seção da política |
| Reprodutibilidade | Versões fixadas, revisão do modelo de embeddings fixada, avaliação por script |
| Responsabilidade | Crédito e fraude são decididos por pessoa; decisões de arquitetura em ADR |

Crédito: a LGPD (art. 20) trata da revisão de decisões automatizadas. Base legal, retenção e prazos exigem parecer do DPO e do Jurídico. As afirmações legais do CSV são fictícias e não servem de fonte.

## Alucinação
Alucinação é conteúdo plausível, porém incorreto. Não é o mesmo que erro de processamento.

**Três fatores:** (1) dados de treino incompletos ou desatualizados, sem as políticas do banco; (2) falta de contexto na pergunta ou na recuperação; (3) o modelo é otimizado para gerar texto provável, não para verificar fatos.

**Mitigações:** RAG com geração restrita aos trechos e fontes citadas; abstenção por corte de relevância e por `encontrado=false`; saída estruturada e validada; avaliação com gabarito e revisão humana. Elas reduzem o risco, não eliminam.

## Quatro pilares de LLMOps no banco
| Pilar | Prática |
|---|---|
| Gerenciamento | Modelo, prompts e embeddings versionados; id do modelo em um único ponto |
| Otimização | Modelo leve, re-ranking em uma chamada, calibração do corte |
| Automação | Testes automatizados, ingestão e avaliação por script |
| Qualidade | [Metas O1 a O5](../avaliacao/resultados.md), juiz LLM com revisão humana, reavaliação a cada troca |
