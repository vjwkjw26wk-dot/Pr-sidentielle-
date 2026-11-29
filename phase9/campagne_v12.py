"""Phase 9 (v1.2, 26 novembre 2026) : campagne après l'audit des mécanismes (SMIC segmenté, IR à 14 tranches,
successions, RSA par les effectifs, scénarios d'investissement LFI), par candidat.

Dérivée de phase8/campagne_v11.py (v1.1b). Usage : python3 phase9/campagne_v12.py <candidat>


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
sys.path.insert(0, str(R / "phase8"))
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
P9 = pathlib.Path(__file__).parent / "resultats"
HORIZONS = {5: 2031, 10: 2036, 20: 2046}
cand = sys.argv[1]
sans_mesures = "--sans-mesures" in sys.argv
t0 = time.time()
log = lambda *a: print(f"[{cand} {time.time() - t0:6.0f} s]", *a, flush=True)  # noqa: E731

AUDIT_V10 = {"hors_apu_v11": False, "recettes_v11": False, "heures_remunerees": False, "requalification": 0.0,
             "niveau_m13": "centrale", "niveau_hors_apu": "centrale", "niveau_heures": "centrale",
             "niveau_recettes": "centrale", "smic_v12": False, "rsa_effectifs": False, "erosion_successions": None,
             "niveau_smic": "centrale", "niveau_rsa": "centrale", "elasticite_smic": None, "hors_apu_additionnalite": None,
             "hors_apu_mobilisation": 1.0, "hors_apu_cout_encours": 0.0, "elast_capital_public": None}
AUDIT_V11 = {**AUDIT_V10, "hors_apu_v11": True, "recettes_v11": True, "heures_remunerees": True}
AUDIT_CENTRAL = {**AUDIT_V11, "smic_v12": True, "rsa_effectifs": True}
# « défavorable » / « favorable » au sens de l'activité et du solde du programme
AUDIT_DEFAV = {**AUDIT_CENTRAL, "niveau_hors_apu": "basse", "niveau_heures": "basse", "niveau_recettes": "haute",
               "niveau_m13": "haute", "niveau_smic": "haute", "niveau_rsa": "basse", "erosion_successions": 0.5}
AUDIT_FAV = {**AUDIT_CENTRAL, "niveau_hors_apu": "haute", "niveau_heures": "haute", "niveau_recettes": "basse",
             "niveau_m13": "basse", "niveau_smic": "basse", "niveau_rsa": "haute"}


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


COLS_TRAJ = ["prestations", "cotisations", "mon_oat", "mon_ecart_credit_menages", "fbcf_s11", "pib", "pib_potentiel", "pib_nominal", "pc", "emploi", "population_active", "chomage", "salaire", "rdb", "c",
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


L05 = {}
if cand == "melenchon":
    for v in ("central", "modere", "fort"):
        L05[v] = pickle.load(open(P9 / f"bareme_{v}.pkl", "rb"))


def _statique(cle, audit, liste=None):
    """Montants statiques des mesures microsimulées : campagne 1.0 (PFU, ISF, TVA, RSA en v1.1) + barème IR (v1.2)."""
    o = OLD.get(cle) or {}
    mm = o.get("mesure_menages") or {"impots": 0.0, "prestations": 0.0, "conso": 0.0}
    imp = float(mm.get("impots", 0.0)); pre = float(mm.get("prestations", 0.0)); con = float(mm.get("conso", 0.0))
    niv = audit.get("niveau_m13", "centrale")
    for k in ("pfu", "isf"):
        c = (o.get("comportements") or {}).get(k)
        if c and niv != "centrale":
            imp += c[f"net_{niv}_M€"] - c["net_centrale_M€"]
    for x in (liste or []):
        if x[0] == "bareme_ir_complet":
            b = L05[x[1]["variante"]][niv]["mesure_menages"]
            imp += float(b["impots"]); con += float(b.get("conso", 0.0))
        if x[0] == "rsa" and cle != "A" and "H08" in OLD:            # traduction 1.1 de H08 isolée
            pass
    if cle == "A" and audit.get("rsa_effectifs") and "H08" in OLD:   # v1.2 : H08 ne passe plus par la microsimulation
        h = OLD["H08"]["mesure_menages"]
        pre -= float(h.get("prestations", 0.0)); con -= float(h.get("conso", 0.0)); imp -= float(h.get("impots", 0.0))
    return {"impot_revenu_M€": imp, "prestations_versees_M€": pre, "ajustement_conso_M€": con}


def _legacy(liste):
    """Liste des mesures sous la forme de la version 1.1 : H08 en baisse du montant du RSA, sans barème IR (L05)."""
    out = []
    for x in liste:
        if x[0] == "rsa_effectifs":
            out.append(("rsa", -30.0, x[2], x[3]))
        elif x[0] == "bareme_ir_complet":
            continue
        else:
            out.append(x)
    return out


def traduire(liste, nom, audit, cle="A"):
    if not audit.get("smic_v12") and not audit.get("rsa_effectifs"):
        liste = _legacy(liste)
    X.AUDIT.update(audit)
    try:
        tr = P.traduire([x[:3] for x in liste], env_h, nom, microsimulation="reprise", statique=_statique(cle, audit, liste))
    finally:
        X.AUDIT.update(AUDIT_CENTRAL)
    dist = (OLD.get(cle) or {}).get("distribution")
    if cle == "A" and audit.get("rsa_effectifs") and "H08" in OLD:
        dist = None                                   # Horizons : plus de mesure microsimulée (H08 par les effectifs)
    if dist is not None and any(x[0] == "bareme_ir_complet" for x in liste):
        b = {d["decile"]: d for d in L05[[x for x in liste if x[0] == "bareme_ir_complet"][0][1]["variante"]]["centrale"]["distribution"]}
        dist = [{**d, "variation_euros_par_uc": d["variation_euros_par_uc"] + b[d["decile"]]["variation_euros_par_uc"],
                 "variation_pct": d["variation_pct"] + b[d["decile"]]["variation_pct"]} for d in dist]
    tr["distribution"] = dist
    for k in ("inegalites", "groupes"):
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
        traj[nom + "|ref"] = trajectoire(e["reference"]["trajectoire"])
    return e


# --- traductions
for k, aud in (("v11", AUDIT_V11), ("central", AUDIT_CENTRAL), ("defavorable", AUDIT_DEFAV), ("favorable", AUDIT_FAV)):
    trads[k] = traduire(liste, f"{cand}_{k}", aud)
log("traductions")
progs = {k: P.programme(v) for k, v in trads.items()}

evaluer(progs["v11"], "A_v11", ref=refs["oat_489"], garder=True)
evaluer(progs["central"], "A", ref=refs["oat_489"], garder=True)
for k, f in VOAT.items():
    evaluer(progs["central"], f"A:{k}", ref=refs[k], variante_env=f, garder=True)
evaluer(progs["defavorable"], "A:traduction_defavorable", ref=refs["oat_489"])
evaluer(progs["favorable"], "A:traduction_favorable", ref=refs["oat_489"])
for nom in ("R2, fermeture lente", "R2, fermeture rapide", "R2, ancrage faible", "R2, ancrage fort", "R2 + BCE et prime",
            "sans règle budgétaire (R0)"):
    kk = dict(G.REGIMES_ROBUSTESSE[nom]); code = kk.pop("code")
    evaluer(progs["central"], f"A:regime:{nom}", reg=G.regime(code, **kk), garder=("BCE" in nom))
if cand == "melenchon":
    for rq in (0.5, 1.0):
        tr = traduire(liste, f"{cand}_requalif{int(rq * 100)}", {**AUDIT_CENTRAL, "requalification": rq})
        evaluer(P.programme(tr), f"A:requalification_{int(rq * 100)}", ref=refs["oat_489"])
    for niv in ("basse", "haute"):
        tr = traduire(liste, f"{cand}_horsapu_{niv}", {**AUDIT_CENTRAL, "niveau_hors_apu": niv})
        evaluer(P.programme(tr), f"A:hors_apu_{niv}", ref=refs["oat_489"])
    # v1.2 — barèmes IR hypothétiques
    for v in ("modere", "fort"):
        ls = [(k, ({"bareme": None, "variante": v} if k == "bareme_ir_complet" else val), d, i) for k, val, d, i in liste]
        ls = [(k, ({"bareme": [list(x) for x in C.BAREMES_IR_14[v]], "variante": v} if k == "bareme_ir_complet" else val), d, i) for k, val, d, i in ls]
        evaluer(P.programme(traduire(ls, f"{cand}_ir_{v}", AUDIT_CENTRAL)), f"A:bareme_ir_{v}", ref=refs["oat_489"])
    ls = [x for x in liste if x[0] != "bareme_ir_complet"]
    evaluer(P.programme(traduire(ls, f"{cand}_sans_L05", AUDIT_CENTRAL)), "A:sans_bareme_ir", ref=refs["oat_489"])
    # v1.2 — érosion des droits de succession
    for er in (0.25, 0.40, 0.50):
        evaluer(P.programme(traduire(liste, f"{cand}_succ{int(er * 100)}", {**AUDIT_CENTRAL, "erosion_successions": er})),
                f"A:successions_{int(er * 100)}", ref=refs["oat_489"])
    # v1.2 — élasticité de l'emploi peu qualifié au coût relatif (SMIC)
    for el in (0.3, 1.0):
        evaluer(P.programme(traduire(liste, f"{cand}_smic{el}", {**AUDIT_CENTRAL, "elasticite_smic": el})),
                f"A:smic_elasticite_{el}", ref=refs["oat_489"])
    for niv in ("basse", "haute"):
        evaluer(P.programme(traduire(liste, f"{cand}_smicdif{niv}", {**AUDIT_CENTRAL, "niveau_smic": niv})),
                f"A:smic_diffusion_{niv}", ref=refs["oat_489"])
    # v1.2 — scénarios C : les 100 Md€ sous trois formes (montée en charge commune sur 3 ans, 2028-2030)
    ls0 = [x for x in liste if x[0] != "investissement_hors_apu"]
    evaluer(P.programme(traduire(ls0, f"{cand}_sans_L33", AUDIT_CENTRAL)), "A:sans_hors_apu", ref=refs["oat_489"], garder=True)
    def rampe(cle, md=100.0):
        return [(cle, md / 3, 2028 + k, "C") for k in range(3)]
    SC = {"C2a:fonctionnement": (rampe("scenario_fonctionnement"), {}),
          "C2b:transferts": (rampe("scenario_transferts"), {}),
          "C2c:subventions": (rampe("scenario_subventions"), {}),
          "C3:investissement_public": (rampe("scenario_investissement_public"), {}),
          "C3:investissement_public_transition": (rampe("scenario_investissement_public"), {"elast_capital_public": 0.04}),
          "C3:investissement_public_sans_offre": (rampe("scenario_investissement_public"), {"elast_capital_public": 0.0})}
    for nom_c, (ajout, aud) in SC.items():
        tr = traduire(ls0 + ajout, f"{cand}_{nom_c}", {**AUDIT_CENTRAL, **aud})
        evaluer(P.programme(tr), f"A:{nom_c}", ref=refs["oat_489"], garder=True)
        tr1 = traduire(ajout, f"seul_{nom_c}", {**AUDIT_CENTRAL, **aud}, cle="__aucun__")
        evaluer(P.programme(tr1), f"seul:{nom_c}", ref=refs["oat_489"], garder=True)
        kk = dict(G.REGIMES_ROBUSTESSE["R2 + BCE et prime"]); code = kk.pop("code")   # taux qui réagissent à l'inflation
        evaluer(P.programme(tr1), f"seul:{nom_c}:bce", reg=G.regime(code, **kk), garder=True)
    tr1 = traduire([x for x in liste if x[0] == "investissement_hors_apu"], "seul_C1", AUDIT_CENTRAL, cle="__aucun__")
    evaluer(P.programme(tr1), "seul:C1:pole_public", ref=refs["oat_489"], garder=True)
    kk = dict(G.REGIMES_ROBUSTESSE["R2 + BCE et prime"]); code = kk.pop("code")
    evaluer(P.programme(tr1), "seul:C1:pole_public:bce", reg=G.regime(code, **kk), garder=True)
if cand == "philippe":
    for niv in ("basse", "haute"):
        evaluer(P.programme(traduire(liste, f"{cand}_rsa_{niv}", {**AUDIT_CENTRAL, "niveau_rsa": niv})), f"A:rsa_{niv}", ref=refs["oat_489"])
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


for k, prog in (("B_v11", progs["v11"]), ("B", progs["central"])):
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
            evaluer(P.programme(tr), f"mesure:{mid}", ref=refs["oat_489"], garder=mid in ("L34", "P08", "H05", "L24", "H06", "H08"))
            if mid in ("L24", "H06", "H08", "L04"):
                vs = {"L24": [("smic_elasticite_0.3", {"elasticite_smic": 0.3}), ("smic_elasticite_1.0", {"elasticite_smic": 1.0}),
                              ("smic_diffusion_basse", {"niveau_smic": "basse"}), ("smic_diffusion_haute", {"niveau_smic": "haute"}),
                              ("v11", {"smic_v12": False})],
                      "H06": [("heures_basse", {"niveau_heures": "basse"}), ("heures_haute", {"niveau_heures": "haute"}),
                              ("v10", {"heures_remunerees": False})],
                      "H08": [("rsa_basse", {"niveau_rsa": "basse"}), ("rsa_haute", {"niveau_rsa": "haute"})],
                      "L04": [(f"erosion_{int(e * 100)}", {"erosion_successions": e}) for e in (0.25, 0.40, 0.50)]}[mid]
                for suffixe, aud in vs:
                    trv = traduire(sous, f"{cand}_{mid}_{suffixe}", {**AUDIT_CENTRAL, **aud}, cle=mid)
                    evaluer(P.programme(trv), f"mesure:{mid}:{suffixe}", ref=refs["oat_489"])
                if mid == "H08":   # traduction 1.1 (baisse du montant, microsimulation reprise)
                    trv = traduire(sous, f"{cand}_H08_v11", AUDIT_V11, cle=mid)
                    evaluer(P.programme(trv), "mesure:H08:v11", ref=refs["oat_489"])
            trads[f"mesure:{mid}"] = tr
        except Exception as ex_:                   # consigné, jamais remplacé par une valeur
            meta.setdefault("echecs", {})[mid] = f"{type(ex_).__name__}: {ex_}"
        log("mesure", mid)

GARDE = ("distribution", "inegalites", "groupes", "statique", "comportements", "regle_age", "hors_apu")
pickle.dump({"resultats": res, "trajectoires": traj, "meta": meta,
             "traductions": {k: {kk: vv for kk, vv in v.items() if kk in GARDE} for k, v in trads.items()}},
            open(OUT / f"{cand}.pkl", "wb"))
syn = pd.concat({k: v.loc[list(HORIZONS.values())].rename(index={y: h for h, y in HORIZONS.items()})
                 for k, v in res.items()}, names=["simulation", "horizon"])
syn.to_csv(OUT / f"{cand}_synthese.csv")
log("terminé")
