# Políticas Bytebank: resumo para decisão

Versão v2 (2026-12-08), sobre o desenho versão 3. Para a autora do projeto e para quem avalia. Traduz `documentacao-final.md` (v2), `riscos.md` (v2) e `custo.md`; não traz decisão nova.

## Em poucas linhas

É o projeto de um atendimento digital para o Bytebank (banco fictício) que:

- responde dúvidas sobre as políticas internas e mostra de onde tirou a resposta;
- só mostra a cada pessoa o que o perfil dela permite ver;
- não aprova nada de crédito ou fraude sem uma pessoa decidir.

**O que existe hoje é o projeto no papel. Nenhum código foi escrito nem testado.** Há duas partes:

| Parte | O que é |
|---|---|
| **Protótipo** | Roda no computador da autora, com dados inventados. É o que será construído |
| **Visão futura** | Como seria em um banco. É só proposta: não está pronta nem validada |

Cinco das seis decisões técnicas registradas (238, 239, 241, 242 e 243) foram **aprovadas por Fabio Borges em 2026-12-08**. A 240, sobre a aprovação humana, foi reescrita e segue **proposta**.

## Como funciona o protótipo

```mermaid
sequenceDiagram
  actor P as Pessoa que pergunta
  participant S as Atendimento
  actor A as Aprovador
  P->>S: Escreve a mensagem e escolhe o perfil
  alt Parece pedido de crédito ou de fraude
    S-->>P: "Em análise, nada foi aprovado" e um protocolo
    S-->>P: Orientação da política (não é uma decisão)
    A->>S: Aprova ou recusa
    P->>S: Consulta a situação pelo protocolo
  else Dúvida comum
    S->>S: Procura só nas políticas que o perfil pode ver
    S-->>P: Resposta com a fonte, ou "não encontrei"
  end
```

O atendimento usa um serviço de inteligência artificial externo (Gemini, do Google). A mensagem e os trechos permitidos saem do computador para esse serviço.

## Custo e prazo

| Item | Valor |
|---|---|
| **Custo do protótipo** | **US$ 0** na versão gratuita do Gemini, que foi a escolhida |
| Se precisar da versão paga | Cerca de US$ 0,80 no projeto inteiro (volume estimado, sem impostos e câmbio) |
| Computadores e programas | US$ 0 |
| **Prazo** | **Cerca de 12 a 15 dias**, em 4 entregas (a soma das entregas no documento de requisitos dá 11 a 15) |
| Custo e prazo da visão futura | Não estimados |

Ressalvas:

- A versão gratuita tem limite de uso: cerca de 500 chamadas por dia, número não oficial. Cada pergunta gasta 3, agora também nos casos de crédito e fraude (antes 1).
- A estimativa não inclui essa mudança nem parte dos testes acrescentados depois, e não foi recalculada.
- É uma pessoa só para fazer tudo. Se apertar, preservar a terceira entrega (a busca com fontes) e os testes de acesso e de aprovação humana. Cortar primeiro os itens extras, depois o acabamento da primeira entrega.

## Principal risco: a orientação soar como decisão

Mensagens como **"Perdi o cartão, preciso bloquear"** agora **recebem a orientação da política**. Como certas palavras bastam para o sistema tratar a mensagem como crédito ou fraude, elas **também abrem um caso para o aprovador**.

O risco novo: ao ver a orientação junto do protocolo, a pessoa pode entender que o pedido foi aprovado ou que a contestação foi registrada.

- **Proteção:** o aviso "nada foi aprovado" vem primeiro, e a orientação leva o rótulo "não é uma decisão". Isso reduz o risco, não elimina.
- **A fazer:** revisar à mão as orientações dos casos delicados e reprovar as que afirmem aprovação, execução ou registro.

O que sobra do problema anterior:

- uma simples dúvida ainda ocupa o aprovador, e quem consultar o protocolo pode ver "recusada" (o texto na tela manda desconsiderar o protocolo nesse caso);
- a orientação pode vir como "não encontrei" ou "indisponível";
- a proporção de dúvidas marcadas sem necessidade deve ser medida e publicada.

Tudo isso vem da leitura do desenho, não de um teste.

## Outros riscos importantes

| Risco | O que fazer |
|---|---|
| Alguém digitar dado real. A versão gratuita usa o conteúdo para melhorar os produtos do Google, com possível revisão humana. Só há aviso, **nada bloqueia** | Risco já aceito, só com dados inventados |
| O protótipo não tem login: a pessoa escolhe o próprio perfil, e o código de aprovador é compartilhado | Risco já aceito: rodar só no computador da autora, sem demonstração remota |
| Um pedido delicado passar sem ser reconhecido. Nada seria aprovado, mas a meta de 100% com decisão humana falharia | Testar muitas formas de escrever; os testes não provam 100% |
| Anunciar metas como cumpridas sem prova | O que não for medido sai como "documentado, não medido" |
| Na visão futura, uma contestação de fraude só ser registrada depois de aprovação humana. Pode não ser permitido | Pedir parecer jurídico antes de construir |
| Quem avalia seguir outro documento ou discordar das escolhas | Confirmar no início e declarar cada diferença no README (a página de apresentação do projeto) |

## O que este pacote não entrega

**Fica com a autora:** o código, as planilhas, o repositório, o README, o portfólio e os desenhos nos formatos `.drawio`/`.png`.

**Não foi escrito:**

- governança, papéis e carreira;
- glossário com 15 termos ou mais;
- quadro de responsabilidades e plano de incidente (extras);
- exemplos de mensagem entre agentes e de formato das ferramentas (extra).

**Está incompleto:** as fichas de apresentação de cada agente e a comparação didática entre as formas de comunicação entre eles.

**Também falta:**

- alinhar os documentos: parte deles foi feita sobre versões anteriores do desenho. **Onde houver diferença, vale o desenho versão 3** (`desenho.md`);
- reavaliar a versão 3 em testes e segurança;
- conferir os diagramas de passo a passo refeitos para a versão 3;
- validar com jurídico e proteção de dados qualquer uso com dado real.

## O que precisa da sua decisão

**1. Você confirma a decisão 240 revisada?** A pessoa recebe a orientação da política junto do protocolo, e uma simples dúvida ainda pode abrir um caso para o aprovador. A análise de riscos recomenda aprovar, com a revisão manual das orientações e a publicação da proporção de marcações indevidas. (sim / não / com ajustes)

**2. Você libera o pacote** para a construção do protótipo (custo de US$ 0, cerca de 12 a 15 dias), com a visão futura apresentada apenas como proposta e as pendências acima conhecidas? (sim / não / com ajustes)

**Em paralelo:** perguntar a quem avalia qual documento do curso ele segue.
