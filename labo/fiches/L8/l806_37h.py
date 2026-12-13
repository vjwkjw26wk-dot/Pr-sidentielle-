"""P0 — 37 heures (Philippe) : contribution isolée et répartition cohérente avec la couverture.
Usage : l806_37h.py traduire   (traduction « Philippe sans 37 h », mêmes conventions que la traduction centrale)
        l806_37h.py simuler    (pG2, R2, effort de la référence ; Philippe et Philippe sans 37 h ; M16 et M48)"""
import sys, pathlib, pickle, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/banc"), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/V3")]
import numpy as np, pandas as pd
OUT = RAC / "labo/fiches/L8/resultats"; FT = OUT / "l806_trad_sans37h.pkl"
if sys.argv[1] == "traduire":
    import banc
    import m23_regimes as G0
    env_pc, env_h = G0.Environnement.charger("p5", "part_constante"), G0.Environnement.charger("p5", "historique")
    ns = banc.espace_campagne_v12("philippe")
    ns["env_h"], ns["env"] = env_h, env_pc          # même contexte que la traduction centrale (V3.traduire_capture)
    liste = [x for x in ns["liste"] if x[0] != "temps_travail"]
    print("mesures retirées :", [x[:3] for x in ns["liste"] if x[0] == "temps_travail"])
    trad = ns["traduire"](liste, "V3_philippe_sans37h", dict(ns["AUDIT_CENTRAL"]))
    pickle.dump(trad, open(FT, "wb")); print("traduit")
    sys.exit()
from c_commun import *  # noqa
import m25_programmes as P, m10_couplage as C, m16_distribution_dynamique as M16, m43_niveau_vie_elargi as M43, m48_temps_travail as M48
tr = pickle.load(open("/tmp/trads.pkl", "rb"))
TJ = pickle.load(open(RAC / "labo/fiches/L8/resultats/l807_traj.pkl", "rb"))   # trajectoires l807 (pG2, R2)
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
b = G.simuler(env, reg)["trajectoire"]
a, s = TJ["central"], TJ["sans37h"]
macro = []
for t in (2028, 2030, 2036, 2046):
    macro.append({"annee": t, **{f"{k}_philippe": v for k, v in indicateurs(a, b, t).items()},
                  **{f"{k}_sans37h": v for k, v in indicateurs(s, b, t).items()},
                  "salaire_par_tete_37h_%": 100 * np.log(a.salaire[t] / s.salaire[t]),
                  "dette_37h_pt": a.dette_pib[t] - s.dette_pib[t], "PIB_37h_%": 100 * np.log(a.pib[t] / s.pib[t]),
                  "emploi_37h_k": a.emploi[t] - s.emploi[t]})
pd.DataFrame(macro).to_csv(OUT / "l806_macro.csv", index=False)
base = C.evaluer("base", None); men = C.distribution(base, base).attrs["menages"]
i16 = tr["philippe"][1]["info"]["m16"]; ec = tr["philippe"][0]["ecarts"]
ea = ec.get("emploi_additionnel", (None, None))[1]; aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj} if isinstance(ea, pd.Series) and ea.abs().sum() > 0 else None
dlw = {t: float(np.log(a.salaire[t] / s.salaire[t])) for t in a.index}
def dist(scn, heures=None):
    return M16.calculer(men, b, scn, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16["cot_employeurs"], energie=i16.get("energie"),
                        successions_M=i16["successions_M"], debut=i16["debut"], energie_decile=C._profil("energie"),
                        horizons=[2030, 2036, 2046], seniors=seniors, transferts=i16.get("transferts"), heures=heures)
ind = M48.individus()
var = {"uniforme": dist(a), "sans37h": dist(s)}
couv = {}
for Cc, cle in ((0.35, "couv035"), (0.5, "central"), (0.65, "couv065")):
    cv = M48.couverture(Cc, ind); couv[Cc] = {k: v for k, v in cv.items() if isinstance(v, float)}
    sc = cv["salaires_couverts_men"]; sc.index = sc.index.astype(men.index.dtype)
    ac = TJ[cle]
    dl = {t: float(np.log(ac.salaire[t] / s.salaire[t])) for t in ac.index}
    var[f"couverture_{Cc}"] = dist(ac, {"dlw": dl, "salaires_couverts": sc})
json.dump(couv, open(OUT / "l806_couverture.json", "w"), indent=1)
rows = []
for nom, D in var.items():
    for t, o in D.items():
        for d in range(1, 11):
            x = o["decile"][str(d)]
            rows.append({"variante": nom, "annee": t, "decile": d, "total_dynamique": x["euros_par_uc"],
                         **{f"canal_{k}": v for k, v in x["canaux_euros_par_uc"].items()}})
R = pd.DataFrame(rows); R.to_csv(OUT / "l806_deciles.csv", index=False)
pd.set_option("display.width", 220)
print(pd.DataFrame(macro).round(2).T.to_string())
print(R[R.annee == 2036].pivot(index="decile", columns="variante", values="total_dynamique").round(0).to_string())
print(json.dumps(couv, indent=0)[:600])
