"""Chantier E (audit indépendant, décembre 2026) — batterie de cohérence macroéconomique, configuration de travail
p8 + regime_lot1("R2") (environnement mis en cache dans outputs/ ; durée totale ≈ 2-3 min).

Trois familles :
  1. identités et cohérence temporelle (doivent passer) : B9 des APU, solde/dette en % du PIB, dette-solde dans les
     variantes, aucun effet avant la mesure, reprise de simulation, isolation de la règle d'or D, instrument « dépense » ;
  2. signes et ordres de grandeur des réponses à des chocs simples (doivent passer) ;
  3. anomalies démontrées par le chantier E (labo/fiches/E/RAPPORT.md) : `xfail(strict=True)`. Quand une anomalie est
     corrigée, le test passe et pytest le signale (XPASS strict = échec) : retirer alors la marque.

Usage : python3 -m pytest -q tests/test_E_coherence.py -p no:cacheprovider
"""
import copy
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "labo" / "fiches" / "E")]

import numpy as np
import pandas as pd
import pytest

import outils_e as O
import e03_regle_D_synthetique as RD

CHOCS = list(O.CHOCS)


@pytest.fixture(scope="module")
def ref():
    return O.reference("p8", "R2")["trajectoire"]


@pytest.fixture(scope="module")
def chocs():
    return {n: O.evaluer_choc(n) for n in CHOCS}


# ------------------------------------------------------------------------------------------------ 1. identités
def test_identites_apu_reference(ref):
    a = ref
    assert float((a.solde - (a.recettes - a.depenses)).abs().max()) < 1e-6
    assert float((a.solde_pib - 100 * a.solde / a.pib_nominal).abs().max()) < 1e-9
    assert float((a.dette_pib - 100 * a.dette / a.pib_nominal).abs().max()) < 1e-9
    sf = (a.dette.diff() + a.solde).loc[2026:]          # flux de créances : calés jusqu'en 2025, nuls ensuite
    assert float(sf.abs().max()) < 1e-6 * float(a.dette.max())


@pytest.mark.parametrize("nom", CHOCS)
def test_dette_solde_variantes(chocs, nom):
    a, b = chocs[nom]
    d = (b.dette.diff() - a.dette.diff()) + (b.solde - a.solde)
    assert float(d.loc[2024:].abs().max()) < 1e-6 * float(a.dette.max()), nom


@pytest.mark.parametrize("nom", CHOCS)
def test_aucun_effet_avant_la_mesure(chocs, nom):
    a, b = chocs[nom]
    assert O.ecart_avant(a, b) == 0.0, nom


def test_reprise_de_simulation_p8():
    """Lot 0 : la reprise depuis l'état de fin d'année redonne la simulation complète au bit près (p8), y compris quand
    le terme de calage de l'année suivante change (usage du calage)."""
    import e01_reprise as E1
    r = E1.tester("p8", t0s=(2026,))
    assert r[2026]["reprise_meme_exogenes"][0] == 0.0
    assert r[2026]["reprise_calage_perturbe"][0] == 0.0
    assert r[2026]["controle_sensibilite_perturbation"][0] > 1e-3


def test_regle_D_isolation_entre_simulations():
    """L'état de la règle d'or D (_rd : capital public, plafond C1, frein, report) est propre à chaque simulation."""
    import m23_regimes as G
    e = O.env()
    reg = G.regime_lot1("RD")
    a = G.simuler(e, reg)
    G.simuler(e, reg, G.Programme("g", O.choc_depense_publique(2.0)))
    b = G.simuler(e, reg)
    assert a["effort"] == b["effort"]
    assert float((a["trajectoire"].dette_pib - b["trajectoire"].dette_pib).abs().max()) == 0.0


def test_instrument_depense_realise_l_effort(chocs):
    """−1 pt de PIB ex ante sur la consommation publique : la dépense de consommation publique baisse de 1 pt ± 10 %."""
    a, b = chocs["depense_publique_-1pt"]
    d = 100 * ((b.fp_remunerations_publiques + b.fp_conso_publique_hors_remun)
               - (a.fp_remunerations_publiques + a.fp_conso_publique_hors_remun)) / a.pib_nominal
    for t in (2027, 2031, 2036, 2046):
        assert -1.1 < float(d[t]) < -0.9, (t, float(d[t]))


# ------------------------------------------------------------------------------------------- 2. signes et ordres
def _e(chocs, nom):
    return O.ecarts(*chocs[nom])


def test_choc_depense_publique(chocs):
    d = _e(chocs, "depense_publique_-1pt")
    assert -1.6 < d.loc[2027, "pib_%"] < -0.5               # multiplicateur de première année 0,5-1,6
    assert d.loc[2027, "chomage_pt"] > 0 and d.loc[2027, "solde_primaire_pt"] > 0
    assert d.loc[2031, "prix_conso_%"] < 0
    assert d.loc[2046, "dette_pib_pt"] < 0


def test_choc_tva(chocs):
    d = _e(chocs, "tva_+1pt")
    assert 1.0 < d.loc[2027, "prix_conso_%"] < 2.5           # répercussion mécanique ≈ 0,9/0,53 ≈ 1,7 %
    assert d.loc[2027, "pib_%"] < 0 and d.loc[2027, "solde_pib_pt"] > 0
    assert d.loc[2027, "salaire_reel_%"] < 0


def test_choc_cotisations(chocs):
    d = _e(chocs, "cotisations_+10Md")
    assert d.loc[2027, "solde_pib_pt"] > 0
    assert d.loc[2031, "emploi_k"] < 0 and d.loc[2031, "prix_conso_%"] > 0


def test_choc_taux_signe(chocs):
    d = _e(chocs, "taux_+1pt")
    assert 0.9 < d.loc[2027, "oat_pt"] < 1.1
    assert d.loc[2036, "dette_pib_pt"] > 0 and d.loc[2031, "pib_%"] <= 0


def test_choc_petrole_signe(chocs):
    d = _e(chocs, "petrole_+50%")
    assert d.loc[2027, "prix_conso_%"] > 0 and d.loc[2027, "pib_%"] < 0 and d.loc[2027, "solde_ext_pt"] < 0


def test_choc_productivite_signe(chocs):
    d = _e(chocs, "productivite_+1%")
    assert d.loc[2027, "potentiel_%"] > 0.9 and d.loc[2031, "prix_conso_%"] < 0 and d.loc[2046, "pib_%"] > 0


def test_choc_population_active_signe(chocs):
    d = _e(chocs, "population_active_+1%")
    assert d.loc[2027, "chomage_pt"] > 0 and d.loc[2036, "emploi_k"] > 0 and d.loc[2046, "potentiel_%"] > 0.5


# --------------------------------------------------------------------------------- 3. anomalies démontrées (xfail)
def test_E_A1_clause_au_plus_deux_ans():
    # corrigé le 10 déc. : au plus d_clause_max années consécutives, puis d_clause_repos (3) années hors clause
    r = RD.test_a1()
    an = r["annees_clause"]
    episodes, cur = [], [an[0]]
    for a in an[1:]:
        if a == cur[-1] + 1:
            cur.append(a)
        else:
            episodes.append(cur); cur = [a]
    episodes.append(cur)
    assert max(len(e) for e in episodes) <= r["nb_autorise_specification"]
    assert all(e2[0] - e1[-1] - 1 >= 3 for e1, e2 in zip(episodes, episodes[1:]))


@pytest.mark.xfail(strict=True, reason="E-A2 : quand le plafond de variation lie chaque année, l'effort non fait pendant la clause n'est jamais rattrapé (propriété du plafond, assumée ; le report explicite est désormais en option d_report)")
def test_E_A2_report_non_perdu():
    r = RD.test_a2()
    assert abs(r["perte"]) < 1e-6


def test_E_A3_rattrapage_trois_ans_a_chaque_episode():
    r = RD.test_a3()
    assert r["report_3_ans_apres_episode_1"] == 0.0 and r["report_3_ans_apres_episode_2"] < 1e-9


def test_E_A4_pas_de_depassement_apres_clause():
    r = RD.test_a4()
    assert r["depassement_cible_max_avec_report_pt"] < 0.01


@pytest.mark.xfail(strict=True, reason="E-A5 : intérêts publics versés à aucun secteur (somme des capacités de financement non bouclée)")
def test_E_A5_bouclage_des_capacites_de_financement():
    a = O.reference("p8", "R0")["trajectoire"]
    res = 100 * (a.capacite_menages + a.capacite_s11 + a.solde - a.solde_exterieur) / a.pib_nominal
    assert abs(float(res[2046] - res[2026])) < 1.0          # secteurs omis (S12, ISBLSM) : résidu à peu près stable


@pytest.mark.xfail(strict=True, reason="E-A6 : cotisations employeurs : base (d61 ménages ≠ d61 APU) et cotisations sur la hausse")
def test_E_A6_rendement_ex_ante_cotisations(chocs):
    a, b = chocs["cotisations_+10Md"]
    attendu = 10e3 * float(a.pib_nominal[2027] / a.pib_nominal[2025]) if 2025 in a.index else 10e3
    assert abs(float(b.cotisations[2027] - a.cotisations[2027]) / attendu - 1) < 0.05


@pytest.mark.xfail(strict=True, reason="E-A7 : productivité par tête traitée comme une PGF dans le potentiel (×1/(1−α))")
def test_E_A7_productivite_par_tete(chocs):
    a, b = chocs["productivite_+1%"]
    t = 2046
    dpot = np.log(b.pib_potentiel[t] / b.emploi_structurel[t]) - np.log(a.pib_potentiel[t] / a.emploi_structurel[t])
    assert 0.9 < dpot / 0.01 < 1.15


@pytest.mark.xfail(strict=True, reason="E-B1 : transmission des taux à l'activité quasi nulle (fermeture Z et coût du crédit)")
def test_E_B1_taux_effet_sur_activite(chocs):
    d = _e(chocs, "taux_+1pt")
    assert d.loc[2031, "pib_%"] < -0.1                     # Mésange, FR-BDF : −0,2 à −0,5 % à 3-5 ans pour +100 pb


@pytest.mark.xfail(strict=True, reason="E-C1 : équation W4 non homogène (salaire réel dépend de l'inflation à long terme)")
def test_E_C1_homogeneite_salaire():
    import e05_homogeneite_salaires as W   # noqa: F401  (exécute le test ; ≈ 20 s)
    import json
    r = json.loads((R / "labo/fiches/E/resultats/e05_homogeneite_salaires.json").read_text())
    assert abs(r["inflation_mondiale_+1pt"]["2046"]["salaire_reel_relatif_productivite_%"]) < 1.0


@pytest.mark.xfail(strict=True, reason="E-C2 : effet de second tour d'un choc pétrolier ×4-5 (cible salariale sans termes de l'échange)")
def test_E_C2_petrole_second_tour(chocs):
    d = _e(chocs, "petrole_+50%")
    assert d.loc[2046, "prix_conso_%"] < 2.5
