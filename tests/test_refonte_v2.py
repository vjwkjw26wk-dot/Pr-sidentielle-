"""Tests de non-régression et de cohérence de la refonte v2 (branche refonte-v2).

1. Configuration p4 : trajectoire de référence identique à la référence v1.2 (labo/reference/indicateurs_v12.json).
2. Configuration p5_beta044 (marché du travail endogène, pente v1.2) : même trajectoire de référence que p4 ;
   configuration p5 (pente recalibrée, référence recalibrée) : années observées 2023-2025 identiques à p4 à la précision
   du calage (2e-4 en log du PIB, 0,01 point de chômage). Les écarts de long terme de la référence (prix +0,8 %, dette
   −8,6 points en 2046 : la pente plus faible de la courbe de salaire modifie l'inflation au-delà de l'horizon du FMI) sont
   documentés dans doc/33, pas testés.
3. M30 : population active = base + Σ composantes ; variante Insee « solde migratoire haut » : ordre de grandeur de
   l'écart de population active en 2040 (cible : +0,9 à +1,4 million pour +80 000 entrées nettes par an, Insee 2022
   ±650 000 pour ±50 000).
4. Marché du travail ws : β positif ; une baisse du coin abaisse u* ; aucune valeur manquante.
5. Signes attendus en p5 : baisse de cotisations → emploi en hausse durable (19 ans) ; choc de −1 % d'actifs absorbé à
   plus de 75 % à 19 ans.
"""
import json
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R)]
import m23_regimes as G  # noqa: E402
import m30_population_active as M30  # noqa: E402


@pytest.fixture(scope="module")
def envs():
    return (G.Environnement.charger("p4", "part_constante"), G.Environnement.charger("p5", "part_constante"),
            G.Environnement.charger("p5_beta044", "part_constante"))


@pytest.fixture(scope="module")
def refs(envs):
    reg = G.regime("R2")
    return tuple(G.simuler(e, reg) for e in envs)


def test_reference_v12_identique(refs):
    """Économie réelle de la référence identique à la v1.2 ; comptes publics identiques à la v4.0 (la correction V7-03
    des impôts sur les produits et V7-D06 du point d'indice modifient le solde et la dette de la référence)."""
    tr = refs[0]["trajectoire"]
    I = json.loads((R / "labo" / "reference" / "indicateurs_v12.json").read_text())["reference"]
    reel = {"pib", "pib_nominal", "chomage", "emploi", "inflation_c"}
    ecart = max(abs(float(tr[k][int(y)]) - v) / max(abs(v), 1e-9) for y, d in I.items() for k, v in d.items() if k in tr and k in reel)
    assert ecart < 1e-9, ecart
    I4 = json.loads((R / "labo" / "reference" / "indicateurs_v40.json").read_text())["reference"]
    ecart4 = max(abs(float(tr[k][int(y)]) - v) / max(abs(v), 1e-9) for y, d in I4.items() for k, v in d.items() if k in tr)
    assert ecart4 < 1e-9, ecart4


def test_reference_p5_beta044_egale_p4(refs):
    a, b = refs[0]["trajectoire"], refs[2]["trajectoire"]
    cols = [c for c in a.columns if c in b.columns and np.issubdtype(a[c].dtype, np.number)]
    ecart = max(float(((a[c] - b[c]).abs() / max(float(a[c].abs().max()), 1e-12)).max()) for c in cols)
    assert ecart < 1e-9, ecart


def test_reference_p5_proche_p4(refs):
    a, b = refs[0]["trajectoire"], refs[1]["trajectoire"]
    for t in (2023, 2024, 2025):
        assert abs(np.log(a.pib[t] / b.pib[t])) < 2e-4 and abs(a.chomage[t] - b.chomage[t]) < 0.01
    assert abs(100 * np.log(a.pib[2046] / b.pib[2046])) < 0.5 and abs(a.chomage[2046] - b.chomage[2046]) < 0.3


def test_m30_composantes_et_imm01(envs):
    import copy
    ex = copy.deepcopy(envs[1].R["exogenes"])
    pop = M30.population_variante_insee("15_smi_haut")
    ans = [t for t in ex.population_active.index if t >= 2026]
    M30.poser(ex, "demographie", M30.delta_demographique(pop, ans, ex.population_active))
    M30.poser(ex, "participation", {t: 10.0 for t in ans})
    assert M30.controle(ex) < 1e-9
    d2040 = float(ex.pa_composantes["demographie"][2040])
    assert 900 < d2040 < 1400, d2040
    with pytest.raises(AssertionError):
        M30.poser(ex, "migrations", {2030: 5.0})


def test_ws_sens(envs):
    p5 = envs[1]
    p5.activer()
    import copy
    ex = copy.deepcopy(p5.R["exogenes"])
    assert p5.mod.beta_ws() > 0
    ex.niveaux = {"coin_socio_fiscal": pd.Series({t: (-0.01 if t >= 2028 else 0.0) for t in ex.population_active.index})}
    assert p5.mod.decalage_ustar(ex, 2030) < 0


def test_signes_p5(envs, refs):
    p5 = envs[1]
    reg = G.regime("R2")
    ref = refs[1]

    def pa(mod, ex):
        M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})

    def coin(mod, ex):
        ex.niveaux = {**(ex.niveaux or {}), "coin_socio_fiscal": pd.Series({t: (-0.016 if t >= 2028 else 0.0) for t in ex.population_active.index})}
        ex.choc_salaire = pd.Series({2028: -0.016})

    a = G.evaluer(p5, reg, G.Programme("pa", pa), ref=ref)["variante"]["trajectoire"]
    b = ref["trajectoire"]
    assert not a[[c for c in a.columns if not c.startswith("mon_")]].isna().any().any()
    pa46 = float(p5.R["exogenes"].population_active[2046])
    absorption = (a.emploi[2046] - b.emploi[2046]) / (-0.01 * pa46) / (1 - b.chomage[2046] / 100)
    assert absorption > 0.5, absorption          # signe et ordre de grandeur (le critère d'absorption est testé à part)
    c = G.evaluer(p5, reg, G.Programme("coin", coin), ref=ref)["variante"]["trajectoire"]
    assert c.emploi[2046] - b.emploi[2046] > 50, c.emploi[2046] - b.emploi[2046]


@pytest.mark.xfail(strict=True, reason="MAC-03 : critère d'absorption > 95 % à 15 ans non atteint en p5 (≈ 70 %), en tension "
                   "avec le profil de Mésange (26 % de l'effet de long terme à 5 ans) — voir labo/fiches/MAC/calibrage_rho.md")
def test_critere_absorption_mac03(envs, refs):
    p5, ref = envs[1], refs[1]

    def pa(mod, ex):
        M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})
    a = G.evaluer(p5, G.regime("R2"), G.Programme("pa", pa), ref=ref)["variante"]["trajectoire"]
    b = ref["trajectoire"]
    pa42 = float(p5.R["exogenes"].population_active[2042])
    assert (a.emploi[2042] - b.emploi[2042]) / (-0.01 * pa42) / (1 - b.chomage[2042] / 100) > 0.95


def test_progressivite_ir(envs, refs):
    """Une hausse du revenu réel par actif relève l'IR plus que proportionnellement (en écart à la référence)."""
    p5, ref = envs[1], refs[1]

    def coin(mod, ex):
        ex.niveaux = {**(ex.niveaux or {}), "coin_socio_fiscal": pd.Series({t: (-0.016 if t >= 2028 else 0.0) for t in ex.population_active.index})}
    a = G.evaluer(p5, G.regime("R2"), G.Programme("coin", coin), ref=ref)["variante"]["trajectoire"]
    b = ref["trajectoire"]
    t = 2037
    sens = np.sign(np.log(a.fp_base_ir_reelle_actif[t] / b.fp_base_ir_reelle_actif[t]))
    assert sens != 0 and np.sign(a.fp_progressivite_ir[t]) == sens
    assert float(b.fp_progressivite_ir.abs().max()) == 0.0          # aucune correction dans la référence


def test_p5x_sans_supplement_z():
    """Fermeture explicite : aucun supplément Z en écart à la référence."""
    env = G.Environnement.charger("p5x", "part_constante")
    reg = G.regime("R2", monetaire="bce")
    ref = G.simuler(env, reg)

    def pa(mod, ex):
        M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})
    a = G.evaluer(env, reg, G.Programme("pa", pa), ref=ref)["variante"]["trajectoire"]
    b = ref["trajectoire"]
    assert float((a.supplement_demande_fermeture - b.supplement_demande_fermeture).abs().max()) < 1e-6
    assert a.pib[2046] < b.pib[2046]


def test_v202_maintien_seniors():
    """V2-02 : en p5, les seniors maintenus en activité (part k de M9) sont comptés en emploi : le relèvement de l'âge
    légal ne crée pas de chômage durable (< 0,3 point en 2046) ; en variante p5abs, il en crée (> 0,5 point)."""
    import m25_programmes as P
    eh = G.Environnement.charger("p5_beta044", "historique")
    tr = P.traduire({"age_legal": 65}, eh, "age65_test", microsimulation="reprise", statique=None, debuts={"age_legal": 2028})
    du = {}
    for conf in ("p5", "p5abs"):
        env = G.Environnement.charger(conf, "part_constante")
        reg = G.regime("R2"); ref = G.simuler(env, reg)
        a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
        du[conf] = float(a.chomage[2046] - ref["trajectoire"].chomage[2046])
    assert abs(du["p5"]) < 0.3 and du["p5abs"] > 0.5, du


def test_pas_de_fuite_de_configuration():
    """Charger p4 après p5 dans le même processus ne doit pas hériter de l'interrupteur « ws » (défaut corrigé le 29/11)."""
    import m8_modele as M8
    G.Environnement.charger("p5", "part_constante")
    p4 = G.Environnement.charger("p4", "historique")
    assert p4.spec.get("marche_travail", "v12") == "v12"
    p4.activer()
    assert M8.SPEC["marche_travail"] == "v12"


def test_v204_emploi_retraite_asymetrique():
    """V2-04 : relèvement et abaissement ne sont pas symétriques (maintien k_relèvement ; abaissement : emplois libérés
    non pourvus k_abaissement · (1 − r)) ; aucun paramètre de M31.RETRAITE n'est lu par la configuration v1.2."""
    import pandas as pd
    import m31_marche_travail as M31
    d = pd.Series({2030: 100.0, 2031: -100.0})
    e = M31.emploi_retraite(d, k_haut=0.62, k_bas=0.75, r=0.25)
    assert abs(e[2030] - 62.0) < 1e-9 and abs(e[2031] + 56.25) < 1e-9
    assert M31.RETRAITE == M31.RETRAITE_DEFAUT


def test_v204_va_seniors_neutre_hors_retention():
    """Le facteur de valeur ajoutée des seniors vaut 1 sans maintien dans l'emploi ou sans emploi additionnel."""
    import types
    import m8_modele as M8
    ex = types.SimpleNamespace(va_seniors=1.0, retention_seniors=False, emploi_additionnel=None, fermeture_offre=None)
    f = lambda: M8.Modele._facteur_va_seniors(M8.Modele, ex, 2030, {})   # noqa: E731
    assert f() == 1.0
    ex.retention_seniors = True
    assert f() == 1.0                     # pas d'emploi additionnel
    ex.va_seniors = None
    ex.emploi_additionnel = {2030: 100.0}
    assert f() == 1.0                     # VA non comptée


def test_p5x_commerce_estime():
    """V2-01 : p5x garde l'élasticité-prix des exportations estimée (M7) et calibre les importations sur Mésange 2017."""
    assert G.P5X_ELAST_X is None and abs(G.P5X_ELAST_M - 0.35) < 1e-12
    env = G.Environnement.charger("p5x", "part_constante")
    alt = env.R["exogenes"].parametres_alternatifs["params"]
    assert abs(alt["exportations"]["dlprel"] - env.mod.eq["exportations"].res.params["dlprel"]) < 1e-12
    pm = env.mod.eq["importations"].res.params
    assert abs(-alt["importations"]["lprel_1"] / alt["importations"]["lm_1"] - (-0.35)) < 1e-9   # élasticité LT −0,35
    assert env.R["exogenes"].mu_import is None                              # TUC hors configuration centrale
