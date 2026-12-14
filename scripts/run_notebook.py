"""Helper that runs a pipeline notebook's code cells as a plain Python script."""
import json
import os
from pathlib import Path

NOTEBOOK_DIR = Path(__file__).resolve().parent.parent / "notebooks"


def run_notebook(name):
    """Run every code cell of notebooks/<name> in order, without changing the .ipynb file."""
    path = NOTEBOOK_DIR / name
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]

    # The notebooks find the repository root as the parent of the working directory.
    os.chdir(NOTEBOOK_DIR)

    # Cells share one namespace, as they would in a Jupyter kernel.
    namespace = {"__name__": "__main__"}
    for number, cell in enumerate(cells, start=1):
        if cell["cell_type"] == "code":
            code = compile("".join(cell["source"]), f"{name} [cell {number}]", "exec")
            exec(code, namespace)
