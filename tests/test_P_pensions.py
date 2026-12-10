"""Chantier P (L1-09) — options de M9 sur la dynamique des pensions (désactivées par défaut).

Rapide (≈ 1 min) : M9 seul, sans environnement macro. Voir labo/fiches/P/RAPPORT.md."""
import pathlib
import sys

import numpy as np
import pytest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RACINE / "src"), str(RACINE / "labo" / "fiches" / "P")]
import m9_retraites as M9  # noqa: E402

OPTIONS_P = {"PRIX_OBSERVES_REFERENCE": True, "LIQUIDATION_AOD_INTEGRALE": True, "LISSAGE_GENERATION": True,
             "ANNEE_DEBUT_POINTS": 1996, "PHASE_25_ANS": True}


def test_options_desactivees_par_defaut():
    assert M9.PRIX_OBSERVES_REFERENCE is False and M9.LIQUIDATION_AOD_INTEGRALE is False
    assert M9.LISSAGE_GENERATION is False and M9.ANNEE_DEBUT_POINTS is None
    assert M9.PHASE_25_ANS is False and M9.REGLES_AGIRC_ARRCO_COR is False
    assert M9.PART_REGIMES_POINTS == 0.0


def test_decalage_liquidation():
    f = M9.Pensions._decalage_liquidation
    beta = 0.78
    assert f(1955, "actuelle", beta, "M") == 0.0                 # historique inchangé
    assert f(1960, "actuelle", beta, "F") == 0.0
    # génération 1969 : AOD 64 ans, durée 172 trimestres (contre 170 pour 1963)
    assert f(1969, "actuelle", beta, "M") == pytest.approx((1 - beta) * 2.0 + 0.75 * 2 / 4)
    assert f(1969, "2010", beta, "M") == pytest.approx(0.75 * 2 / 4)   # règle à 62 ans : seul l'effet de durée


@pytest.fixture(scope="module")
def act():
    return M9.ActiviteSeniors()


def _avec(opts, fn):
    anc = {k: getattr(M9, k) for k in opts}
    try:
        for k, v in opts.items():
            setattr(M9, k, v)
        return fn()
    finally:
        for k, v in anc.items():
            setattr(M9, k, v)


def test_ecart_valeur_point(act):
    def calc():
        P = M9.Pensions(act)
        prix = {t: P._prix(t) for t in range(1990, 2031)}
        sal = {t: P._sal(t) for t in range(1990, 2025)}
        for t in range(2025, 2031):
            sal[t] = sal[t - 1] * 1.02
        prix.update({t: prix[2025] * 1.015 ** (t - 2025) for t in range(2026, 2031)})
        return P, prix, sal
    P, prix, sal = _avec({"PART_REGIMES_POINTS": 0.28}, calc)
    assert P._ecart_valeur_point(2025, sal, prix) == 1.0
    i25 = prix[2025] / prix[2024]
    assert P._ecart_valeur_point(2026, sal, prix) == pytest.approx(1 / i25)            # pas de revalorisation nov. 2025
    r27 = (1.015 - 0.004) / 1.015 / i25
    assert P._ecart_valeur_point(2027, sal, prix) == pytest.approx(r27)
    v = _avec({"REGLES_AGIRC_ARRCO_COR": "observe"}, lambda: P._ecart_valeur_point(2030, sal, prix))
    assert v == pytest.approx(r27)                                                       # 2028+ : prix
    v = _avec({"REGLES_AGIRC_ARRCO_COR": "cor"}, lambda: P._ecart_valeur_point(2029, sal, prix))
    assert v == pytest.approx(r27 * ((1.02 - 0.0116) / 1.015) ** 2)                      # salaire − 1,16 %


def _noria(P, a, b):
    na, ma = P.masse(a)
    nb, mb = P.masse(b)
    return 100 * np.log((mb / nb) / (ma / na) / (P._prix(b - 1) / P._prix(a - 1))) / (b - a)


def test_noria_historique_et_calage(act):
    """Effet de noria 2015-2023 (évolution de la pension moyenne hors revalorisation) : DREES 0,60 %/an [D] ; M9 par
    défaut ≈ 1 %/an ; les corrections P4-P5 le ramènent sous 0,8 %/an. Le calage 2015 reste exact."""
    def calc():
        P = M9.Pensions(act)
        return P, _noria(P, 2015, 2023), P.masse(2015)
    P0, n0, _ = _avec({"PART_REGIMES_POINTS": 0.28}, calc)
    P1, n1, (nb, ma) = _avec({"PART_REGIMES_POINTS": 0.28, **OPTIONS_P}, calc)
    assert n0 > 0.9
    assert 0.4 < n1 < 0.8 and n1 < n0 - 0.2
    assert nb == pytest.approx(P1.obs.retraites[2015], rel=1e-9)
    assert ma / 1e6 == pytest.approx(P1.obs.masse_droit_direct[2015], rel=1e-9)


def test_entrees_sans_annee_creuse(act):
    """Sans lissage, deux années quasi sans entrées (relèvement de l'AOD discrétisé) ; avec P2 + P3 l'écart est réduit."""
    def entrees():
        P = M9.Pensions(act)
        n = [P.masse(t)[0] for t in range(2025, 2035)]
        return np.diff(n)
    d0 = _avec({}, entrees)
    d1 = _avec({"LIQUIDATION_AOD_INTEGRALE": True, "LISSAGE_GENERATION": True}, entrees)
    assert d0.min() < 0                                    # 2026 ou 2033 : baisse du nombre de retraités
    assert d1.min() > 0
