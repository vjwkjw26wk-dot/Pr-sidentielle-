"""Chantier C (lot 3) — tests du module M37 (métiers, besoins de recrutement, débutants, leviers).

Niveaux : unitaires (taux de sortie, dérive, structure des jeunes), identités (stock-flux, normalisation), ordres de
grandeur (« Métiers en 2030 »), signes (âge légal, levier de formation, immigration), non-régression (M36 inchangé,
cœur non modifié). Les tests sautent si les fichiers du recensement ne sont pas disponibles.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src")]

RAW = R / "data" / "raw"
pytestmark = pytest.mark.skipif(not ((R / "outputs" / "m37_rp2022.parquet").exists() or (RAW / "insee_rp2022_indreg.parquet").exists()),
                                reason="recensement 2022 indisponible")

import m37_metiers as C  # noqa: E402
import m36_competences as M36  # noqa: E402

A2011 = (R / "outputs" / "m37_rp2011.parquet").exists() or (RAW / "insee_rp2011_indreg_txt.zip").exists()
A2016 = (R / "outputs" / "m37_rp2016.parquet").exists() or (RAW / "insee_rp2016_indreg_csv.zip").exists()


@pytest.fixture(scope="module")
def g():
    return C.agregats_rp(2022)


@pytest.fixture(scope="module")
def eb():
    return C.emploi_branches()


@pytest.fixture(scope="module")
def proj(eb, g):
    return C.projeter(eb, g=g)


# ---------------------------------------------------------------- données et non-régression
def test_agregats_coherents_avec_m36(g):
    """Même champ que M36 : 28,3 M d'actifs occupés (branche et profession connues), mêmes effectifs par niveau."""
    m = M36.matrice_emploi()
    e = C._emploi(g)
    assert abs(e.poids.sum() / 1e3 - m.emploi_k.sum()) / m.emploi_k.sum() < 1e-6
    a = e.groupby("niveau").poids.sum() / 1e3
    b = m.groupby("niveau").emploi_k.sum()
    assert np.allclose(a.reindex(b.index).values, b.values, rtol=1e-6)


def test_m36_non_modifie():
    """M36 conserve ses résultats publiés (l301) : 622 000 départs par an avec son profil [H]."""
    d = M36.departs_retraite(10)
    assert abs(d.departs_k.sum() / 10 - 622.2) < 1.0


def test_emploi_branches_identite(eb):
    """Ventilation du non marchand : L + O + P + Q = emploi non marchand du cœur ; 29 branches."""
    traj = pd.read_csv(C.TRAJ_REFERENCE, index_col=0)
    assert list(eb.columns) == C.BRANCHES
    nm = eb[C.BRANCHES_NM].sum(axis=1)
    assert np.allclose(nm.values, traj.loc[eb.index, "NM_total"].values, rtol=1e-10)
    assert eb.index.min() == C.BASE


# ---------------------------------------------------------------- unitaires
def test_taux_sortie_bornes_et_forme():
    q = C.taux_sortie([2025, 2035])
    for (s, t), v in q.items():
        assert v.min() >= 0 and v.max() <= 1
        assert np.all(v[C.AGES < 50] == 0)
        assert v[C.AGES == 79][0] == 1.0
        # la sortie est concentrée entre 60 et 67 ans
        assert v[(C.AGES >= 60) & (C.AGES <= 67)].max() > 0.15


def test_age_legal_plus_bas_plus_de_departs(eb, g):
    """Signe : avec l'âge d'ouverture des droits à 62 ans (règle 2010), plus de départs en 2023-2032."""
    a = C.totaux(C.projeter(eb, g=g, mobilite=False), 2023, 2032)["departs"]
    b = C.totaux(C.projeter(eb, g=g, regle="2010", mobilite=False), 2023, 2032)["departs"]
    assert b > a


@pytest.mark.skipif(not (A2011 and A2016), reason="recensements 2011/2016 indisponibles")
def test_derive_normalisee():
    m = C.multiplicateurs_derive([2030, 2045])
    m22 = C.matrice_branche_domaine(2022)
    for t, mm in m.items():
        assert np.allclose((m22 * mm).sum(axis=1).values, m22.sum(axis=1).values, rtol=1e-10)
    d = C.derive_metiers()
    assert -1.0 < d["rho"] < 1.5 and d["n"] > 200


def test_structure_jeunes(g):
    sj = C.structure_jeunes(g)
    assert abs(sj["pi"].sum() - 1) < 1e-12
    assert np.allclose(sj["p_d_n"].sum(axis=1).values, 1.0)
    assert (sj["e"] > 0.4).all() and (sj["e"] < 1.0).all()
    assert sj["e"]["N5"] > sj["e"]["N1"]                      # emploi plus fréquent chez les diplômés


# ---------------------------------------------------------------- identités du stock-flux
def test_stock_flux(proj):
    r = proj["par_domaine"]
    D = proj["demande"]
    for t in (2025, 2035, 2047):
        e = r[r.annee == t].set_index("domaine").emploi
        assert np.allclose(e.values, D.loc[t, e.index].values, rtol=1e-8)
    pos = r[r.departs + r.creations >= 0]
    assert np.allclose(pos.postes, pos.departs + pos.creations)
    assert (r.postes >= 0).all()
    niv = proj["emploi_par_niveau"]
    assert np.allclose(niv.sum(axis=1).values, D.sum(axis=1).loc[niv.index].values, rtol=1e-8)


# ---------------------------------------------------------------- ordres de grandeur
def test_ordres_de_grandeur_metiers_2030(proj):
    """« Métiers en 2030 » : ≈ 800 000 postes à pourvoir par an, ≈ 90 % de remplacements (2019-2030, métropole)."""
    t = C.totaux(proj, 2023, 2032)
    assert 450 < t["departs"] < 750
    assert 500 < t["postes"] < 900
    assert 0.75 < t["part_remplacement"] < 1.0
    assert 500 < t["debutants"] < 800
    assert 30 < t["immigres"] < 120


def test_elevation_des_diplomes(proj):
    """Le renouvellement des générations accroît la part des diplômés du supérieur (comme M36)."""
    niv = proj["emploi_par_niveau"]
    p = niv.div(niv.sum(axis=1), axis=0)
    assert p.loc[2040, ["N4", "N5"]].sum() > p.loc[2022, ["N4", "N5"]].sum()
    assert p.loc[2040, "N1"] < p.loc[2022, "N1"]


# ---------------------------------------------------------------- leviers
def test_levier_formation_signe(eb, g, proj):
    pi = C.levier_formation(10.0, g=g)
    assert abs(pi.sum() - 1) < 1e-12 and (pi > 0).all()
    p1 = C.projeter(eb, pi=pi, g=g)
    n0, n1 = proj["emploi_par_niveau"], p1["emploi_par_niveau"]
    assert n1.loc[2040, ["N4", "N5"]].sum() > n0.loc[2040, ["N4", "N5"]].sum()
    assert np.allclose(n1.sum(axis=1).values, n0.sum(axis=1).values, rtol=1e-8)      # emploi total inchangé
    s = C.series_coeur("formation", choc_sup_pts=10, debut=2030)
    assert s["productivite"].loc[2046] > 0 and s["productivite"].loc[2029] == 0


def test_levier_reconversions_reduit_desequilibre(eb, g, proj):
    rc = C.levier_reconversions({"43": 10000.0}, debut=2027)
    p1 = C.projeter(eb, reconversions=rc, g=g)
    a = proj["par_domaine"].query("annee == 2030 and domaine == '43'").desequilibre.iloc[0]
    b = p1["par_domaine"].query("annee == 2030 and domaine == '43'").desequilibre.iloc[0]
    assert abs((a - b) - 10000.0) < 1e-6


def test_levier_immigration(g):
    r = C.levier_immigration(20.0, debut=2028, annees=range(2023, 2041), g=g)
    em = r["emplois_domaine"]
    assert em.loc[2027].sum() == 0
    # M29 : les entrées de l'année t sont en emploi à partir de t + 1 (stock en fin d'année précédente)
    assert em.loc[2029:2032].sum(axis=1).min() > 0
    stock = r["emplois_stock"]
    # entrées en emploi cumulées = stock d'emplois (flux positifs) à la fin de la montée en charge
    assert em.loc[2028:2040].sum().sum() >= stock.loc[2040] * 0.99
    s = C.series_coeur("immigration", entrees_travail_k=20, debut=2028, annees=range(2023, 2041))
    assert s["population_active"].loc[2035] > 0


def test_levier_apprentissage_sans_parametre_ne_transmet_rien():
    a = C.levier_apprentissage(1000.0, params={})
    assert (a.apprentis_sup == 0).all()
