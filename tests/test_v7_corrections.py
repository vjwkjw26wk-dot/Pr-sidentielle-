"""Tests des corrections de l'audit V7 (version 4.0). Rapides : aucune microsimulation OpenFisca."""
import copy
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo" / "fiches" / "V3")]
import m25_programmes as P  # noqa: E402
import m30_population_active as M30  # noqa: E402


class Ex:
    def __init__(self):
        idx = range(2024, 2048)
        self.population_active = pd.Series(30000.0, index=idx)
        self.pa_base = None
        self.pa_composantes = None
        self.productivite = None


def test_V7_T01_composantes_conservees():
    """Une traduction transmet la composante « retraites » ; un programme appliqué ensuite (M30.poser d'une autre
    composante) ne l'efface plus."""
    ref, var = Ex(), Ex()
    M30.poser(var, "retraites", pd.Series(-500.0, index=var.population_active.index))
    ec = P._ecarts(ref, var)
    assert ec["population_active"][0] == "population_active_v7"
    cible = Ex()
    P.appliquer_ecarts({"ecarts": ec, "mesure_menages": None}, cible)
    M30.poser(cible, "migrations", pd.Series(-100.0, index=cible.population_active.index))
    assert float(cible.population_active[2036]) == pytest.approx(30000 - 500 - 100)


def test_V7_13_productivite_en_ecart():
    ref, var = Ex(), Ex()
    var.productivite = pd.Series({2028: 0.01})
    ec = P._ecarts(ref, var)
    assert ec["productivite"][0] == "difference"
    cible = Ex()
    cible.productivite = pd.Series({2028: 0.005})              # variante d'environnement
    P.appliquer_ecarts({"ecarts": ec, "mesure_menages": None}, cible)
    assert float(cible.productivite[2028]) == pytest.approx(0.015)


def test_V7_05_marges_additives():
    ref, var = Ex(), Ex()
    ref.marges_branche, var.marges_branche = None, {"C": {2027: -0.002, 2030: -0.002}}
    ec = P._ecarts(ref, var)
    cible = Ex()
    cible.marges_branche = {"C": {2027: 0.001}}
    P.appliquer_ecarts({"ecarts": ec, "mesure_menages": None}, cible)
    assert cible.marges_branche["C"][2027] == pytest.approx(-0.001)


def test_V7_03_part_d2_consommation():
    import m8_modele as M8
    assert 0.3 < M8.PART_D2_CONSO < 0.5


def test_V7_11_erosion_successions():
    import m13_comportements as B13
    assert B13.part_perdue_successions("centrale") == pytest.approx(0.25)


def test_V7_T02_paquet_migratoire():
    """Le paquet M29 qui remplace P03 réduit la population et produit des économies inférieures au maximum atteignable."""
    import m29_migrations as M29
    import v301_dynamique as V
    sc = V.scenario_p03(**V.P03_M29)
    r = M29.resultats(sc, range(2026, 2048))
    dep = M29.depenses_publiques(r)
    assert float(r.population[2036]) < -300
    assert -9200 < float(dep.prestations_Meur[2028]) < 0


def test_V7_PA01_alignement_masse_totale():
    import m34_moteur_dynamique as M34
    assert 0.2 < M34.PART_SALAIRES_PUBLICS < 0.3
