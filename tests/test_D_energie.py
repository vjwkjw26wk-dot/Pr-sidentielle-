"""Chantier D — tests du module satellite énergie (M38) : identités, ordres de grandeur, cohérence entre sources.
Rapides (données en cache data/raw, pas de simulation du cœur)."""
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

import m38_energie as M38  # noqa: E402


def test_nace_vers_cpa():
    assert M38.nace_vers_cpa("C10-C12") == "CPA_C10-12"
    assert M38.nace_vers_cpa("M69_M70") == "CPA_M69_70"
    assert M38.nace_vers_cpa("D") == "CPA_D"
    assert M38.nace_vers_cpa("HH") == "HH"


def test_pefa_couvre_les_64_produits_et_menages():
    import m5_productif as m5
    u = M38.pefa(2022, "USE")
    assert set(m5.A64) <= set(u.index) and "HH" in u.index
    codes = [c for ks in M38.VECTEURS.values() for c in ks]
    assert (u[codes].values >= 0).all()          # produits énergétiques ; SD_IO et pertes peuvent être négatifs


def test_identite_vecteurs():
    """(E1) la somme des vecteurs égale la somme des produits PEFA regroupés (aucun double compte)."""
    m = M38.pefa(2022, "USE")
    v = M38.par_vecteur(m)
    codes = [c for ks in M38.VECTEURS.values() for c in ks]
    assert len(codes) == len(set(codes))
    assert np.allclose(v.sum(axis=1), m.reindex(columns=codes).fillna(0).sum(axis=1))


def test_emissions_combustion_ordre_de_grandeur():
    """CO2 de combustion (PEFA × GIEC) : 250-350 Mt en 2022 (inventaire CITEPA, énergie ≈ 290 Mt) et inférieur à
    l'inventaire des comptes d'émissions (qui ajoute les procédés)."""
    e = M38.emissions_par_vecteur(2022)["total"].sum() / 1000
    inv = M38.emissions_inventaire(2022, "CO2")
    tot_inv = (inv["TOTAL"] + inv["HH"]) / 1000
    assert 250 < e < 350
    assert e < tot_inv < e * 1.25


def test_emissions_par_branche_coherentes_avec_inventaire():
    """Les grandes branches de combustion sont à ±40 % de l'inventaire (procédés exclus) ; ménages à ±10 %."""
    e = M38.emissions_par_vecteur(2022)["total"]
    inv = M38.emissions_inventaire(2022, "CO2")
    assert abs(e["HH"] / inv["HH"] - 1) < 0.10
    for b in ("CPA_H49", "CPA_H50", "CPA_H51", "CPA_D"):
        assert 0.6 < e[b] / inv[b] < 1.4, b
    # procédés : ciment et sidérurgie ont plus d'émissions dans l'inventaire que dans la combustion
    for b in ("CPA_C23", "CPA_C24"):
        assert inv[b] > 1.5 * e[b]


def test_facteurs_emission_bornes():
    for k, f in M38.FACTEURS_CO2.items():
        assert 40 <= f <= 270, k


def test_dependance_energetique():
    d = M38.dependance_energetique(2023)
    assert 35 < d["dependance_eurostat_pct"] < 55            # SDES/Eurostat : ≈ 45 %
    assert d["dependance_uranium_importe_pct"] > d["dependance_eurostat_pct"]
    assert d["dependance_fossiles_pct"] > 95
    assert d["solde_electricite_ktep"] < 0                   # exportatrice nette en 2023


def test_hhi_bornes_et_cas_limites():
    assert M38.hhi(pd.Series([1.0])) == pytest.approx(10000)
    assert M38.hhi(pd.Series([1.0] * 4)) == pytest.approx(2500)
    assert np.isnan(M38.hhi(pd.Series([0.0, 0.0])))
    f = M38.fournisseurs_energie(2023)
    assert ((f.hhi_pays > 0) & (f.hhi_pays <= 10000)).all()
    assert f.loc["petrole_brut", "part_hors_ue_pct"] > 90


def test_mix_electrique():
    m = M38.mix_electrique(2023)
    assert 55 < m["nucleaire"] < 75
    assert abs(m.sum() - 100) < 3


def test_intensites_signes():
    i = M38.intensites(2022, "ER_USE")
    assert i.loc["CPA_C23", "total_hors_nucleaire"] > i.loc["CPA_J62_63", "total_hors_nucleaire"] * 10
    assert (i["total_hors_nucleaire"].dropna() >= 0).all()


def test_assiette_carbone_perimetres():
    a, h = M38.assiette_carbone(2022, "tout"), M38.assiette_carbone(2022, "hors_ets")
    assert 200_000 < a["total_kt"] < 300_000
    assert h["total_kt"] < a["total_kt"]
    with pytest.raises(ValueError):
        M38.assiette_carbone(2022, "inconnu")


def test_reponse_emissions_signe_et_limites():
    r0 = M38.reponse_emissions_prix(0)
    assert abs(r0["variation_totale_pct"]) < 1e-12
    r = M38.reponse_emissions_prix(50)
    assert -15 < r["variation_totale_pct"] < 0
    assert M38.reponse_emissions_prix(100)["variation_totale_pct"] < r["variation_totale_pct"]
    assert M38.reponse_emissions_prix(50, horizon="court_terme")["variation_totale_pct"] > r["variation_totale_pct"]


def test_couts_energie_tes():
    import m39_industrie as M39
    c = M38.couts_energie_tes(M39.table_es())
    # hausse de 10 % des prix des énergies importées : effet sur les prix compris entre 0 et 10 %
    assert (c["prix_si_import_energie_+10pct"] >= -1e-12).all() and (c["prix_si_import_energie_+10pct"] < 0.10).all()
    assert c.loc["CPA_C19", "prix_si_import_energie_+10pct"] > c.loc["CPA_J62_63", "prix_si_import_energie_+10pct"]
