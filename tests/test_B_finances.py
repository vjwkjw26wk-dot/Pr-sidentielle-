"""Chantier B (déc. 2026) — finances publiques : charge d'intérêts (M17), taux de référence (m8_reference), pensions (M9).

Tests unitaires (rapides, sans calibrage) :
  - λ de M17 : mode par défaut inchangé ; mode « observe » : reproduit exactement la charge D41 publiée cumulée 2023-2025 ;
  - options de m8_reference désactivées par défaut ; trajectoire OAT « lot1 » sans années observées (erreur documentée)
    et complétée par l'option ;
  - cohérence des données : D41 consolidé des APU (Eurostat gov_10a_main) = 65,7 Md€ en 2025 (PLF 2027 : 65,7 Md€).
Test d'intégration (environnement p7 en cache, sinon ≈ 4 min) : la configuration p7 par défaut garde λ = 1,257 et une
charge d'intérêts 2025 de 2,80 % du PIB (non-régression), la correction « oat » ramène 2024-2025 à ±0,1 pt des données.
"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo" / "fiches" / "B")]
import numpy as np, pandas as pd, pytest
import m8_modele as M8, m17_dette as D, m8_reference as RF, m7_series as S


@pytest.fixture(scope="module")
def donnees():
    _men, apu = M8.comptes_menages_apu()
    mac = S.macro()
    lt, st = D.taux_observes()
    infl = 100 * (mac.p_c / mac.p_c.shift(1) - 1)
    return apu, mac, lt, st, infl


def test_d41_consolide_publie(donnees):
    apu, mac, *_ = donnees
    assert abs(apu.d41pay[2025] / 1e3 - 65.7) < 0.1            # PLF 2027 (Sénat, tome I) : 65,7 Md€, 2,2 % du PIB
    assert abs(100 * apu.d41pay[2025] / mac.pib_cp[2025] - 2.2) < 0.05


def test_lambda_defaut_inchange(donnees):
    apu, mac, lt, st, infl = donnees
    assert D.mode_lambda() == "origine"
    P = D.initialiser_historique(apu.dette, 2022, lt, st, duree_cible=M8.DUREE_VIE_DETTE, inflation=infl, charge_observee=apu.d41pay)
    assert abs(P.lam - 1.2569843702760173) < 1e-12


def test_lambda_observe_reproduit_charge_publiee(donnees):
    apu, mac, lt, st, infl = donnees
    P = D.initialiser_historique(apu.dette, 2022, lt, st, duree_cible=M8.DUREE_VIE_DETTE, inflation=infl,
                                 charge_observee=apu.d41pay, mode="observe")
    assert 0.8 < P.lam < 1.1 and P.lambda_origine > 1.2
    tot = sum(d["nouvelles"] + P.lam * d["origine"] for d in P.lambda_detail.values())
    assert abs(tot - sum(apu.d41pay[t] for t in (2023, 2024, 2025))) < 1e-6 * tot
    # le portefeuille renvoyé est celui de l'origine (non avancé)
    assert P.annee == 2022 and abs(P.encours() / apu.dette[2022] - 1) < 0.02


def test_lambda_mode_lu_dans_spec():
    M8.SPEC["dette_lambda"] = "observe"
    try:
        assert D.mode_lambda() == "observe"
    finally:
        M8.SPEC.pop("dette_lambda")
    assert D.mode_lambda() == "origine"


def test_options_reference_desactivees():
    assert RF.OAT_LOT1_HISTORIQUE is False and RF.TAUX_COURT_OBSERVE is False


def test_trajectoire_oat_lot1_sans_annees_observees():
    """Erreur documentée (chantier B) : la trajectoire lot1 ne couvre que 2026+, d'où l'option OAT_LOT1_HISTORIQUE."""
    tr = RF.trajectoire_oat_lot1(list(range(2019, 2048)))
    assert min(tr) == 2026 and 2025 not in tr


def test_taux_court_observe_reference():
    tc = RF.taux_court_observe_reference(list(range(2019, 2048)))
    _lt, st = D.taux_observes()
    assert all(abs(tc[t] - st[t]) < 1e-12 for t in (2023, 2024, 2025))
    assert 1.0 < tc[2026] < 3.0 and tc[2047] == tc[2030]


def test_p7_defaut_et_correction_oat():
    import b_simuler as B
    env, r = B.simuler("p7", "origine")
    assert abs(r.lambda_m17.iloc[0] - 1.2569843702760173) < 1e-12
    assert abs(100 * r.interets[2025] / r.pib_nominal[2025] - 2.80) < 0.01
    assert r.oat_exogene[2024] > 4.0                      # erreur reproduite par défaut (taux de 2047)
    env, r = B.simuler("p7", "oat")
    assert abs(r.oat_exogene[2024] - 2.97) < 0.01
    for t, obs in ((2024, 2.05), (2025, 2.20)):
        assert abs(100 * r.interets[t] / r.pib_nominal[t] - obs) < 0.1
