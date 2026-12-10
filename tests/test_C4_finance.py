"""Chantier C4 (m42_finance, mécanisme « finance_v1 ») : tests unitaires (transmission, cible de consommation, coût
d'usage), d'intégration (référence pC4 = référence pC1 en mode « ecart » ; signes des chocs de taux) et de cas limites."""
import copy
import pathlib
import sys

import numpy as np
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo/fiches/C"), str(R / "labo/fiches/C4")]

import m8_modele as M8  # noqa: E402
import m42_finance as F  # noqa: E402


# ------------------------------------------------------------------------------------------------------------- unitaires
def test_enregistrement():
    assert set(F.CROCHETS) >= {"lcu", "dC", "fin_annee"}
    assert M8.MECANISMES["finance_v1"] is F.CROCHETS
    assert M8.SPEC_DEFAUTS_V2["mecanismes"] == ()          # désactivé par défaut


def test_transmission_echelon():
    """Échelon permanent de +1 pt de l'Euribor en 2027 : réponse = R[j] l'année 2027 + j (puis constante)."""
    p = F.PARAMS
    st = {}
    for j, t in enumerate(range(2027, 2035)):
        e = F._transmis(st, t, 1.0, 0.0, p["R_men_i"], p["R_men_oat"])
        assert e == pytest.approx(p["R_men_i"][min(j, 4)])
        st[t] = {"di": 1.0, "do": 0.0}


def test_transmission_aller_retour():
    """Choc d'un an : l'écart s'annule à long terme (réponse R[j] − R[j−1])."""
    p = F.PARAMS
    st = {2027: {"di": 0.0, "do": 1.0}}
    for t in range(2028, 2034):
        e = F._transmis(st, t, 0.0, 0.0, p["R_snf_i"], p["R_snf_oat"])
        st[t] = {"di": 0.0, "do": 0.0}
    assert abs(e) < 1e-12


def test_transmission_ordres_de_grandeur():
    p = F.PARAMS
    # long terme : SNF surtout Euribor, ménages (habitat) surtout OAT ; somme < 1 (homogénéité rejetée, rapport §2.3)
    assert 0.6 < p["R_snf_i"][-1] < 0.8 and p["R_snf_oat"][-1] < 0.15
    assert 0.7 < p["R_men_i"][-1] + p["R_men_oat"][-1] < 1.0
    assert 0.2 < p["part_obligataire_snf"] < 0.5


def _etat(wf, wi, rr, pc=1.0, cvol=1.0e6):
    return {"wf": wf, "wi": wi, "rr": rr, "pc": pc, "cvol": cvol}


def test_cible_conso_signes_et_ordre_de_grandeur():
    sauv = dict(F.PARAMS)
    try:
        F.PARAMS.update(mode="ecart", pmc_fin=0.02, pmc_immo=0.0, psi_niveau=0.2)
        ref = _etat(3.0e6, 6.0e6, 1.0)
        A = {"_c4": {2030: _etat(3.0e6 + 1.0e5, 6.0e6, 1.0)}}
        s = F._cible_conso(A, 2030, ref)
        assert s == pytest.approx(0.02 * 1.0e5 / 1.0e6)      # 100 Md€ de patrimoine financier → +0,2 % de C (PMC 2 c)
        A = {"_c4": {2030: _etat(3.0e6, 6.0e6, 2.0)}}
        assert F._cible_conso(A, 2030, ref) == pytest.approx(-0.002)   # +1 pt de taux réel → −0,2 %
        A = {"_c4": {2030: _etat(3.0e6, 5.0e6, 1.0)}}
        assert F._cible_conso(A, 2030, ref) == 0.0                     # PMC immobilière nulle (estimation)
        # Pigou : prix +1 % à patrimoine nominal inchangé → patrimoine réel en baisse → cible en baisse
        A = {"_c4": {2030: _etat(3.0e6, 6.0e6, 1.0, pc=1.01)}}
        assert F._cible_conso(A, 2030, ref) < 0
    finally:
        F.PARAMS.clear(); F.PARAMS.update(sauv)


def test_cible_conso_sans_reference_neutre():
    A = {"_c4": {2030: _etat(1.0, 1.0, 5.0)}}
    assert F._cible_conso(A, 2030, None) == 0.0


# ---------------------------------------------------------------------------------------------------------- intégration
@pytest.fixture(scope="module")
def chocs():
    import c4_chocs as C4
    env = C4.G.Environnement.charger("pC4", "part_constante")
    r = C4.G.simuler(env, C4.regime()); b = r["trajectoire"]
    env1 = C4.G.Environnement.charger("pC1", "part_constante")
    b1 = C4.G.simuler(env1, C4.regime())["trajectoire"]
    f, mon = C4.chocs()["euribor_+1pt"]
    a = C4.G.simuler(env, C4.regime(**mon), C4.G.Programme("e", f, "e"), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    fi, moni = C4.chocs()["prix_immo_-10%"]
    ai = C4.G.simuler(env, C4.regime(**moni), C4.G.Programme("i", fi, "i"), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    return {"b": b, "b1": b1, "a": a, "ai": ai}


def test_reference_pC4_egale_pC1(chocs):
    """Mode « ecart » : la référence calibrée n'est pas modifiée (identité à 1e-9)."""
    b, b1 = chocs["b"], chocs["b1"]
    for k in ("pib", "c", "fbcf", "chomage", "pc", "dette_pib", "solde_exterieur", "supplement_demande_fermeture"):
        assert np.allclose(b[k].values, b1[k].values, rtol=1e-9, atol=1e-9), k


def test_choc_euribor_signes(chocs):
    a, b = chocs["a"], chocs["b"]
    for t in (2028, 2029, 2030, 2031):
        assert a.pib[t] < b.pib[t] and a.c[t] < b.c[t] and a.fbcf[t] < b.fbcf[t]
    assert -1.0 < 100 * np.log(a.pib[2030] / b.pib[2030]) < 0.0


def test_choc_prix_immobiliers_neutre_si_pmc_nulle(chocs):
    """PMC immobilière nulle (valeur centrale estimée) : un choc de prix immobiliers ne change pas l'économie, à la
    tolérance du point fixe annuel de M8 près (1e-7 : en variante, les taux corrigés partent des valeurs de la référence
    à convergence, d'où des écarts relatifs ≈ 1e-8 ; c4_chocs.csv : |écart| ≤ 1,6e-8)."""
    ai, b = chocs["ai"], chocs["b"]
    assert np.allclose(ai.pib.values, b.pib.values, rtol=1e-6, atol=0)
    assert np.allclose(ai.c.values, b.c.values, rtol=1e-6, atol=0)
