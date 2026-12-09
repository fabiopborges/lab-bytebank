# Glossário

Planilha: [Google Sheets](https://docs.google.com/spreadsheets/d/e/2PACX-1vSN80cI-hCk50V8OdEjfZncJv7zfrvdLRGKUHtCHhYhDp8a3PlgN-xWblE-RD0SrFisOayVWES6IjRG/pubhtml).

| Termo | Definição | Exemplo no Bytebank |
|---|---|---|
| Embedding | Vetor que representa o significado de um texto | Vetor de "anuidade do cartão Gold" |
| Chunk | Trecho indexado de um documento | Uma linha do CSV de políticas |
| Overlap | Texto repetido entre trechos vizinhos | Os 100 caracteres comuns em uma política longa |
| Vector store | Banco que guarda e busca vetores | ChromaDB com as 53 políticas |
| Retriever | Componente que busca os trechos | Traz 8 políticas para "limite do Pix" |
| Similaridade de cosseno | Compara a direção de dois vetores | "tarifa de TED" fica perto da política de tarifas |
| Distância euclidiana | Distância em linha reta entre vetores | Métrica alternativa, não usada aqui |
| Re-ranking | Reordenar os candidatos com um critério melhor | O LLM dá nota de 0 a 10 e ficam até 4 |
| Metadados | Dados sobre o trecho | `nivel_acesso=interno` |
| Token | Unidade de texto processada pelo modelo | "anuidade" pode virar mais de um token |
| Softmax | Converte pontuações em probabilidades | Escolha do próximo token na resposta |
| ANN | Busca aproximada dos vizinhos mais próximos | Útil com milhões de políticas, sem ganho com 53 |
| Busca semântica | Busca por significado, não por palavra exata | "perdi o cartão" encontra a política de bloqueio |
| Fine-tuning | Ajustar o modelo com novos exemplos | Treinar um classificador de intenções do banco |
| RAG | Recuperar trechos e gerar a resposta com base neles | Responder a anuidade citando a política 9 |
