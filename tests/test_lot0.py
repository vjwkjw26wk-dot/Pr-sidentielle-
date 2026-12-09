"""Lot 0 (déc. 2026) — isolation des configurations, déterminisme et non-régression numérique.

Prérequis : environnements p5 et p4 calibrés (cache `outputs/`, sinon calibrage de 20 à 40 min par configuration).
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo" / "reference")]
import numpy as np, pandas as pd, pytest
import m23_regimes as G, m8_modele as M8, m7_equations as E


@pytest.fixture(scope="module")
def envs():
    return {"p5": G.Environnement.charger("p5", "part_constante"), "p4": G.Environnement.charger("p4", "part_constante")}


def _num(df):
    return df.select_dtypes("number")


def test_simulation_ne_modifie_pas_l_etat_global(envs):
    avant = (dict(M8.SPEC), E.SIGMA_TRAVAIL, E.PHILLIPS)
    G.simuler(envs["p5"], G.regime("R2"))
    assert (dict(M8.SPEC), E.SIGMA_TRAVAIL, E.PHILLIPS) == avant


def test_configurations_isolees(envs):
    """Simuler p4 (y compris avec une configuration modifiée localement) entre deux simulations de p5 ne change pas p5."""
    a1 = G.simuler(envs["p5"], G.regime("R2"))["trajectoire"]
    G.simuler(envs["p4"], G.regime("R2"))
    sauv = envs["p4"].spec.get("tension_prix")
    envs["p4"].spec["tension_prix"] = "aucune"
    try:
        G.simuler(envs["p4"], G.regime("R2"))
    finally:
        envs["p4"].spec["tension_prix"] = sauv
    a2 = G.simuler(envs["p5"], G.regime("R2"))["trajectoire"]
    assert float((_num(a1) - _num(a2)).abs().max().max()) == 0.0


def test_isolation_en_cas_d_exception(envs):
    avant = (dict(M8.SPEC), E.SIGMA_TRAVAIL, E.PHILLIPS)
    def boom(mod, ex):
        raise RuntimeError("test")
    with pytest.raises(RuntimeError):
        G.simuler(envs["p4"], G.regime("R2"), G.Programme("boom", boom))
    assert (dict(M8.SPEC), E.SIGMA_TRAVAIL, E.PHILLIPS) == avant


def test_determinisme(envs):
    a = G.simuler(envs["p5"], G.regime("R2"))["trajectoire"]
    b = G.simuler(envs["p5"], G.regime("R2"))["trajectoire"]
    assert float((_num(a) - _num(b)).abs().max().max()) == 0.0


def test_non_regression_numerique():
    import non_regression as NR
    f = NR.chemin("v40_lot0")
    if not f.exists():
        pytest.skip("empreinte non générée")
    r = NR.comparer(f)
    assert r["ecart_relatif_max"] < 1e-9, r["ou"]
