"""Phase G : non-régression de la configuration analytique A1 (empreinte gelée le 14 déc. 2026) et des traductions Z6."""
import pathlib, subprocess, sys
import pytest
R = pathlib.Path(__file__).resolve().parents[1]


@pytest.mark.lent
def test_empreinte_A1():
    r = subprocess.run([sys.executable, str(R / "labo/fiches/G/g05_empreinte_A1.py"), "comparer"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_traductions_z6():
    r = subprocess.run([sys.executable, str(R / "labo/fiches/Z6/test_z6.py")], capture_output=True, text=True)
    assert r.returncode == 0 and "OK" in r.stdout, r.stdout + r.stderr
