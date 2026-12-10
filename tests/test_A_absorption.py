"""Chantier A (L2-02) : absorption des chocs d'offre — options de M8 (défaut = p8 à l'identique) et configuration p9.

Niveaux : unitaires (écart d'offre, potentiel CES en efficience), non-régression (options par défaut, référence p9 = p8),
réponse à des chocs simples (productivité de niveau, demande publique)."""
import pathlib
import sys
import types

import numpy as np
import pandas as pd
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src")]
import m8_modele as M8  # noqa: E402
import m23_regimes as G  # noqa: E402


# ------------------------------------------------------------------------------------------------ unitaires (sans calage)
def test_defauts_options_A():
    for k, v in {"choc_productivite": "brut", "investissement_cible": "effective", "conso_revenu": "courant"}.items():
        assert M8.SPEC_DEFAUTS_V2[k] == v
    sauv = dict(M8.SPEC)
    try:
        M8.SPEC.update(M8.OPTIONS_A)
        M8.configurer_v08()
        assert all(M8.SPEC[k] == M8.SPEC_DEFAUTS_V2[k] for k in M8.OPTIONS_A)
    finally:
        M8.SPEC.clear(); M8.SPEC.update(sauv)


class _Faux:
    """Objet minimal portant ce que lit Modele._ecart_offre / _offre_exogene."""
    B = 2022
    BR = ["a"]
    va_br0 = {"a": 70.0, "NM": 30.0}
    _offre_exogene = M8.Modele._offre_exogene
    _ecart_offre = M8.Modele._ecart_offre


def _ex(u_var, u_ref=8.0, pa=30000.0):
    return types.SimpleNamespace(population_active=pd.Series({2027: pa}), pa_base=None,
                                 u_reference={2027: u_ref}, ustar_reference={2027: 7.0})


def test_ecart_offre_signe_bornes():
    sauv = dict(M8.SPEC)
    try:
        M8.SPEC["choc_productivite"] = "efficience"
        f, us = _Faux(), (lambda a: 7.0)
        hv = {2027: {"u": 8.5, "n_nm": 8000.0}}
        # choc d'offre favorable (π = 1 %), chômage au-dessus de la référence : 0 < ĝ ≤ s = s_m π
        g, s = f._ecart_offre(_ex(8.5), 2028, 0.01, us, hv)
        assert s == pytest.approx(0.7 * 0.01)
        assert 0 < g <= s and g == pytest.approx(min(M8.OKUN / 100 * 0.5, s))
        # chômage plus haut : ĝ borné par s
        g2, _ = f._ecart_offre(_ex(10.0), 2028, 0.01, us, {2027: {"u": 10.0, "n_nm": 8000.0}})
        assert g2 == pytest.approx(s)
        # choc de demande pur (s = 0) : ĝ = 0 quel que soit le chômage
        assert f._ecart_offre(_ex(9.0), 2028, 0.0, us, {2027: {"u": 9.0, "n_nm": 8000.0}}) == (0.0, 0.0)
        # signe opposé (offre favorable mais chômage sous la référence) : ĝ = 0
        g3, _ = f._ecart_offre(_ex(7.5), 2028, 0.01, us, {2027: {"u": 7.5, "n_nm": 8000.0}})
        assert g3 == 0.0
        # pas de référence (trajectoire de référence elle-même) : nul
        ex = _ex(8.5); ex.u_reference = None
        assert f._ecart_offre(ex, 2028, 0.01, us, hv) == (0.0, 0.0)
    finally:
        M8.SPEC.clear(); M8.SPEC.update(sauv)


# ------------------------------------------------------------------------------------------------ intégration (p8 / p9)
@pytest.fixture(scope="module")
def envs():
    e8 = G.Environnement.charger("p8", "part_constante")
    e9 = G.Environnement.charger("p9", "part_constante")
    reg = G.regime_lot1("R2")
    return e8, e9, reg, G.simuler(e8, reg), G.simuler(e9, reg)


def _niveau(dx, an=2028):
    def f(mod, ex):
        b = ex.productivite if ex.productivite is not None else pd.Series(dtype=float)
        ex.productivite = pd.Series({t: float(b.get(t, 0.0)) + (dx if t == an else 0.0) for t in range(2023, 2048)})
    return f


def _demande(mod, ex):
    ex.conso_publique = ex.conso_publique * pd.Series({t: (1.02 if t >= 2028 else 1.0) for t in ex.conso_publique.index})


def _var(e, reg, ref, f):
    return G.simuler(e, reg, G.Programme("x", f), effort_impose=ref["effort"], ref_traj=ref["trajectoire"])["trajectoire"]


def test_p9_configuration_et_reference_identique(envs):
    e8, e9, reg, r8, r9 = envs
    assert all(e9.spec[k] == v for k, v in M8.OPTIONS_A.items())
    assert all(e8.spec[k] == M8.SPEC_DEFAUTS_V2[k] for k in M8.OPTIONS_A)
    a, b = r9["trajectoire"], r8["trajectoire"]
    for c in ("pib", "emploi", "pc", "dette_pib", "c", "fbcf"):
        assert float(((a[c] - b[c]).abs() / b[c].abs().max()).max()) < 1e-12, c


def test_choc_productivite_niveau_p9(envs):
    e8, e9, reg, r8, r9 = envs
    b9, b8 = r9["trajectoire"], r8["trajectoire"]
    a9, a8 = _var(e9, reg, r9, _niveau(0.01)), _var(e8, reg, r8, _niveau(0.01))
    L = lambda a, b, c, t: 100 * np.log(a[c][t] / b[c][t])  # noqa: E731
    s = float(a9.offre_exogene[2046])                         # potentiel de long terme exogène (s_m × 1 %)
    assert 0.55 < s < 0.8
    # PIB : rejoint le potentiel de long terme (≥ 80 % à 15 ans), et l'écart de production se referme
    assert L(a9, b9, "pib", 2043) / s >= 0.8
    assert abs(float(a9.ecart_production[2046] - b9.ecart_production[2046])) < 0.25 * L(a9, b9, "pib_potentiel", 2046)
    # salaire réel : suit la productivité marchande (π = 1 %), sans la dépasser ; p8 la dépassait (π/(1−σ) à terme)
    wr9 = L(a9, b9, "salaire", 2046) - L(a9, b9, "pc", 2046)
    assert 0.5 < wr9 < 1.05
    assert L(a9, b9, "pib", 2046) - L(a9, b9, "emploi", 2046) < 1.0
    assert L(a8, b8, "pib", 2046) - L(a8, b8, "emploi", 2046) > 1.3
    # emploi : revient vers la référence (moins de la moitié du creux en 2046, et moins que p8)
    n9 = [L(a9, b9, "emploi", t) for t in range(2028, 2047)]
    assert min(n9) < 0 and abs(n9[-1]) < 0.5 * abs(min(n9))
    assert abs(n9[-1]) < abs(L(a8, b8, "emploi", 2046))
    # finances publiques : moins de dette qu'en p8
    assert float(a9.dette_pib[2046] - b9.dette_pib[2046]) < float(a8.dette_pib[2046] - b8.dette_pib[2046])


def test_choc_demande_court_terme_inchange(envs):
    e8, e9, reg, r8, r9 = envs
    a9, a8 = _var(e9, reg, r9, _demande), _var(e8, reg, r8, _demande)
    for t in (2028, 2029, 2030):
        d9 = np.log(a9.pib[t] / r9["trajectoire"].pib[t]); d8 = np.log(a8.pib[t] / r8["trajectoire"].pib[t])
        assert d8 > 0 and abs(d9 / d8 - 1) < 0.10, t
    assert float(a9.ecart_offre.abs().max()) == 0.0         # aucun écart d'offre face à un choc de demande pur
