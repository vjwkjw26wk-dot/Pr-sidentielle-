"""Chantier D — tests du module satellite industrie (M39) : Leontief, FIGARO, Comext, interface avec le cœur.
Les tests marqués `lent` simulent la configuration p8 (environnement en cache : ≈ 1 min ; sinon calage ≈ 4 min)."""
import copy
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R / "tests")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

import m39_industrie as M39  # noqa: E402


@pytest.fixture(scope="module")
def T():
    return M39.table_es()


def test_contenu_importe_identites(T):
    c = M39.contenu_importe(T)
    assert (c["total"] >= c["direct"] - 1e-12).all()          # l'indirect est positif
    assert (c["total"] < 1).all() and (c["direct"] >= 0).all()
    assert c.loc["CPA_C19", "total"] > 0.5                    # raffinage : brut importé


def test_hors_ue_inferieur_au_total(T):
    h = M39.contenu_importe_hors_ue(T)
    assert (h["total_hors_ue"] <= h["total"] + 1e-12).all()
    assert (h["direct_hors_ue"] >= 0).all()
    p = M39.parts_hors_ue()
    q = p.part_hors_ue.dropna()                                # CPA_U : aucune importation
    assert ((q >= 0) & (q <= 1)).all() and len(q) >= 60
    assert p.loc["CPA_B", "part_hors_ue"] > 0.9               # énergie fossile
    pp = p.dropna(subset=["hhi_borne_basse"])
    assert (pp.hhi_borne_basse <= pp.hhi_borne_haute + 1e-9).all()


def test_figaro_coherent_avec_tes_en_total(T):
    c = M39.controle_figaro(T)
    assert abs(c.figaro.sum() / c.tes_m5.sum() - 1) < 0.15


def test_coefficients_hors_ue_bornes(T):
    h = M39.coefficients_hors_ue(T)
    assert ((h.values >= 0) & (h.values <= 1)).all()


def test_concentration_strategiques():
    c = M39.concentration_strategiques(2024)
    assert ((c.hhi_pays > 0) & (c.hhi_pays <= 10000)).dropna().all()
    assert c.loc["2709", "part_hors_ue_pct"] > 95             # pétrole brut
    assert c.loc["2711", "importations_MEUR"] > 5000          # gaz : plusieurs dizaines de Md€


def test_part_gaz_dans_B():
    s = M39.part_gaz_dans_B()
    assert 0.1 < s < 0.6


# ------------------------------------------------------------------------------------- interface (sans simulation)
class _Ex:
    """Exogènes minimales pour tester la traduction sans le cœur."""
    def __init__(self):
        idx = list(range(2022, 2048))
        self.prix_import = pd.DataFrame({p: 1.0 for p in M39.table_es().actifs}, index=idx)
        self.calage, self.marges_branche, self.reindustrialisation, self.phi_impose = None, None, None, None
        self.mesure_menages = None


class _Mod:
    B = 2022
    theta = 0.5

    class macro:
        pib_cp = pd.Series({2022: 2.65e6, 2025: 2.99e6})
        pib = pd.Series({2022: 2.4e6})


def _ref():
    idx = list(range(2023, 2048))
    g = pd.Series([1.01 ** (t - 2022) for t in idx], index=idx)
    return pd.DataFrame({"pib": 2.4e6 * g, "pib_nominal": 2.65e6 * g * 1.02 ** (np.array(idx) - 2022), "pc": 1.2 * 1.02 ** (np.array(idx) - 2022),
                         "phi": 1.0}, index=idx)


def test_traduction_gaz_signe_et_date():
    ex = _Ex()
    j = M39.traduire(M39.Politique("prix_gaz_import", {"hausse": 0.5}, 2027), _Mod, ex, _ref())
    assert ex.prix_import.loc[2026, "CPA_B"] == 1.0
    assert ex.prix_import.loc[2027, "CPA_B"] == pytest.approx(1 + j["hausse_pm_B"])
    assert 0 < j["hausse_pm_B"] < 0.5
    assert (ex.prix_import.drop(columns="CPA_B") == 1.0).all().all()       # électricité : transmission nulle au central
    ex0 = _Ex()
    M39.traduire(M39.Politique("prix_gaz_import", {"hausse": 0.0}, 2027), _Mod, ex0, _ref())
    assert (ex0.prix_import == 1.0).all().all()                              # cas limite : choc nul


def test_traduction_carbone_recette_egale_cout_ex_ante():
    """Identité de la traduction en amont : coût supplémentaire des importations (aux prix de 2022) = τ × assiette."""
    ex = _Ex()
    j = M39.traduire(M39.Politique("prix_carbone", {"euros_tonne": 50}, 2027), _Mod, ex, _ref())
    T = M39.table_es()
    cout = j["hausse_pm_B"] * T.m["CPA_B"] + j["hausse_pm_C19"] * T.m["CPA_C19"]
    assert cout == pytest.approx(50 / M39.INDICE_PM_REFERENCE[2025] * j["assiette_kt"] / 1e3, rel=1e-9)
    rec = j["recettes_pt_pib"]
    assert all(v > 0 for v in rec.values())
    assert rec[2027] < rec[2030]                              # montée avec la répercussion θ
    assert 0.2 < rec[2040] < 0.8                              # ≈ 0,4 point de PIB
    ex2 = _Ex()
    j2 = M39.traduire(M39.Politique("prix_carbone", {"euros_tonne": 100}, 2027), _Mod, ex2, _ref())
    assert j2["hausse_pm_B"] == pytest.approx(2 * j["hausse_pm_B"])          # linéarité


def test_traduction_relocalisation_et_douane():
    ex = _Ex()
    ref = _ref()

    class Mod(_Mod):
        import m7_series as S
        hist = {b: type("h", (), {"k": {2022: 3.0}, "q": {2022: 1.0}})() for b in S.BRANCHES}
    j = M39.traduire(M39.Politique("relocalisation", {"produits": {"CPA_C21": 0.2}, "subvention": 0.3}, 2027), Mod, ex, ref)
    assert ex.reindustrialisation["produits"]["CPA_C21"] == pytest.approx(0.8)
    assert ex.phi_impose is ref["phi"]
    assert j["capital_ex_ante_MEUR_2022"] == pytest.approx(3.0 * j["va_substituee_MEUR_2022"])
    assert all(v > 0 for v in ex.calage["depenses"].values())
    ex = _Ex()
    j = M39.traduire(M39.Politique("droits_douane", {"taux": 0.1, "produits": ["CPA_C26"]}, 2027), _Mod, ex, ref)
    h = M39.parts_hors_ue().loc["CPA_C26", "part_hors_ue"]
    assert ex.prix_import.loc[2030, "CPA_C26"] == pytest.approx(1 + 0.1 * h)
    assert ex.prix_import.loc[2030, "CPA_C27"] == 1.0


def test_choc_approvisionnement_temporaire():
    ex = _Ex()
    j = M39.traduire(M39.Politique("choc_approvisionnement", {"produit": "CPA_C26", "part_perdue": 0.2, "duree": 2}, 2027), _Mod, ex)
    assert ex.prix_import.loc[2027, "CPA_C26"] > 1 and ex.prix_import.loc[2028, "CPA_C26"] > 1
    assert ex.prix_import.loc[2029, "CPA_C26"] == 1.0


def test_politique_inconnue():
    with pytest.raises(ValueError):
        M39.traduire(M39.Politique("inconnue"), _Mod, _Ex())


# ------------------------------------------------------------------------------------- intégration avec le cœur (p8)
@pytest.fixture(scope="module")
def env8():
    import m23_regimes as G
    env = G.Environnement.charger("p8", "part_constante")
    reg = G.regime_lot1("R2")
    return env, reg, G.simuler(env, reg)


@pytest.mark.lent
def test_non_regression_exogenes_inchangees(env8):
    """La traduction travaille sur une copie : les exogènes de l'environnement et la référence ne changent pas."""
    import m23_regimes as G
    env, reg, ref = env8
    avant = copy.deepcopy(env.R["exogenes"].prix_import)
    M39.simuler_politique(env, M39.Politique("prix_gaz_import", {"hausse": 0.5}), reg, ref, horizons=(2028,))
    assert env.R["exogenes"].prix_import.equals(avant)
    ref2 = G.simuler(env, reg)["trajectoire"]
    pd.testing.assert_frame_equal(ref["trajectoire"].select_dtypes("number"), ref2.select_dtypes("number"), rtol=1e-12)


@pytest.mark.lent
def test_choc_nul_reproduit_la_reference(env8):
    env, reg, ref = env8
    r = M39.simuler_politique(env, M39.Politique("prix_gaz_import", {"hausse": 0.0}), reg, ref, horizons=(2028, 2036))
    assert r["ecarts"].abs().max().max() < 1e-8


@pytest.mark.lent
def test_signes_des_chocs(env8):
    env, reg, ref = env8
    g = M39.simuler_politique(env, M39.Politique("prix_gaz_import", {"hausse": 0.5}), reg, ref, horizons=(2030,))["ecarts"].loc[2030]
    assert g.pib_pct < 0 and g.pc_pct > 0 and g.emploi_milliers < 0 and g.co2_combustion_pct < 0
    c = M39.simuler_politique(env, M39.Politique("prix_carbone", {"euros_tonne": 50}), reg, ref, horizons=(2030,))["ecarts"].loc[2030]
    assert c.pc_pct > 0 and c.recettes_pct > 0 and c.pib_pct < 0
    r = M39.simuler_politique(env, M39.Politique("relocalisation", {"produits": {"CPA_C21": 0.2}, "delai": 3}), reg, ref,
                              horizons=(2032,))["ecarts"].loc[2032]
    assert r.emploi_industrie_milliers > 0 and r.fbcf_pct > 0
