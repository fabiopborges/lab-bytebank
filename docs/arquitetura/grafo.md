# Grafo LangGraph (gerado por `draw_mermaid()`)

A execução pausa antes de `decisao_humana`.

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	classificar(classificar)
	conta_corrente(conta_corrente)
	cartao_credito(cartao_credito)
	suporte(suporte)
	decisao_humana(decisao_humana<hr/><small><em>__interrupt = before</em></small>)
	sintese(sintese)
	__end__([<p>__end__</p>]):::last
	__start__ --> classificar;
	cartao_credito -.-> decisao_humana;
	cartao_credito -.-> sintese;
	classificar -.-> cartao_credito;
	classificar -.-> conta_corrente;
	classificar -.-> sintese;
	classificar -.-> suporte;
	conta_corrente -.-> decisao_humana;
	conta_corrente -.-> sintese;
	decisao_humana --> sintese;
	suporte -.-> decisao_humana;
	suporte -.-> sintese;
	sintese --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```
