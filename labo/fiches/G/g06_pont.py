"""Phase G — pont entre le central historique publié (p5, rapport v30) et la configuration analytique A1.
Étapes cumulatives : S0 p5 (central historique, traductions historiques) ; S0b pG2 (corrections des audits A2/Z1-Z3, sans C1) ; S1 pAC1 (C1, Z en consommation des ménages,
paramètres par défaut) ; S2 + résidu explicite ; S3 + γ −0,40 (β fixé), ρ 0,20 ; S4 + u* révisé (= A1)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
def indic(a, b, t):
    return {"dette_pt": a.dette_pib[t] - b.dette_pib[t], "PIB_reel_%": 100 * np.log(a.pib[t] / b.pib[t]), "emploi_k": a.emploi[t] - b.emploi[t],
            "prix_%": 100 * np.log(a.pc[t] / b.pc[t]), "rdb_reel_%": 100 * np.log(a.rdb[t] / a.pc[t] / (b.rdb[t] / b.pc[t])), "ref_dette": b.dette_pib[t]}
ETAPES = {"S0_p5_historique": ("p5", None), "S0b_pG2": ("pG2", None), "S1_pAC1": ("pAC1", None), "S2_residu_explicite": ("pAC1", {"fc": False}),
          "S3_gamma_rho": ("pAC1", {"fc": False, "g": True}), "S4_A1": ("pAC1", {"fc": False, "g": True, "u": True})}
rows = []
for nom in sys.argv[1:]:
    confn, o = ETAPES[nom]; o = o or {}
    env = K.G.Environnement.charger(confn, "part_constante"); reg = K.G.regime_central("R2", "centrale"); eff = K.G.simuler(env, reg)["effort"]
    sauv = dict(env.spec)
    if "fc" in o:
        env.spec["fermeture_comptable"] = o["fc"]
    v = K.variante_env(K.A1) if o.get("g") else None
    b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
    for p in K.PROGS:
        tr = K.traduction(p, K.A1) if o.get("u") else K.TRD0[p]
        a = K.G.simuler(env, reg, K.P.programme(tr), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
        for t in (2031, 2036, 2046):
            rows.append({"etape": nom, "programme": p, "annee": t, **indic(a, b, t)})
        print(nom, p, round(rows[-2]["dette_pt"], 1), round(rows[-1]["dette_pt"], 1), flush=True)
    env.spec.clear(); env.spec.update(sauv)
pd.DataFrame(rows).to_csv(OUT / f"g06_pont_{'_'.join(s[:2] for s in sys.argv[1:])}.csv", index=False, float_format="%.4g")
