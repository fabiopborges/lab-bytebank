"""Executa os notebooks do início ao fim: `python notebooks/executar.py`.

As cópias com saídas ficam em notebooks/executados/ (fora do git).
"""

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

PASTA = Path(__file__).resolve().parent


def main() -> int:
    saida = PASTA / "executados"
    saida.mkdir(exist_ok=True)
    falhas = 0
    for caminho in sorted(PASTA.glob(sys.argv[1] if len(sys.argv) > 1 else "*.ipynb")):
        notebook = nbformat.read(caminho, as_version=4)
        try:
            NotebookClient(notebook, timeout=2400, resources={"metadata": {"path": str(PASTA)}}).execute()
            print(f"OK     {caminho.name}")
        except CellExecutionError as erro:
            falhas += 1
            print(f"FALHOU {caminho.name}\n{erro}")
        nbformat.write(notebook, saida / caminho.name)
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
