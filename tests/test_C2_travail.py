"""Chantier C2 — mécanisme travail_v1 (src/m41_travail.py) : unitaires (équations), identité (mécanisme neutre = cœur),
intégration (signes, u* symétrique). Les tests d'intégration simulent pC1 (référence en cache) : environ 1 minute."""
import pathlib
import sys
import types

import numpy as np
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "labo/fiches/C2")]
import m7_equations as E  # noqa: E402
import m8_modele as M8  # noqa: E402
import m41_travail as T  # noqa: E402

BETA, LAM, SIG, UB = 0.018, -0.137, 0.01, 7.0


def _ctx(u_prev, sig=SIG, asym_core=True, ustar_sym=True):
    gam = BETA * LAM
    mod = types.SimpleNamespace(_deplacement_ws=lambda ex, t: sig, beta_ws=lambda: BETA)
    mod.u_star_courant = lambda t: UB + sig / (BETA if ustar_sym else BETA * 0.5)
    ex = types.SimpleNamespace(comportements=None)
    ugap = u_prev - UB
    return {"self": mod, "ex": ex, "t": 2030, "ugap": ugap, "u_prev": u_prev, "lam_w": LAM}, gam


@pytest.fixture
def params():
    sauv = dict(T.PARAMS), E.PHILLIPS
    E.PHILLIPS = BETA * LAM
    yield T.PARAMS
    T.PARAMS.update(sauv[0]); E.PHILLIPS = sauv[1]


def test_enregistrement():
    assert M8.MECANISMES["travail_v1"] is T.CROCHETS
    assert set(T.CROCHETS) == {"decalage_ustar", "dlw"}


def test_ustar_symetrique(params):
    ctx, _ = _ctx(8.0)
    d_coeur = SIG / (BETA * 0.5)
    assert T.decalage_ustar(d_coeur, ctx) == pytest.approx(SIG / BETA)
    assert T.decalage_ustar(-d_coeur, {**ctx, "self": types.SimpleNamespace(_deplacement_ws=lambda e, t: -SIG, beta_ws=lambda: BETA)}) \
        == pytest.approx(-SIG / BETA)      # Z2-09 : même ampleur pour une baisse et une hausse du coin
    params.update(ustar_symetrique=False)
    assert T.decalage_ustar(d_coeur, ctx) == d_coeur


@pytest.mark.parametrize("u_prev", [6.0, 7.2, 8.0, 10.0])
def test_identite_sans_asymetrie(params, u_prev, monkeypatch):
    """Sans asymétrie, γ(u − u*) + λ x ≡ γ(u − u_b) + λ(x − Σ) : le crochet rend la valeur du cœur."""
    monkeypatch.setattr(M8, "ASYM_SALAIRES", 1.0)
    params.update(asymetrie="ecart")
    ctx, gam = _ctx(u_prev)
    v = 0.02
    assert T.dlw(v, ctx) == pytest.approx(v, abs=1e-15)


def test_rigidite_nominale(params):
    ctx, gam = _ctx(10.0)                     # u > u* : pente pleine (pas de demi-pente tant que le salaire nominal croît)
    v_coeur = 0.02                             # contient γ·0,5·(u − u_b) et −λΣ
    attendu = v_coeur - gam * 3.0 * 0.5 + gam * (10.0 - (UB + SIG / BETA)) + LAM * SIG
    assert T.dlw(v_coeur, ctx) == pytest.approx(attendu)
    assert attendu > 0
    v_neg = -0.05                              # baisse nominale notionnelle : amortie × ASYM
    x = v_neg - gam * 3.0 * 0.5 + gam * (10.0 - (UB + SIG / BETA)) + LAM * SIG
    assert x < 0 and T.dlw(v_neg, ctx) == pytest.approx(0.5 * x)


def test_neutre(params):
    params.update(T.PARAMS_NEUTRES)
    ctx, _ = _ctx(9.0)
    assert T.dlw(0.013, ctx) == 0.013 and T.decalage_ustar(1.1, ctx) == 1.1


# ---------------------------------------------------------------------------------------------- intégration (pC1)
@pytest.fixture(scope="module")
def env():
    import c2_commun as C
    return C, C.environnement("pC1")


def _run(C, env, mec, z, choc=None):
    C.configurer(env, mec, z)
    chocs = {choc: C.CHOCS[choc]} if choc else {}
    b, out = C.evaluer_chocs(env, chocs)
    return b, out.get(choc)


def test_identite_mecanisme_neutre(env, params):
    """travail_v1 avec PARAMS_NEUTRES reproduit pC1 au bit près (référence R2 et choc de population active)."""
    C, e = env
    b0, a0 = _run(C, e, (), "aucune", "population_active_-1%")
    params.update(T.PARAMS_NEUTRES)
    E.PHILLIPS = e.phillips
    b1, a1 = _run(C, e, ("travail_v1",), "aucune", "population_active_-1%")
    for c in ("pib", "emploi", "chomage", "salaire", "pc"):
        assert np.allclose(b0[c].values, b1[c].values, rtol=0, atol=0)
        assert np.allclose(a0[c].values, a1[c].values, rtol=0, atol=0)


def test_offre_de_travail_signes(env, params):
    """Z neutralisé : −1 % d'actifs → chômage en baisse, salaire réel et prix en hausse, emploi en baisse, davantage
    qu'avec le cœur (transmission par les salaires)."""
    C, e = env
    E.PHILLIPS = e.phillips
    b0, a0 = _run(C, e, (), "aucune", "population_active_-1%")
    b1, a1 = _run(C, e, ("travail_v1",), "aucune", "population_active_-1%")
    t = 2046
    d0, d1 = C.profil(e, a0, b0, t), C.profil(e, a1, b1, t)
    assert d1["chomage_pt"] < 0 and d1["salaire_reel_%"] > 0 and d1["prix_%"] > 0 and d1["emploi_k"] < 0
    assert d1["emploi_k"] < d0["emploi_k"] and d1["salaire_reel_%"] > d0["salaire_reel_%"]
    assert abs(d1["g_pt"]) < abs(d0["g_pt"])
    # ordre de grandeur : salaire réel / productivité ≈ β |g| à long terme (pente de Mésange), ±50 %
    assert 0.5 * BETA * 100 * abs(d1["g_pt"]) < d1["salaire_reel_%"] < 1.5 * BETA * 100 * abs(d1["g_pt"]) + 0.3
