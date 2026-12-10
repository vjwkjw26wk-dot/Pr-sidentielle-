"""Chantier Z2 (10 déc. 2026) — canaux de transmission et cohérence sectorielle, configuration p13 +
regime_central("R2", "centrale"). Rapport : labo/fiches/Z2/RAPPORT.md. Durée ≈ 1-2 min (environnement en cache).

Deux familles :
  1. outil « Z gelé » du chantier (Exogenes.gel["Z"], option existante de M8) : équivalence avec la configuration pZ0 du
     chantier Z1 quand elle existe, absence d'effet avant la mesure, Zdev nul ;
  2. anomalies démontrées par Z2 : `xfail(strict=True)` (un XPASS signale une correction : retirer alors la marque).

Usage : python3 -m pytest -q tests/test_Z2_canaux.py -p no:cacheprovider
"""
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "labo" / "fiches" / "Z2"), str(R / "labo" / "fiches" / "E")]

import numpy as np
import pytest

import m23_regimes as G
import z202_canaux_chocs as Z


@pytest.fixture(scope="module")
def ref():
    return G.simuler(Z.env(), Z.regime())


@pytest.fixture(scope="module")
def zref(ref):
    return ref["trajectoire"].supplement_demande_fermeture.to_dict()


@pytest.fixture(scope="module")
def choc_G_gele(zref):
    f, kw = Z.chocs()["G_+1pt"]
    return Z.simuler_paire("G_+1pt", f, kw, True, (), zref, {})


@pytest.fixture(scope="module")
def choc_bund(zref):
    f, kw = Z.chocs()["bund_+1pt"]
    return Z.simuler_paire("bund_+1pt", f, kw, False, (), zref, {})


# ------------------------------------------------------------------------------------------------ 1. outil Z gelé
def test_z_gele_zdev_nul_et_rien_avant_la_mesure(choc_G_gele):
    a, b = choc_G_gele
    assert float((b.supplement_demande_fermeture - a.supplement_demande_fermeture).abs().max()) == 0.0
    assert float((b.pib - a.pib).loc[:2026].abs().max()) == 0.0
    assert float(100 * np.log(b.pib[2027] / a.pib[2027])) > 0.5       # le choc de demande agit


def test_z_gele_equivaut_a_pZ0(choc_G_gele):
    """Le gel de Z par Exogenes.gel (Z2) et la configuration pZ0 (Z1, Zdev = 0) donnent la même variante."""
    if "pZ0" not in G.CONFIGURATIONS:
        pytest.skip("configuration pZ0 (chantier Z1) absente")
    e = G.Environnement.charger("pZ0", "part_constante")
    reg = Z.regime()
    r0 = G.simuler(e, reg)
    f, _ = Z.chocs()["G_+1pt"]
    v = G.simuler(e, reg, G.Programme("G", f), effort_impose=r0["effort"], ref_traj=r0["trajectoire"])["trajectoire"]
    a, b = choc_G_gele
    d1 = np.log(b.pib / a.pib).loc[2027:]
    d2 = np.log(v.pib / r0["trajectoire"].pib).loc[2027:]
    assert float((d1 - d2).abs().max()) < 1e-9


# ------------------------------------------------------------------------------------------- 2. anomalies (xfail)
@pytest.mark.xfail(strict=True, reason="Z2-A1 : sans Z, aucun canal explicite ne ramène l'économie vers l'équilibre "
                                        "(choc G +1 pt : 94 % de l'écart de chômage subsiste après 20 ans ; Mésange : ≈ 20 % à 10 ans)")
def test_Z2_A1_retour_sans_Z(choc_G_gele):
    a, b = choc_G_gele
    pa = Z.env().R["exogenes"].population_active
    g = (Z.ugap(b, pa) - Z.ugap(a, pa)).loc[2027:]
    pic = float(g[g.abs().idxmax()])
    assert abs(float(g[2046]) / pic) < 0.5


@pytest.mark.xfail(strict=True, reason="Z2-A2 (= E-A5) : les intérêts publics ne sont versés à aucun secteur : le "
                                        "résidu du bouclage varie de −Δ intérêts (Bund +1 pt : −4,2 pts de PIB en 2046)")
def test_Z2_A2_interets_publics_verses(choc_bund):
    a, b = choc_bund
    res = lambda x: 100 * (x.capacite_menages + x.capacite_s11 + x.solde - x.solde_exterieur) / x.pib_nominal  # noqa: E731
    assert abs(float(res(b)[2046] - res(a)[2046])) < 0.3


@pytest.mark.xfail(strict=True, reason="Z2-B1 : le facteur commun des parts importées φ atteint la borne de la "
                                        "dichotomie (3,0) dès 2043 dans la référence p13 R2 : importations de Leontief < cible")
def test_Z2_B1_phi_sous_la_borne(ref):
    assert float(ref["trajectoire"].phi.max()) < 2.99


@pytest.mark.xfail(strict=True, reason="Z2-B2 : taux de pénétration des importations (volume) doublé en 20 ans dans la "
                                        "référence (0,34 en 2025 → 0,67 en 2046 ; observé +0,5 pt/an en 2000-2019)")
def test_Z2_B2_penetration_importations_plausible(ref):
    a = ref["trajectoire"]
    assert float(a.m[2046] / a.pib[2046] - a.m[2025] / a.pib[2025]) < 0.5 * 21 / 100 * 1.5


@pytest.mark.xfail(strict=True, reason="Z2-C1 : transmission de long terme de l'OAT au taux des crédits aux SNF de "
                                        "0,05 (équation M24 : le crédit SNF suit l'Euribor) : choc Bund +1 pt → PIB −0,02 %")
def test_Z2_C1_transmission_taux_long_snf():
    import m24_monetaire as M24
    p = M24.parametres()
    assert p["entreprises_long"] / p["entreprises_vitesse"] > 0.3
