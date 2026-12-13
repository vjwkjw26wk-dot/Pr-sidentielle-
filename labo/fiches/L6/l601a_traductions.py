"""Lot 6 — traduction de chaque mesure élémentaire (environnement p5, convention historique, microsimulation calculée),
avec capture des informations de distribution dynamique (M16) et des ménages. Processus séparé des simulations (L2-E4).
Usage : l601a_traductions.py [clé ...]"""
import sys, pathlib, pickle, time
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
import m23_regimes as G, m25_programmes as P
from simulateur import executer as X
from mesures_lot6 import MESURES
OUT = pathlib.Path(__file__).parent / "resultats"
f = OUT / "l601_traductions.pkl"
res = pickle.load(open(f, "rb")) if f.exists() else {}
env_h = G.Environnement.charger("p5", "historique")
capt = {}
orig = X.construire
def espion(scenario, *a, **k):
    out = orig(scenario, *a, **k)
    capt["m16"] = out[3].get("m16"); capt["menages"] = out[3].get("menages")
    return out
X.construire = espion
for cle in (sys.argv[1:] or MESURES):
    if cle in res:
        continue
    t0 = time.time(); capt.clear()
    cur, v = MESURES[cle]
    trad = P.traduire([(cur, v, 2028)], env_h, cle, microsimulation="calcul")
    res[cle] = {"trad": trad, "m16": capt.get("m16")}
    pickle.dump(res, open(f, "wb"))
    print(cle, f"{time.time() - t0:.0f} s", flush=True)
X.construire = orig
