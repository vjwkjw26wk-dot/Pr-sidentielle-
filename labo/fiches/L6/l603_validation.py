"""Lot 6 — validation du métamodèle additif : combinaisons du front traduites et simulées conjointement.
Usage : l603_validation.py traduire | simuler [conf]"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
from mesures_lot6 import MESURES
OUT = pathlib.Path(__file__).parent / "resultats"
COMBOS = {"V1_niveau_vie_dette0": "M01 M05 M06 M07 M08 M12 M15 M18 M20 M21 M22".split(),
          "V2_egalite_dette0": "M01 M06 M08 M14 M16 M18 M19 M20 M21 M22".split()}
# consolidation (13 déc. soir) : combinaisons optimales sous contrainte de dette 2046 ≤ 0 et ≤ +5 points, pour les trois
# objectifs, au central (pG2) et avec β = 0,044 (pG2b) — doublons retirés
import os
if os.environ.get("COMBOS_CIBLES"):
    COMBOS = {}
    for sfx in ("pG2", "pG2b"):
        cb = pd.read_csv(OUT / f"l602_cibles_{sfx}.csv")
        for _, r in cb[cb.dette_max_pt >= 0].iterrows():
            ms = r.combinaison.split("+")
            if ms not in COMBOS.values():
                COMBOS[f"{sfx}_{r.objectif}_dette{int(r.dette_max_pt)}"] = ms
f_suffixe = "_cibles" if os.environ.get("COMBOS_CIBLES") else ""
cle = lambda p: next(k for k in MESURES if k.startswith(p + "_"))  # noqa: E731
f = OUT / f"l603_traductions{f_suffixe}.pkl"
if sys.argv[1] == "traduire":
    import m23_regimes as G, m25_programmes as P
    from simulateur import executer as X
    env_h = G.Environnement.charger("p5", "historique")
    res = pickle.load(open(f, "rb")) if f.exists() else {}
    capt = {}; orig = X.construire
    def espion(sc, *a, **k):
        out = orig(sc, *a, **k); capt["m16"] = out[3].get("m16"); return out
    X.construire = espion
    for n, ms in COMBOS.items():
        if n in res: continue
        lst = [(MESURES[cle(p)][0], MESURES[cle(p)][1], 2028) for p in ms]
        res[n] = {"trad": P.traduire(lst, env_h, n, microsimulation="calcul"), "m16": capt.get("m16")}
        pickle.dump(res, open(f, "wb")); print(n, "traduit", flush=True)
else:
    conf = sys.argv[2] if len(sys.argv) > 2 else "pG1"
    import m23_regimes as G, m25_programmes as P, m46_evaluation as E46
    TR = pickle.load(open(f, "rb"))
    R = pickle.load(open(OUT / f"l601_resultats_{conf}.pkl", "rb"))
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R0", "centrale")
    b = G.simuler(env, reg)["trajectoire"]
    rows = []
    for n, ms in COMBOS.items():
        a = G.simuler(env, reg, P.programme(TR[n]["trad"]), ref_traj=b)["trajectoire"]
        ev = E46.evaluer(a, b)
        for h in (2030, 2036, 2046):
            for q in ("PIB_%", "emploi_k", "dette_pt", "productivite_%", "rdb_reel_%"):
                somme = sum(R[cle(p)]["eval"]["effets"][h][q] for p in ms)
                rows.append({"combinaison": n, "annee": h, "indicateur": q, "joint": ev["effets"][h][q], "somme": somme,
                             "ecart": ev["effets"][h][q] - somme})
        v = ev["va"][("central", 2046)]
        rows.append({"combinaison": n, "annee": 2046, "indicateur": "cout_VA_Md", "joint": v["cout_net_VA_M€"] / 1e3,
                     "somme": sum(R[cle(p)]["eval"]["va"][("central", 2046)]["cout_net_VA_M€"] for p in ms) / 1e3})
        rows[-1]["ecart"] = rows[-1]["joint"] - rows[-1]["somme"]
    D = pd.DataFrame(rows); D.to_csv(OUT / f"l603_additivite{f_suffixe}_{conf}.csv", index=False)
    print(D[D.annee.isin([2036, 2046])].round(2).to_string())
