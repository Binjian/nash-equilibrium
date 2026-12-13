"""Rebuild notebook outputs using a fresh in-process Jupyter kernel per file."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def execute(path: Path) -> None:
    import nbformat
    from ipykernel.inprocess.manager import InProcessKernelManager

    nb = nbformat.read(path, as_version=4)
    manager = InProcessKernelManager()
    manager.start_kernel()
    client = manager.client()
    client.start_channels()
    count = 0
    try:
        for cell in nb.cells:
            if cell.cell_type != "code":
                continue
            cell.outputs = []
            count += 1
            cell.execution_count = count
            client.execute(cell.source, allow_stdin=False)
            while True:
                msg = client.get_iopub_msg(timeout=30)
                kind, content = msg["msg_type"], msg["content"]
                if kind == "status" and content["execution_state"] == "idle":
                    break
                if kind == "error":
                    trace = "\n".join(content["traceback"])
                    raise RuntimeError(f"{path.name}, cell In[{count}]\n{trace}")
                if kind in ("stream", "display_data", "execute_result"):
                    cell.outputs.append(nbformat.v4.output_from_msg(msg))
    finally:
        client.stop_channels()
        manager.shutdown_kernel()
    nbformat.validate(nb)
    nbformat.write(nb, path)
    print(f"{path.name} — {count} code cells passed", flush=True)


if __name__ == "__main__":
    os.environ["MPLBACKEND"] = "module://matplotlib_inline.backend_inline"
    if len(sys.argv) == 2:
        execute(Path(sys.argv[1]))
    else:
        for notebook in sorted((ROOT / "notebooks").glob("*.ipynb")):
            subprocess.run(
                [sys.executable, "-Xfrozen_modules=off", __file__, str(notebook)],
                cwd=ROOT,
                check=True,
            )
