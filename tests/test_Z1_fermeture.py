"""Chantier Z1 (L2-03) : options de fermeture des variantes (SPEC["fermeture_variantes"], ["fermeture_borne"]) et
configurations expérimentales pZ0, pZb05, pZb1, pZr05. Non-régression (défauts, référence), identités, signes, bornes."""
import copy
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo/fiches/Z1")]
import m8_modele as M8  # noqa: E402
import m23_regimes as G  # noqa: E402


def _prod(mod, ex):
    ex.productivite = pd.Series({t: (0.01 if t == 2027 else 0.0) for t in range(2023, 2048)})


PROD = G.Programme("prod", _prod, "prod")


@pytest.fixture(scope="module")
def envs():
    return {c: G.Environnement.charger(c, "part_constante") for c in ("p13", "pZ0", "pZb05", "pZr05")}


@pytest.fixture(scope="module")
def sims(envs):
    out = {}
    for c, env in envs.items():
        reg = G.regime_central("R2", "centrale")
        r = G.simuler(env, reg)
        a = G.simuler(env, reg, PROD, effort_impose=r["effort"], ref_traj=r["trajectoire"])["trajectoire"]
        out[c] = (r, a)
    return out


def test_defauts_hors_cle():
    assert M8.SPEC_DEFAUTS_V2["fermeture_variantes"] == "z" and M8.SPEC_DEFAUTS_V2["fermeture_borne"] is None
    G.Environnement.charger("p10", "part_constante")       # une configuration antérieure garde le défaut
    assert M8.SPEC["fermeture_variantes"] == "z" and M8.SPEC["fermeture_borne"] is None


def test_options_dans_env(envs):
    assert envs["p13"].spec["fermeture_variantes"] == "z"
    assert envs["pZ0"].spec["fermeture_variantes"] == "aucune"
    assert envs["pZb05"].spec["fermeture_variantes"] == "bornee" and envs["pZb05"].spec["fermeture_borne"] == 0.5
    assert envs["pZr05"].R["exogenes"].fermeture_ecart == pytest.approx(G.RHO_V2 / 2)
    assert envs["p13"].R["exogenes"].fermeture_ecart == G.RHO_V2


def test_reference_identique(sims):
    """Les configurations pZ* partagent la référence calibrée de p13 (Zdev nul dans la référence)."""
    b13 = sims["p13"][0]["trajectoire"]
    for c in ("pZ0", "pZb05", "pZr05"):
        b = sims[c][0]["trajectoire"]
        for col in ("pib", "emploi", "pc", "dette_pib", "supplement_demande_fermeture"):
            assert np.allclose(b[col].values, b13[col].values, rtol=1e-12, atol=0), (c, col)


def test_aucune_zdev_nul(sims):
    r, a = sims["pZ0"]
    b = r["trajectoire"]
    assert np.allclose(a.supplement_demande_fermeture.values, b.supplement_demande_fermeture.values, rtol=1e-12)


def test_signe_productivite(sims):
    r, a = sims["p13"]
    b = r["trajectoire"]
    zd = (a.supplement_demande_fermeture - b.supplement_demande_fermeture)[2046]
    assert zd > 0                                  # u > u* après un gain de productivité : Z ajoute de la demande
    # Z porte une part du gain de PIB : PIB(p13) > PIB(pZ0)
    a0, b0 = sims["pZ0"][1], sims["pZ0"][0]["trajectoire"]
    assert np.log(a.pib[2046] / b.pib[2046]) > np.log(a0.pib[2046] / b0.pib[2046])


def test_borne_respectee(sims):
    r, a = sims["pZb05"]
    b = r["trajectoire"]
    zd = (a.supplement_demande_fermeture - b.supplement_demande_fermeture)
    for t in range(2028, 2047):
        assert abs(zd[t]) <= 0.005 * a.pib[t - 1] * (1 + 1e-9), t
    assert abs(zd[2046]) == pytest.approx(0.005 * a.pib[2045], rel=1e-9)   # borne atteinte (Zdev p13 2046 ≈ 0,7 %)


def test_ordre_rho(sims):
    """ρ / 2 : Zdev plus petit que p13, plus grand que 0."""
    z = {c: float((sims[c][1].supplement_demande_fermeture - sims[c][0]["trajectoire"].supplement_demande_fermeture)[2046])
         for c in ("p13", "pZr05", "pZ0")}
    assert z["p13"] > z["pZr05"] > z["pZ0"] == 0.0


def test_borne_large_identique(envs, sims):
    """Identité : une borne non atteinte (100 % du PIB) reproduit p13 au bit près."""
    env = copy.copy(envs["p13"])
    env.spec = {**envs["p13"].spec, "fermeture_variantes": "bornee", "fermeture_borne": 100.0}
    reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg)
    a = G.simuler(env, reg, PROD, effort_impose=r["effort"], ref_traj=r["trajectoire"])["trajectoire"]
    a13 = sims["p13"][1]
    for col in ("pib", "emploi", "pc", "dette_pib", "supplement_demande_fermeture"):
        assert np.array_equal(a[col].values, a13[col].values), col


def test_ustar_reconstruit(envs):
    """Identité de la décomposition : u* reconstruit (u_base + coin/β + SMIC/β) = 1 − N*/PA de la trajectoire."""
    import z1_commun as Z
    env = envs["p13"]
    reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg)
    b = r["trajectoire"]
    ex = Z.exogenes_programme(env, None)
    for t in (2031, 2046):
        u = Z.ustar_composantes(env, ex, t)["ustar"]
        assert u == pytest.approx(100 * (1 - b.emploi_structurel[t] / ex.population_active[t]), abs=1e-9)
