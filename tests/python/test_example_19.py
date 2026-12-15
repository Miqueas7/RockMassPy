"""El ejemplo 19 corre y termina en 0 (necesita apsg y matplotlib)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[2] / "examples" / "19-estereograma-apsg"


def test_ejemplo_19(tmp_path):
    pytest.importorskip("apsg")
    pytest.importorskip("matplotlib")
    p = subprocess.run([sys.executable, str(DIR / "main.py"), str(tmp_path)], capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=300)
    assert p.returncode == 0, p.stderr
    for t in ("Familias: F1 (25), F2 (25), F3 (25)", "F1 x F2: intersección", "cuña sí", "Cuña F1 x F2"):
        assert t in p.stdout
    assert (tmp_path / "estereograma.png").stat().st_size > 10_000
