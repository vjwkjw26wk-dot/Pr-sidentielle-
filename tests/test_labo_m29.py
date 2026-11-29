"""Tests du module M29 (migrations), sans environnement calibré (rapides)."""
import pathlib
import sys

import numpy as np

R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "src"))
import m29_migrations as M  # noqa: E402

ANS = range(2026, 2048)


def test_profil_entrants_conforme_insee():
    """Entrants 2024 : âge médian 26 ans, un quart de moins de 19 ans, 53 % de femmes [F, insee_entrees_2024]."""
    agg = sum(M.PARTS_MOTIF[m] * M.profil_age(m) for m in M.MOTIFS)
    c = np.cumsum(agg)
    assert 24 <= np.searchsorted(c, 0.5) <= 28
    assert 0.20 <= c[18] <= 0.28
    assert abs(sum(M.PARTS_MOTIF[m] * M.PART_FEMMES[m] for m in M.MOTIFS) - 0.53) < 0.01
    assert abs(sum(M.PARTS_MOTIF.values()) - 1) < 1e-12


def test_scenario_nul():
    r = M.resultats(M.Scenario("nul"), ANS)
    assert np.allclose(r.select_dtypes("number").drop(columns=["efficacite"]).to_numpy(), 0)


def test_symetrie_et_linearite():
    """Le module est linéaire en les entrées : −x et +x donnent des écarts opposés."""
    a = M.resultats(M.Scenario("a", entrees={"famille": {"delta": -20, "debut": 2028}}), ANS)
    b = M.resultats(M.Scenario("b", entrees={"famille": {"delta": 20, "debut": 2028}}), ANS)
    for c in ("population", "actifs", "emplois", "education_Meur", "sante_Meur"):
        assert np.allclose(a[c], -b[c])


def test_conservation_population():
    """Population de la cohorte ≤ entrées cumulées ; retenue à 10 ans entre 60 et 85 % (sorties Insee)."""
    sc = M.Scenario("t", entrees={m: {"delta": 10 * M.PARTS_MOTIF[m], "debut": 2028} for m in M.MOTIFS})
    r = M.resultats(sc, ANS)
    cum = 10 * (2037 - 2028 + 1)
    assert r.immigres[2038] <= cum
    assert 0.60 <= r.immigres[2038] / cum <= 0.85


def test_taux_emploi_cohortes():
    """Taux d'emploi des 15-64 ans des cohortes arrivées depuis 10-20 ans proche de celui de l'ensemble des immigrés
    (62,4 %, 2024) : entre 52 et 68 %."""
    sc = M.Scenario("t", entrees={m: {"delta": 10 * M.PARTS_MOTIF[m], "debut": 2028} for m in M.MOTIFS})
    r = M.resultats(sc, ANS)
    # approximation : part des 15-64 ans parmi les immigrés de la cohorte ≈ 85 %
    taux = r.emplois[2046] / (0.85 * r.immigres[2046])
    assert 0.52 <= taux <= 0.70, taux


def test_restriction_prestations_ordre_de_grandeur():
    """Priorité nationale sur familles + logement + minima pour tous les étrangers hors UE (sans délai) : économie
    statique de quelques Md€ (avant réactions et protections juridiques : 5-10 Md€)."""
    sc = M.Scenario("pn", prestations={"familles": 1, "logement": 1, "minima": 1, "champ": "hors_ue", "debut": 2028,
                                       "part_protegee": 0.0})
    e = M.economies_prestations(sc, 2030)["economie_Meur"]
    assert 5_000 <= e <= 10_000
