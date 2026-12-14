"""Phase G (simulation globale, 14 déc. 2026) — configuration analytique A1 (gelée), distincte du central historique p5.
A1 = pAC1 (architecture C1) + comptabilité à résidu explicite (fermeture_comptable False) + réaction salariale −0,40
(β fixé à sa valeur historique) + ρ 0,20 (référence et programmes) + traductions avec u* révisé central (Z6).
Voir labo/CONFIGURATION_A1.md. Les variantes ne modifient qu'UN élément à la fois (V_*)."""
import sys, pathlib, copy
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z6")]
import numpy as np, pandas as pd
from c_commun import traductions
TRD0 = {p: traductions()[p][0] for p in ("melenchon", "le_pen", "philippe")}     # L8-TRAD : avant tout chargement d'env.
import m23_regimes as G, m25_programmes as P, m8_modele as M8, m27_corpus as C
from z6_commun import reviser
BETA0 = 0.018288146274586883
A1 = {"architecture": "pAC1", "fermeture_comptable": False, "gamma": -0.0040, "rho": 0.20, "ustar": "centrale",
      "fermeture_variantes": None, "lecture": "A", "regime": "R2"}
VARIANTES = {"A1": {}, "V_ustar_bas": {"ustar": "basse"}, "V_ustar_haut": {"ustar": "haute"}, "V_ustar_ancien": {"ustar": "ancien"},
             "V_rho010": {"rho": 0.10}, "V_rho035": {"rho": 0.35}, "V_g066": {"gamma": -0.0066}, "V_g025": {"gamma": -0.0025},
             "V_sansZ": {"rho": 0.0, "fermeture_variantes": "aucune"}, "V_B": {"lecture": "B"},
             "V_refR1": {"regime": "R1"}, "V_refR0": {"regime": "R0"},
             "V_prime0": {"regime": "R2|aucune"}, "V_refactive": {"regime": "R2_sym|centrale|active"}}   # contrôle 2 : référence non pessimiste / sans règle
PROGS = ("melenchon", "le_pen", "philippe")
def conf(nom):
    return {**A1, **VARIANTES[nom]}
def charger(code="R2"):
    """code : "R2", ou "code|prime" ou "code|prime|mode" (contrôle 2 : référence alternative)."""
    x = code.split("|"); prime = x[1] if len(x) > 1 else "centrale"; kw = {"mode": x[2]} if len(x) > 2 else {}
    env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central(x[0], prime, **kw)
    eff = G.simuler(env, reg)["effort"]           # effort de la référence historique du régime (même convention qu'en Z)
    return env, reg, eff
def variante_env(c):
    def v(mod, ex):
        M8.E.PHILLIPS = c["gamma"]; M8.SPEC["beta_ws_fixe"] = BETA0
        ex.fermeture_offre = c["rho"]
        if getattr(ex, "fermeture_ecart", None) is not None:
            ex.fermeture_ecart = c["rho"]
    return v
def appliquer_spec(env, c):
    sauv = dict(env.spec); env.spec["fermeture_comptable"] = c["fermeture_comptable"]
    if c["fermeture_variantes"] is not None:
        env.spec["fermeture_variantes"] = c["fermeture_variantes"]
    return sauv
def traduction(p, c):
    return TRD0[p] if c["ustar"] == "ancien" else reviser(p, c["ustar"], TRD0[p])
def objectif(env, reg, eff, prog, p, v, ref):
    """Lecture B (reprise de phase9/campagne_v12.objectif_pour)."""
    ob = C.OBJECTIFS[p]; a = G.simuler(env, reg, prog, effort_impose=eff, variante_env=v, ref_traj=ref)["trajectoire"]
    if ob["cibles"] == "stabilisation:2032":
        g = float(np.mean([np.log(a.pib_nominal[t] / a.pib_nominal[t - 1]) for t in range(2028, 2033)]))
        cib = {2027: float(a.solde_pib[2027]), 2032: -float(a.dette_pib[2031]) * g / (1 + g)}
    else:
        cib = {2027: float(a.solde_pib[2027]), **ob["cibles"]}
    return G.ObjectifBudgetaire(cibles=cib, parts=ob["parts"], debut=2028, nom=f"{p}_B")
ANNEES = list(range(2026, 2048))
def table_annuelle(x):
    """Indicateurs annuels (niveaux) d'une trajectoire."""
    c = x.c + x.conso_fermeture
    d = pd.DataFrame({"pib_reel": x.pib, "pib_nominal": x.pib_nominal, "croissance_reelle_%": 100 * np.log(x.pib / x.pib.shift(1)),
                      "inflation_conso_%": 100 * np.log(x.pc / x.pc.shift(1)), "emploi_k": x.emploi, "chomage_%": x.chomage,
                      "u_star_%": 100 * (1 - x.emploi_structurel / (x.emploi / (1 - x.chomage / 100))),
                      "salaire_nominal": x.salaire, "salaire_reel": x.salaire / x.pc, "pouvoir_achat_rdb": x.rdb / x.pc,
                      "conso_menages_vol": c, "fbcf_vol": x.fbcf, "taux_epargne_%": x.taux_epargne,
                      "recettes_%pib": 100 * x.recettes / x.pib_nominal, "depenses_%pib": 100 * x.depenses / x.pib_nominal,
                      "interets_%pib": 100 * x.interets / x.pib_nominal, "solde_%pib": x.solde_pib, "solde_primaire_%pib": x.solde_primaire_pib,
                      "dette_%pib": x.dette_pib, "Z_%pib": 100 * x.supplement_demande_fermeture / x.pib,
                      "id_b8g": x._identite_b8g, "id_b9": x._identite_b9})
    return d.loc[ANNEES]
LOG = {"pib_reel", "pib_nominal", "salaire_nominal", "salaire_reel", "pouvoir_achat_rdb", "conso_menages_vol", "fbcf_vol"}
def ecarts(ta, tb):
    out = {}
    for k in ta.columns:
        if k.startswith("id_"):
            continue
        out[k + ("_ecart_%" if k in LOG else ("_ecart_k" if k == "emploi_k" else "_ecart_pt"))] = (
            100 * np.log(ta[k] / tb[k]) if k in LOG else ta[k] - tb[k])
    return pd.DataFrame(out)
