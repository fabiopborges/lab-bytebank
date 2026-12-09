# Relatório de geração de diagramas — Políticas Bytebank - alvo

## Derivação (catálogo + sequências)

```
[ok] /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-base-avaliacao.json (5 componentes, 7 conexões)
[ok] /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-cartao-platinum.json (10 componentes, 23 conexões)
[ok] /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-consulta.json (8 componentes, 12 conexões)
[ok] /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-contestacao-fraude.json (10 componentes, 23 conexões)
[ok] /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container.json (15 componentes, 46 conexões)
[info] Contexto: não derivado aqui; gere com `gerar_pagina_c4.py c4-container.json --nivel contexto`.

=== Relatório de derivação ===
[ORFAO] nenhum.
[FALTA-CATALOGO] nenhum.
```

## Diagramas

### c4-container.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
aviso: [LAYOUT-AUTO] escolhido denso: hierárquico: 21 elementos e 46 conexões (limite 14 e 24); denso: 1 aviso(s) de layout
aviso: [LAYOUT] título do domínio 'bc4' cruzado por setas
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container.html (418 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
[WARN] spec: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
Resumo: 28 PASS, 2 WARN, 0 FAIL
```

### c4-container-jornada-alvo-base-avaliacao.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [LAYOUT-AUTO] escolhido denso: hierárquico: 2 aviso(s) de layout; denso: 0 aviso(s) de layout
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-base-avaliacao.html (181 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
Resumo: 38 PASS, 1 WARN, 0 FAIL
```

### c4-container-jornada-alvo-cartao-platinum.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
aviso: [LAYOUT-AUTO] escolhido denso: hierárquico: 15 elementos e 23 conexões (limite 14 e 24); denso: 0 aviso(s) de layout
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-cartao-platinum.html (452 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
[WARN] spec: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
Resumo: 38 PASS, 2 WARN, 0 FAIL
```

### c4-container-jornada-alvo-consulta.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [LAYOUT-AUTO] escolhido hierarquico: hierárquico sem avisos de layout
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-consulta.html (171 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
Resumo: 38 PASS, 1 WARN, 0 FAIL
```

### c4-container-jornada-alvo-contestacao-fraude.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
aviso: [LAYOUT-AUTO] escolhido denso: hierárquico: 15 elementos e 23 conexões (limite 14 e 24); denso: 0 aviso(s) de layout
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-container-jornada-alvo-contestacao-fraude.html (452 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
[WARN] spec: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
Resumo: 38 PASS, 2 WARN, 0 FAIL
```

### c4-contexto.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [LAYOUT-AUTO] escolhido dagre: nível contexto usa o layout padrão
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-contexto.html (154 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
Resumo: 28 PASS, 1 WARN, 0 FAIL
```

### c4-fluxo-dados.html — OK

```
aviso: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
aviso: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
aviso: [LAYOUT-AUTO] escolhido dagre: nível fluxo-dados usa o layout padrão
ok: /home/fabioborges/projetos/agentes-arquiteto-de-solucoes/demandas/PRJ-N2-ALURA - Políticas Bytebank/visao-alvo/diagramas/c4-fluxo-dados.html (266 KB)
[WARN] spec: [SCHEMA-NAO-VALIDADO] biblioteca jsonschema ausente: só as checagens internas rodaram
[WARN] spec: [BANCO-COMPARTILHADO] 'alvo_snapshot_db' é acessado por componentes de 2 fronteiras diferentes
Resumo: 28 PASS, 2 WARN, 0 FAIL
```

## Resumo

7 de 7 diagramas gerados.
