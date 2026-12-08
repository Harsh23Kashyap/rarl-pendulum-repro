"""Clean rerun: runs scripts/run_extension_a1.py unchanged into a new directory, with bytecode reads and writes
off in every child (empty PYTHONPYCACHEPREFIX plus PYTHONDONTWRITEBYTECODE) and no user site-packages.
Same locked environment/.venv; no new environment build."""
import os
import runpy
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
EMPTY_PREFIX = tempfile.mkdtemp(prefix="study-rerun-pyc-")
CLEAN = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": EMPTY_PREFIX, "PYTHONNOUSERSITE": "1"}

ns = runpy.run_path(os.path.join(PKG, "scripts", "run_extension_a1.py"), run_name="rerun_wrapped")
original = ns["run_with_receipt"]


def run_clean(cmd, receipt_path, cwd=None, timeout=600, env=None, inputs=()):
    merged = dict(env or {})
    merged.update(CLEAN)
    return original(cmd, receipt_path, cwd=cwd, timeout=timeout, env=merged, inputs=inputs)


ns["main"].__globals__["run_with_receipt"] = run_clean

if __name__ == "__main__":
    ns["main"](sys.argv[1] if len(sys.argv) > 1 else "extension-rerun")
