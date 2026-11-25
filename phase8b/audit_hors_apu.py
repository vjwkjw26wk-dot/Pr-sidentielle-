"""Audit B (25/11/2026) : investissement hors APU de LFI (L33). Scénarios d'additionnalité, de mobilisation de l'épargne,
de substitution, de requalification et de coût, sur le programme complet de LFI (lecture A, régime principal).
Sortie : phase8b/resultats/hors_apu.pkl et hors_apu_synthese.csv"""
import copy, json, pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "rapport"), str(R / "phase8")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m27_corpus as C
from simulateur import executer as X

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
H = {5: 2031, 10: 2036, 20: 2046}
t0 = time.time(); log = lambda *a: print(f"[{time.time() - t0:5.0f} s]", *a, flush=True)  # noqa
OLD = pickle.load(open(R / "phase7" / "resultats" / "melenchon.pkl", "rb"))["traductions"]["A"]["mesure_menages"]
STAT = {"impot_revenu_M€": float(OLD["impots"]), "prestations_versees_M€": float(OLD["prestations"]),
        "ajustement_conso_M€": float(OLD.get("conso", 0.0))}
BASE = {"hors_apu_v11": True, "recettes_v11": True, "heures_remunerees": True, "niveau_hors_apu": "centrale",
        "niveau_heures": "centrale", "niveau_recettes": "centrale", "niveau_m13": "centrale", "requalification": 0.0,
        "hors_apu_additionnalite": None, "hors_apu_mobilisation": 1.0, "hors_apu_cout_encours": 0.0, "hors_apu_maturite": 20}
SPREAD = 0.25    # points de taux : substitution de la demande de titres publics, ILLUSTRATIF (non estimé)


def oat_plus(dp, debut=2028):
    def f(mod, ex):
        ex.taux_long = pd.Series({t: v + (dp if t >= debut else 0.0) for t, v in ex.taux_long.items()})
    return f


SCEN = {  # nom : (paramètres, variante d'environnement, superposition « organisme reclassé »)
    "central (50 %, 3 ans)": ({}, None, False),
    "additionnalité faible (25 %)": ({"hors_apu_additionnalite": 0.25}, None, False),
    "additionnalité élevée (75 %)": ({"hors_apu_additionnalite": 0.75}, None, False),
    "additionnalité totale (100 %)": ({"hors_apu_additionnalite": 1.0}, None, False),
    "mobilisation insuffisante (50 Md€/an)": ({"hors_apu_mobilisation": 0.5}, None, False),
    "substitution importante (25 % ; OAT +25 pb)": ({"hors_apu_additionnalite": 0.25}, oat_plus(SPREAD), False),
    "pertes et bonifications (1 % de l'encours/an)": ({"hors_apu_cout_encours": 0.01}, None, False),
    "reclassement partiel (50 % des emprunteurs en APU)": ({"requalification": 0.5}, None, False),
    "reclassement intégral (opérations + organisme)": ({"requalification": 1.0}, None, True),
}

env_h = G.Environnement.charger("p4", "historique"); env = G.Environnement.charger("p4", "part_constante")
REG = G.regime("R2")
liste, _ = C.mesures("melenchon", env.reference, "conforme")
sans = [x for x in liste if x[0] != "investissement_hors_apu"]
refs = {}


def traduire(ls, nom, aud):
    X.AUDIT.update({**BASE, **aud})
    try:
        return P.traduire([x[:3] for x in ls], env_h, nom, microsimulation="reprise", statique=STAT)
    finally:
        X.AUDIT.update(BASE)


def ref_pour(f):
    k = id(f)
    if k not in refs:
        refs[k] = G.simuler(env, REG, variante_env=f)
    return refs[k]


res, meta = {}, {}
tr0 = traduire(sans, "sans_L33", {})
e0 = G.evaluer(env, REG, P.programme(tr0), ref=ref_pour(None))
res["sans investissement hors budget"] = {"e": e0, "encours": None}
log("sans L33")
for nom, (aud, fenv, organisme) in SCEN.items():
    tr = traduire(liste, nom, aud)
    # la hausse de taux est une réponse au programme : la référence est simulée sans elle
    e = G.evaluer(env, REG, P.programme(tr), ref=ref_pour(None), variante_env=fenv)
    res[nom] = {"e": e, "hors_apu": tr["hors_apu"], "organisme": organisme, "fenv": fenv is not None}
    log(nom)

rows, traj = [], {}
for nom, d in res.items():
    a, b = d["e"]["variante"]["trajectoire"], d["e"]["reference"]["trajectoire"]
    ha = d.get("hors_apu") or {}
    enc = pd.Series(ha.get("hors_apu_encours_Md€_2025") or {}, dtype=float)
    add = pd.Series(ha.get("hors_apu_additionnel_Md€_2025") or {}, dtype=float)
    # dette brute supplémentaire si l'organisme prêteur était classé dans les APU : encours des prêts (euros courants)
    defl = a.pib_nominal / a.pib / float(a.pib_nominal[2025] / a.pib[2025])
    surcharge = (enc.reindex(a.index).fillna(0.0) * 1e3 * defl / a.pib_nominal * 100) if d.get("organisme") else 0.0 * a.pib
    for h, t in H.items():
        rows.append({"scénario": nom, "horizon": h,
                     "investissement additionnel (Md€ 2025)": float(add.get(t, 0.0)),
                     "encours des prêts (Md€ 2025)": float(enc.get(t, 0.0)),
                     "PIB (%)": 100 * np.log(a.pib[t] / b.pib[t]), "emploi (milliers)": a.emploi[t] - b.emploi[t],
                     "chômage (pt)": a.chomage[t] - b.chomage[t],
                     "investissement des SNF (%)": 100 * np.log(a.fbcf_s11[t] / b.fbcf_s11[t]),
                     "prix (%)": 100 * np.log(a.pc[t] / b.pc[t]),
                     "importations (%)": 100 * np.log(a.m[t] / b.m[t]),
                     "recettes (pt PIB)": 100 * (a.recettes[t] / a.pib_nominal[t] - b.recettes[t] / b.pib_nominal[t]),
                     "solde (pt PIB)": a.solde_pib[t] - b.solde_pib[t],
                     "dette (pt PIB)": a.dette_pib[t] - b.dette_pib[t] + float(surcharge[t]),
                     "dont organisme reclassé (pt PIB)": float(surcharge[t])})
    traj[nom] = {"variante": a, "reference": b}
df = pd.DataFrame(rows)
df.to_csv(OUT / "hors_apu_synthese.csv", index=False)
pickle.dump({"synthese": df, "trajectoires": traj, "base": BASE, "spread": SPREAD}, open(OUT / "hors_apu.pkl", "wb"))
log("terminé")
