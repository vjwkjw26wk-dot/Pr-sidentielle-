"""P0 — 37 heures : sensibilité macroéconomique de la traduction de Philippe à la couverture (0,35 / 0,65) et à
l'élasticité de la production aux heures (0,5 / 0,9 ; centrale 0,7). Usage : l807 traduire | simuler"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/banc"), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
OUT = RAC / "labo/fiches/L8/resultats"; F = OUT / "l807_trads.pkl"
VAR = {"central_controle": (0.5, "centrale"), "couv035": (0.35, "centrale"), "couv065": (0.65, "centrale"), "eh05": (0.5, "basse"), "eh09": (0.5, "haute")}
if sys.argv[1] == "traduire":
    import banc
    from simulateur import executer as X
    import m23_regimes as G0
    env_pc, env_h = G0.Environnement.charger("p5", "part_constante"), G0.Environnement.charger("p5", "historique")
    ns = banc.espace_campagne_v12("philippe")
    ns["env_h"], ns["env"] = env_h, env_pc          # même contexte que la traduction centrale (V3.traduire_capture)
    res = {}
    for k, (c, nh) in VAR.items():
        X.COUVERTURE_DUREE_TRAVAIL = c
        res[k] = ns["traduire"](ns["liste"], f"V3_philippe_{k}", {**ns["AUDIT_CENTRAL"], "niveau_heures": nh})
        print(k, "traduit", flush=True)
    X.COUVERTURE_DUREE_TRAVAIL = 0.5
    pickle.dump(res, open(F, "wb")); sys.exit()
from c_commun import *  # noqa
OUT = RAC / "labo/fiches/L8/resultats"
import m25_programmes as P
T = pickle.load(open(F, "rb")); progs = programmes()
sans = P.programme(pickle.load(open(OUT / "l806_trad_sans37h.pkl", "rb")))
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
traj = {"central": G.simuler(env, reg, progs["philippe"], effort_impose=r["effort"], ref_traj=b)["trajectoire"],
        "sans37h": G.simuler(env, reg, sans, effort_impose=r["effort"], ref_traj=b)["trajectoire"]}
for k in VAR:
    traj[k] = G.simuler(env, reg, P.programme(T[k]), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
rows = []
for k, a in traj.items():
    for t in (2030, 2036, 2046):
        rows.append({"variante": k, "annee": t, **indicateurs(a, b, t), "emploi_structurel_k": a.emploi_structurel[t] - b.emploi_structurel[t],
                     "productivite_par_tete_%": 100 * np.log(a.pib[t] / a.emploi[t] / (b.pib[t] / b.emploi[t]))})
D = pd.DataFrame(rows); D.to_csv(OUT / "l807_37h_variantes.csv", index=False)
pickle.dump(traj, open(OUT / "l807_traj.pkl", "wb"))
pd.set_option("display.width", 220)
print(D[D.annee == 2046][["variante", "PIB_%", "emploi_k", "emploi_structurel_k", "chomage_pt", "salaire_reel_%", "prix_%", "dette_pt", "productivite_par_tete_%"]].round(2).to_string(index=False))
