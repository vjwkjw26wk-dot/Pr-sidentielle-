"""Test d'absorption d'un choc pur de population active dans M8 (lacune MAC-03) : −500 000 actifs en 2028 (permanent)
et −50 000/an de 2028 à 2037 ; chômage, emploi et PIB à 2031, 2036, 2046."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd, m23_regimes as G
env = G.Environnement.charger("p4", "part_constante")
def prog(f, nom):
    def ap(mod, ex):
        pa = ex.population_active.copy()
        for t in pa.index:
            pa[t] += f(t)
        ex.population_active = pa
    return G.Programme(nom, ap)
rows = []
for kw_nom, kw in (("principal", dict(code="R2")), ("fermeture rapide", dict(code="R2", parametres="fermeture_rapide"))):
    reg = G.regime(**kw); ref = G.simuler(env, reg); b = ref["trajectoire"]
    for nom, f in (("palier −500k en 2028", lambda t: -500.0 if t >= 2028 else 0.0),
                   ("rampe −50k/an 2028-2037", lambda t: -50.0 * min(10, max(0, t - 2027)))):
        a = G.evaluer(env, reg, prog(f, nom), ref=ref)["variante"]["trajectoire"]
        for t in (2029, 2031, 2036, 2041, 2046):
            rows.append({"regime": kw_nom, "choc": nom, "annee": t, "dPA": f(t), "emploi_k": a.emploi[t] - b.emploi[t],
                         "chomage_pt": a.chomage[t] - b.chomage[t], "pib_pct": 100 * np.log(a.pib[t] / b.pib[t]),
                         "absorption": (a.emploi[t] - b.emploi[t]) / f(t) / (1 - b.chomage[t] / 100) if f(t) else np.nan})
d = pd.DataFrame(rows); print(d.round(3).to_string(index=False))
d.to_csv(pathlib.Path(__file__).parent / "resultats" / "test_absorption.csv", index=False)
