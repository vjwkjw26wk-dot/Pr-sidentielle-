"""Lot 3 — leviers de compétences (M47) testés un à un et combinés, configuration pG1, régime R0 (coût en dette),
évaluation M46 (coût net, CAP, MVPF, effets aux trois horizons). Variante niveau bas/haut des paramètres."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G, m46_evaluation as E46, m47_competences as M47
OUT = pathlib.Path(__file__).parent / "resultats"
conf = sys.argv[1] if len(sys.argv) > 1 else "pG1"
LEVIERS = {"apprentissage_+100k": {"apprentissage": 100}, "formation_+100k": {"formation": 100},
           "reconversion_+50k": {"reconversion": 50}, "immigration_+50k": {"immigration": 50},
           "immigration_ciblee_+50k": {"immigration": 50, "immigration_ciblee": True},
           "paquet_competences": {"apprentissage": 100, "formation": 100, "reconversion": 50}}
env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R0", "centrale")
b = G.simuler(env, reg)["trajectoire"]
rows, canaux = [], {}
for niveau in ("central", "bas", "haut"):
    for nom, lv in LEVIERS.items():
        if niveau != "central" and nom == "paquet_competences":
            continue
        det = {}
        def ap(mod, ex, lv=lv, det=det):
            det["c"] = M47.appliquer(ex, mod, lv, niveau=niveau)
        a = G.simuler(env, reg, G.Programme(nom, ap, nom), ref_traj=b)["trajectoire"]
        ev = E46.evaluer(a, b); v = ev["va"][("central", 2046)]
        canaux[(niveau, nom)] = det["c"]
        for h in (2030, 2036, 2046):
            rows.append({"niveau": niveau, "levier": nom, "annee": h, **ev["effets"][h],
                         "ustar_pt": float(det["c"].delta_ustar_pt[h]), "cout_VA_Md": v["cout_net_VA_M€"] / 1e3,
                         "cap_VA_Md": v["cap_VA_M€"] / 1e3, "mvpf": v["mvpf"]})
        pd.DataFrame(rows).to_csv(OUT / f"l305_leviers_{conf}.csv", index=False)
        print(niveau, nom, "fait", flush=True)
pickle.dump(canaux, open(OUT / f"l305_canaux_{conf}.pkl", "wb"))
D = pd.DataFrame(rows)
pd.set_option("display.width", 220)
print(D[(D.niveau == "central")][["levier", "annee", "ustar_pt", "emploi_k", "chomage_pt", "PIB_%", "productivite_%", "dette_pt", "cout_VA_Md", "cap_VA_Md", "mvpf"]].round(2).to_string())
print(D[(D.annee == 2046)][["niveau", "levier", "emploi_k", "PIB_%", "dette_pt", "mvpf"]].round(2).to_string())
