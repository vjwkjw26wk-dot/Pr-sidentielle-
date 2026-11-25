"""Phase 8 (audit v1.1, novembre 2026) : campagne recalculée après corrections, par candidat.

Usage : python3 phase8/campagne_v11.py <candidat> [--sans-mesures]

Mêmes conventions que phase7/campagne.py (environnement P4 « part constante », régime R2 figé, taux exogènes, variante
européenne « conforme »), avec les traductions corrigées de la version 1.1 (simulateur/executer.py : AUDIT) :
  A_v10          lecture A avec les traductions de la version 1.0 (contrôle de non-régression : reproduit phase7) ;
  A              lecture A, version 1.1, centrale ;
  A:<variante>   fourchettes : traductions défavorable / favorable, taux longs, régimes de bouclage, BCE + prime ;
  B, B:<compo>   lecture B (objectifs annoncés) et sensibilité à la composition de l'effort ;
  mesure:<id>    mesures isolées (version 1.1, centrale).
Sorties : phase8/resultats/<candidat>.pkl (écarts annuels de toutes les simulations, trajectoires complètes de la
référence et des lectures A et B, distribution statique) et <candidat>_synthese.csv (5, 10, 20 ans).
"""
import copy, json, pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "rapport")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m27_corpus as C
from simulateur import executer as X

sys.path.insert(0, str(R / "phase7"))
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
HORIZONS = {5: 2031, 10: 2036, 20: 2046}
cand = sys.argv[1]
sans_mesures = "--sans-mesures" in sys.argv
t0 = time.time()
log = lambda *a: print(f"[{cand} {time.time() - t0:6.0f} s]", *a, flush=True)  # noqa: E731

AUDIT_V10 = {"hors_apu_v11": False, "recettes_v11": False, "heures_remunerees": False, "requalification": 0.0, "niveau_m13": "centrale",
             "niveau_hors_apu": "centrale", "niveau_heures": "centrale", "niveau_recettes": "centrale"}
AUDIT_CENTRAL = {"hors_apu_v11": True, "recettes_v11": True, "heures_remunerees": True, "requalification": 0.0, "niveau_m13": "centrale",
                 "niveau_hors_apu": "centrale", "niveau_heures": "centrale", "niveau_recettes": "centrale"}
# « défavorable » / « favorable » au sens de l'activité et du solde public du programme (érosion forte = défavorable)
AUDIT_DEFAV = {**AUDIT_CENTRAL, "niveau_hors_apu": "basse", "niveau_heures": "basse", "niveau_recettes": "haute",
               "niveau_m13": "haute"}
AUDIT_FAV = {**AUDIT_CENTRAL, "niveau_hors_apu": "haute", "niveau_heures": "haute", "niveau_recettes": "basse",
             "niveau_m13": "basse"}


def _pa(tr):
    if "population_active" not in tr.columns:
        tr["population_active"] = tr.emploi / (1 - tr.chomage / 100)
    return tr


def indicateurs(e) -> pd.DataFrame:
    a, b = _pa(e["variante"]["trajectoire"]), _pa(e["reference"]["trajectoire"])
    lg = lambda x, y: 100 * np.log(x / y)  # noqa: E731
    return pd.DataFrame({
        "PIB (%)": lg(a.pib, b.pib), "PIB potentiel (%)": lg(a.pib_potentiel, b.pib_potentiel),
        "emploi (milliers)": a.emploi - b.emploi, "population active (milliers)": a.population_active - b.population_active,
        "chômage (pt)": a.chomage - b.chomage, "salaire réel (%)": lg(a.salaire / a.pc, b.salaire / b.pc),
        "prix (%)": lg(a.pc, b.pc), "pouvoir d'achat (%)": lg(a.rdb / a.pc, b.rdb / b.pc),
        "consommation (%)": lg(a.c, b.c), "taux d'épargne (pt)": a.taux_epargne - b.taux_epargne,
        "investissement (%)": lg(a.fbcf, b.fbcf), "taux de marge (pt)": a.taux_marge - b.taux_marge,
        "exportations (%)": lg(a.x, b.x), "importations (%)": lg(a.m, b.m),
        "solde (pt PIB)": a.solde_pib - b.solde_pib, "solde primaire (pt PIB)": a.solde_primaire_pib - b.solde_primaire_pib,
        "dette (pt PIB)": a.dette_pib - b.dette_pib,
        "intérêts (pt PIB)": 100 * (a.interets / a.pib_nominal - b.interets / b.pib_nominal),
        "recettes (pt PIB)": 100 * (a.recettes / a.pib_nominal - b.recettes / b.pib_nominal),
        "dépenses (pt PIB)": 100 * (a.depenses / a.pib_nominal - b.depenses / b.pib_nominal),
        "effort règle (pt PIB)": a.impose_effort - b.impose_effort,
        "effort objectif (pt PIB)": a.impose_effort_objectif - b.impose_effort_objectif,
        "niveau solde (% PIB)": a.solde_pib, "niveau dette (% PIB)": a.dette_pib, "niveau chômage (%)": a.chomage,
    })


COLS_TRAJ = ["pib", "pib_potentiel", "pib_nominal", "pc", "emploi", "population_active", "chomage", "salaire", "rdb", "c",
             "fbcf", "x", "m", "solde_pib", "solde_primaire_pib", "dette_pib", "interets", "recettes", "depenses",
             "taux_epargne", "taux_marge", "ecart_production", "impose_effort", "impose_effort_objectif"]


def trajectoire(tr):
    tr = _pa(tr)
    return tr[[c for c in COLS_TRAJ if c in tr.columns]].copy()


# Microsimulation des ménages (OpenFisca, M10) : aucune mesure microsimulée n'est modifiée par la version 1.1. Les
# montants statiques (impôt, prestations, ajustement de consommation par décile) et la distribution sont repris de la
# campagne 1.0 (phase7/resultats/<candidat>.pkl), comme le fait M25 pour les stratégies S1-S5 ; seule la réaction des
# hauts patrimoines (M13 : PFU, ISF) est recalculée quand le niveau de comportement change (fourchettes).
OLD = pickle.load(open(R / "phase7" / "resultats" / f"{cand}.pkl", "rb"))["traductions"]


def _statique(cle, audit):
    o = OLD.get(cle) or {}
    mm = o.get("mesure_menages")
    if not mm:
        return None
    imp = float(mm.get("impots", 0.0))
    niv = audit.get("niveau_m13", "centrale")
    for k in ("pfu", "isf"):
        c = (o.get("comportements") or {}).get(k)
        if c and niv != "centrale":
            imp += c[f"net_{niv}_M€"] - c["net_centrale_M€"]
    return {"impot_revenu_M€": imp, "prestations_versees_M€": float(mm.get("prestations", 0.0)),
            "ajustement_conso_M€": float(mm.get("conso", 0.0))}


def traduire(liste, nom, audit, cle="A"):
    X.AUDIT.update(audit)
    try:
        tr = P.traduire([x[:3] for x in liste], env_h, nom, microsimulation="reprise", statique=_statique(cle, audit))
    finally:
        X.AUDIT.update(AUDIT_CENTRAL)
    for k in ("distribution", "inegalites", "groupes"):
        tr[k] = (OLD.get(cle) or {}).get(k)
    return tr


env_h = G.Environnement.charger("p4", "historique")
env = G.Environnement.charger("p4", "part_constante")
REG = G.regime("R2")
VOAT = {"oat_382": G.variante_oat(), "oat_conv400": G.variante_oat(cible=4.0, debut=2027, fin_convergence=2036)}
res, traj, trads, meta = {}, {}, {}, {"audit": {"central": AUDIT_CENTRAL, "defavorable": AUDIT_DEFAV,
                                                "favorable": AUDIT_FAV}}

liste, hors = C.mesures(cand, env.reference, "conforme")
meta["mesures"] = [[a, (v if not isinstance(v, dict) else json.dumps(v)), d, i] for a, v, d, i in liste]
meta["hors_modele"] = hors

refs = {"oat_489": G.simuler(env, REG)}
for k, f in VOAT.items():
    refs[k] = G.simuler(env, REG, variante_env=f)
for k, r in refs.items():
    traj[f"reference:{k}"] = trajectoire(r["trajectoire"])
log("références")


def evaluer(prog, nom, reg=REG, ref=None, variante_env=None, objectif=None, garder=False):
    e = G.evaluer(env, reg, prog, ref=ref, variante_env=variante_env, objectif=objectif)
    res[nom] = indicateurs(e)
    if garder:
        traj[nom] = trajectoire(e["variante"]["trajectoire"])
    return e


# --- traductions
for k, aud in (("v10", AUDIT_V10), ("central", AUDIT_CENTRAL), ("defavorable", AUDIT_DEFAV), ("favorable", AUDIT_FAV)):
    trads[k] = traduire(liste, f"{cand}_{k}", aud)
log("traductions")
progs = {k: P.programme(v) for k, v in trads.items()}

evaluer(progs["v10"], "A_v10", ref=refs["oat_489"], garder=True)
evaluer(progs["central"], "A", ref=refs["oat_489"], garder=True)
for k, f in VOAT.items():
    evaluer(progs["central"], f"A:{k}", ref=refs[k], variante_env=f, garder=True)
evaluer(progs["defavorable"], "A:traduction_defavorable", ref=refs["oat_489"])
evaluer(progs["favorable"], "A:traduction_favorable", ref=refs["oat_489"])
for nom in ("R2, fermeture lente", "R2, fermeture rapide", "R2, ancrage faible", "R2, ancrage fort", "R2 + BCE et prime",
            "sans règle budgétaire (R0)"):
    kk = dict(G.REGIMES_ROBUSTESSE[nom]); code = kk.pop("code")
    evaluer(progs["central"], f"A:regime:{nom}", reg=G.regime(code, **kk))
if cand == "melenchon":
    for rq in (0.5, 1.0):
        tr = traduire(liste, f"{cand}_requalif{int(rq * 100)}", {**AUDIT_CENTRAL, "requalification": rq})
        evaluer(P.programme(tr), f"A:requalification_{int(rq * 100)}", ref=refs["oat_489"])
    for niv in ("basse", "haute"):
        tr = traduire(liste, f"{cand}_horsapu_{niv}", {**AUDIT_CENTRAL, "niveau_hors_apu": niv})
        evaluer(P.programme(tr), f"A:hors_apu_{niv}", ref=refs["oat_489"])
    ls0 = [x for x in liste if x[0] != "investissement_hors_apu"]
    evaluer(P.programme(traduire(ls0, f"{cand}_sans_L33", AUDIT_CENTRAL)), "A:sans_hors_apu", ref=refs["oat_489"])
log("lecture A et fourchettes")

# --- lecture B : objectifs budgétaires annoncés
ob = C.OBJECTIFS[cand]


def objectif_pour(prog, ref, variante_env=None, parts=None):
    a = G.simuler(env, REG, prog, effort_impose=ref["effort"], variante_env=variante_env)["trajectoire"]
    if ob["cibles"] == "stabilisation:2032":
        gnom = float(np.mean([np.log(a.pib_nominal[t] / a.pib_nominal[t - 1]) for t in range(2028, 2033)]))
        cibles = {2027: float(a.solde_pib[2027]), 2032: -float(a.dette_pib[2031]) * gnom / (1 + gnom)}
    else:
        cibles = {2027: float(a.solde_pib[2027]), **ob["cibles"]}
    return G.ObjectifBudgetaire(cibles=cibles, parts=parts or ob["parts"], debut=2028, nom=f"{cand}_B")


for k, prog in (("B_v10", progs["v10"]), ("B", progs["central"])):
    obj = objectif_pour(prog, refs["oat_489"])
    meta[f"objectif_{k}"] = {"cibles": obj.cibles, "parts": obj.parts}
    e = evaluer(prog, k, ref=refs["oat_489"], objectif=obj, garder=True)
    meta[f"{k}_ecart_cible"] = e["variante"].get("ecart_cible")
obj = objectif_pour(progs["central"], refs["oat_conv400"], VOAT["oat_conv400"])
evaluer(progs["central"], "B:oat_conv400", ref=refs["oat_conv400"], variante_env=VOAT["oat_conv400"], objectif=obj,
        garder=True)
for ins in G.INSTRUMENTS:
    obj = objectif_pour(progs["central"], refs["oat_489"], parts={ins: 1.0})
    evaluer(progs["central"], f"B:composition:{ins}", ref=refs["oat_489"], objectif=obj)
log("lecture B")

if not sans_mesures:
    for mid in sorted({x[3] for x in liste}):
        sous = [x for x in liste if x[3] == mid]
        try:
            tr = traduire(sous, f"{cand}_{mid}", AUDIT_CENTRAL, cle=mid)
            evaluer(P.programme(tr), f"mesure:{mid}", ref=refs["oat_489"])
            trads[f"mesure:{mid}"] = tr
        except Exception as ex_:                   # consigné, jamais remplacé par une valeur
            meta.setdefault("echecs", {})[mid] = f"{type(ex_).__name__}: {ex_}"
        log("mesure", mid)

GARDE = ("distribution", "inegalites", "groupes", "statique", "comportements", "regle_age")
pickle.dump({"resultats": res, "trajectoires": traj, "meta": meta,
             "traductions": {k: {kk: vv for kk, vv in v.items() if kk in GARDE} for k, v in trads.items()}},
            open(OUT / f"{cand}.pkl", "wb"))
syn = pd.concat({k: v.loc[list(HORIZONS.values())].rename(index={y: h for h, y in HORIZONS.items()})
                 for k, v in res.items()}, names=["simulation", "horizon"])
syn.to_csv(OUT / f"{cand}_synthese.csv")
log("terminé")
