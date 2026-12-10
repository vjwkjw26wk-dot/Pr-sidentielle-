"""Chantier C3 (consolidation C) — mécanisme « commerce_v1 » (src/m40_commerce.py).

Niveaux : unitaires (équations isolées : élasticités de long terme, signes, cas limites, amortissement des tendances),
cohérence avec les estimations (labo/fiches/C3/resultats/c3_estimation.json), non-régression (mécanisme inactif hors
pC3), intégration (référence pC3 calibrée en cache : φ, saturation, M/PIB) si le cache existe.
"""
import json, pathlib, sys, types
import numpy as np
import pandas as pd
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src")]
import m8_modele as M8  # noqa: E402
import m40_commerce as C3  # noqa: E402

EST = R / "labo/fiches/C3/resultats/c3_estimation.json"


# ------------------------------------------------------------------------------------------------------ outils
def _ex(dm, pw, ancrage=None):
    ans = list(dm.keys())
    return types.SimpleNamespace(demande_mondiale=pd.Series(dm), prix_mondial=pd.Series(pw), ancrage=ancrage, calage=None)


def simuler_x(dm, pw, px, t0=2020, t1=2080, x0=100.0):
    """Équation d'exportations seule (crochet dX), ecm sans ancrage, à partir d'un équilibre stationnaire."""
    ex = _ex(dm, pw)
    A = {"X": {t0: x0}, "px": {t0: px[t0]}}
    for t in range(t0 + 1, t1 + 1):
        ctx = {"t": t, "ex": ex, "A": A, "px": px[t], "ecm": lambda cle, v: v}
        dX = C3.exportations(0.0, ctx)
        A["X"][t] = A["X"][t - 1] * np.exp(dX)
        A["px"][t] = px[t]
    return pd.Series(A["X"])


def simuler_m(D, lprel, t0=2020, t1=2080, m0=30.0):
    ex = types.SimpleNamespace(ancrage=None, calage=None)
    A = {"M": {t0: m0}, "D": {t0: D[t0]}}
    gh = {t: 0.0 for t in range(t0 - 2, t1 + 1)}
    for t in range(t0 + 1, t1 + 1):
        ctx = {"t": t, "ex": ex, "A": A, "D": D[t], "lprel": lprel[t], "lprel1": lprel[t - 1], "gap_hist": gh, "mu_imp": 0.0,
               "ecm": lambda cle, v: v}
        dM = C3.importations(0.0, ctx)
        A["M"][t] = A["M"][t - 1] * np.exp(dM)
        A["D"][t] = D[t]
    return pd.Series(A["M"])


@pytest.fixture
def sans_tendance(monkeypatch):
    """Tendances neutralisées (pour isoler les élasticités) : coefficient de tendance nul."""
    monkeypatch.setitem(C3.PARAMS, "x_coef_t", 0.0)
    monkeypatch.setitem(C3.PARAMS, "m_coef_t", 0.0)
    yield


def ans(t0=2020, t1=2080):
    return range(t0, t1 + 1)


# ------------------------------------------------------------------------------------------------------ unitaires
def test_enregistrement_et_inactif_par_defaut():
    assert "commerce_v1" in M8.MECANISMES and set(M8.MECANISMES["commerce_v1"]) == {"dX", "dM"}
    assert M8.SPEC_DEFAUTS_V2["mecanismes"] == ()
    # sans activation, _crochet rend la valeur par défaut à l'identique
    ancien = M8.SPEC.get("mecanismes", ())
    try:
        M8.SPEC["mecanismes"] = ()
        assert M8._crochet("dX", 0.0123, {}) == 0.0123 and M8._crochet("dM", -0.5, {}) == -0.5
    finally:
        M8.SPEC["mecanismes"] = ancien


def test_temps_effectif_amorti():
    t0 = 2025
    for t in range(2000, t0 + 1):
        assert C3.temps_effectif(t, t0) == t - 2010                      # identité sur la période observée
    d = 0.5 ** (1 / C3.PARAMS["demi_vie_tendance"])
    h = [C3.temps_effectif(t, t0) for t in range(t0, 2200)]
    assert all(b > a for a, b in zip(h, h[1:]))                          # croissant
    assert h[-1] < (t0 - 2010) + d / (1 - d) + 1e-9                      # borné
    # demi-vie : l'accroissement annuel est divisé par 2 en `demi_vie` années
    dv = int(C3.PARAMS["demi_vie_tendance"])
    inc = lambda t: C3.temps_effectif(t, t0) - C3.temps_effectif(t - 1, t0)  # noqa: E731
    assert inc(t0 + 1 + dv) / inc(t0 + 1) == pytest.approx(0.5, rel=1e-9)


def test_temps_effectif_lineaire_si_pas_d_amortissement(monkeypatch):
    monkeypatch.setitem(C3.PARAMS, "demi_vie_tendance", None)
    assert C3.temps_effectif(2046, 2025) == 36


def test_exportations_elasticite_demande_unitaire(sans_tendance):
    """Demande mondiale +1 % permanente : +0,83 % la première année (β), +1 % à long terme (homogénéité)."""
    base = {t: 100.0 for t in ans()}
    choc = {t: (101.0 if t >= 2030 else 100.0) for t in ans()}
    pw = {t: 1.0 for t in ans()}
    px = {t: 1.0 for t in ans()}
    x0, x1 = simuler_x(base, pw, px), simuler_x(choc, pw, px)
    r = np.log(x1 / x0)
    assert r[2030] == pytest.approx(C3.PARAMS["x_beta"] * np.log(1.01), rel=1e-9)
    assert r[2080] == pytest.approx(np.log(1.01), rel=1e-3)
    assert (np.diff(r.loc[2030:].values) >= -1e-12).all()                 # convergence monotone (β < 1, λ < 0)


def test_exportations_elasticite_prix(sans_tendance):
    """Prix des concurrents +1 % (compétitivité-prix +1 %) : exportations +0,73 % à long terme, signe positif."""
    dm = {t: 100.0 for t in ans()}
    px = {t: 1.0 for t in ans()}
    pw0 = {t: 1.0 for t in ans()}
    pw1 = {t: (1.01 if t >= 2030 else 1.0) for t in ans()}
    r = np.log(simuler_x(dm, pw1, px) / simuler_x(dm, pw0, px))
    assert r[2030] > 0
    assert r[2080] == pytest.approx(-C3.PARAMS["x_eta"] * np.log(1.01), rel=1e-3)


def test_importations_elasticites_long_terme(sans_tendance):
    """Demande +1 % : importations +1 % à long terme (κ = 1), surréaction de court terme (β = 1,48) ;
    prix relatif des importations +1 % : −0,35 % à long terme."""
    D0 = {t: 100.0 for t in ans()}
    D1 = {t: (101.0 if t >= 2030 else 100.0) for t in ans()}
    lp0 = {t: 0.0 for t in ans()}
    lp1 = {t: (np.log(1.01) if t >= 2030 else 0.0) for t in ans()}
    m0 = simuler_m(D0, lp0)
    rD = np.log(simuler_m(D1, lp0) / m0)
    assert rD[2030] == pytest.approx(C3.PARAMS["m_beta"] * np.log(1.01), rel=1e-9) and rD[2030] > np.log(1.01)
    assert rD[2080] == pytest.approx(np.log(1.01), rel=1e-3)
    rP = np.log(simuler_m(D0, lp1) / m0)
    assert rP[2030] < 0 and rP[2080] == pytest.approx(C3.PARAMS["m_eta"] * np.log(1.01), rel=1e-3)


def test_penetration_bornee_par_l_amortissement(monkeypatch):
    """À demande et prix constants, la contribution de la tendance à ln M converge vers τ h(∞) (bornée, amortie au-delà
    de l'ancrage), au lieu de croître de τ par an (extrapolation linéaire)."""
    t0 = 2025

    def sim():
        ex_anc = types.SimpleNamespace(ancrage=t0, calage=None)
        A = {"M": {2020: 30.0}, "D": {2020: 100.0}}
        gh = {t: 0.0 for t in range(2018, 2201)}
        for t in range(2021, 2201):
            ctx = {"t": t, "ex": ex_anc, "A": A, "D": 100.0, "lprel": 0.0, "lprel1": 0.0, "gap_hist": gh, "mu_imp": 0.0,
                   "ecm": lambda c, v: v}
            A["M"][t] = A["M"][t - 1] * np.exp(C3.importations(0.0, ctx))
            A["D"][t] = 100.0
        return pd.Series(A["M"])
    avec = sim()
    monkeypatch.setitem(C3.PARAMS, "m_coef_t", 0.0)
    sans = sim()
    contrib = np.log(avec / sans)
    monkeypatch.undo()
    tau = -C3.PARAMS["m_coef_t"] / C3.PARAMS["m_lambda"]
    h_inf = C3.temps_effectif(2200, t0)
    assert contrib[2200] == pytest.approx(tau * h_inf, rel=1e-3)
    d = 0.5 ** (1 / C3.PARAMS["demi_vie_tendance"])
    assert h_inf < (t0 - 2010) + d / (1 - d) + 1e-9
    assert contrib[2200] - contrib[2100] < 0.15 * tau                     # < 0,15 an de tendance linéaire en un siècle
    monkeypatch.setitem(C3.PARAMS, "demi_vie_tendance", None)             # contrôle : sans amortissement, dérive linéaire
    lin = sim()
    assert np.log(lin[2200] / avec[2200]) > 1.0


def test_coefficients_conformes_aux_estimations():
    if not EST.exists():
        pytest.skip("estimations non calculées (labo/fiches/C3/c3_estimation.py)")
    e = json.loads(EST.read_text())
    x, m = e["XC_eta-0.73_lam-0.25"], e["MI_1983_2019_eta-0.35"]
    P = C3.PARAMS
    assert (P["x_const"], P["x_beta"], P["x_gamma"], P["x_coef_t"]) == pytest.approx((x["const"], x["beta_cd"], x["gamma_cd"], x["coef_t"]), abs=1e-6)
    assert (P["m_lambda"], P["m_const"], P["m_beta"], P["m_eps"], P["m_coef_t"]) == pytest.approx(
        (m["lambda"], m["const"], m["beta_cd"], m["eps_cd"], m["coef_t"]), abs=1e-6)
    assert P["x_eta"] == x["eta_lt"] and P["m_eta"] == m["eta_lt"]


def test_ordres_de_grandeur_litterature():
    """Élasticités de long terme dans les fourchettes Mésange 2017 / FR-BDF 2019 ; signes."""
    P = C3.PARAMS
    assert -1.3 <= P["x_eta"] <= -0.5 and -1.2 <= P["m_eta"] <= -0.1
    assert P["x_lambda"] < 0 and P["m_lambda"] < 0
    assert 0.6 <= P["x_beta"] <= 1.0 and 1.0 <= P["m_beta"] <= 1.6   # Mésange : X 0,73 (T) ; M 1,17-1,25 (1 an)


# ------------------------------------------------------------------------------------------------------ intégration
def _cache():
    f = R / "labo/fiches/C3/resultats/cache_pC3.txt"
    return (R / "outputs" / f.read_text().strip()) if f.exists() else None


@pytest.mark.skipif(_cache() is None or not _cache().exists(), reason="référence pC3 non calibrée (c3_reference.py)")
def test_integration_reference_pC3():
    sys.path.insert(0, str(R / "labo/fiches/C3"))
    import c3_reference  # noqa: F401  correctif local de la clé du cache (pC3 calibrée sur ses propres équations)
    import m23_regimes as G
    env = c3_reference.charger_pC3()
    # années observées reproduites (sinon la référence aurait été calibrée avec d'autres équations)
    m = env.mod.macro
    b0 = G.simuler(env, G.regime_central("R0", "centrale"))["trajectoire"]
    for t in (2023, 2024, 2025):
        assert b0.x[t] == pytest.approx(m.x[t], rel=2e-3) and b0.m[t] == pytest.approx(m.m[t], rel=2e-3)
    b = b0
    mpib = b.m / b.pib
    assert mpib[2046] < 0.50                                              # pénétration plausible (pC1 : 0,75)
    assert b.phi_imports.max() < 0.999 * env.spec["phi_borne_haute"]      # φ jamais en butée


@pytest.mark.xfail(strict=True, reason="C3 : parts importées par produit encore écrêtées à 100 % (φ linéaire du cœur) ; "
                                       "crochet proposé : labo/propositions/C3_crochets.md, P2")
@pytest.mark.skipif(_cache() is None or not _cache().exists(), reason="référence pC3 non calibrée (c3_reference.py)")
def test_integration_aucun_produit_sature_par_phi():
    sys.path.insert(0, str(R / "labo/fiches/C3"))
    import c3_reference
    import m23_regimes as G
    env = c3_reference.charger_pC3()
    b = G.simuler(env, G.regime_central("R0", "centrale"))["trajectoire"]
    mod = env.mod
    phi_p = 1.0 + (float(b.phi_imports[2046]) - 1.0) * mod.concurrent
    for k in ("C", "G", "I"):
        s0 = np.asarray(mod.part_imp[k])
        assert not ((s0 * phi_p >= 0.999) & (s0 < 0.999) & (np.asarray(mod.struct[k]) > 0)).any(), k
