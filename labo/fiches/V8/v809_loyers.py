"""V8-09 — Variante « loyers de marché » (audit V7-PA-05) : les loyers effectifs et imputés (23 % de la consommation)
suivent le salaire par tête de l'année précédente au lieu des prix à la consommation de l'année précédente. Référence
recalibrée avec cette spécification (cache distinct). Sortie : labo/fiches/V8/resultats/v809_loyers.csv"""
import pathlib, pickle, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V3")]
import m8_modele as M8
M8.SPEC["loyers"] = "salaires"
import pandas as pd
import m23_regimes as G, m25_programmes as P
from v802_sensibilites import indic

OUT = R / "labo/fiches/V8/resultats"
env = G.Environnement.charger("p5", "part_constante")
reg = G.regime("R2")
ref = G.simuler(env, reg)
b = ref["trajectoire"]
trads = pickle.load(open(OUT / "traductions_p5.pkl", "rb"))
rows = []
for c in ("melenchon", "le_pen", "philippe"):
    a = G.evaluer(env, reg, P.programme(trads[c][0]), ref=ref)["variante"]["trajectoire"]
    for t in (2031, 2036, 2046):
        rows.append({"programme": c, "annee": t, "variante": "loyers de marché", **indic(a, b, t)})
    print(c, {k: round(v, 2) for k, v in indic(a, b, 2036).items() if k in ("PIB_pct", "rdb_reel_pct", "prix_pct", "dette_pt")}, flush=True)
pd.DataFrame(rows).to_csv(OUT / "v809_loyers.csv", index=False)
