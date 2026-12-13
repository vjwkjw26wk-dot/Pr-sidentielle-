"""Audit du commerce extérieur (pG2, R2) : dérive des prix relatifs de la référence et décomposition des extrêmes."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G
rows = []
for conf in ("pG2", "pG2_comb2", "pG2_comh2"):
    env = G.Environnement.charger(conf, "part_constante")
    ex = env.R["exogenes"]; b = G.simuler(env, G.regime_central("R2", "centrale"))["trajectoire"]
    for t in (2025, 2030, 2036, 2046):
        pw = float(ex.prix_mondial[t]); dm = float(ex.demande_mondiale[t])
        rows.append({"conf": conf, "annee": t, "ln_px_sur_pw": np.log(b.px[t] / pw), "pc": b.pc[t],
                     "salaire": b.salaire[t], "x_vol": b.x[t], "m_vol": b.m[t], "demande_mondiale": dm,
                     "x_sur_demande": b.x[t] / dm, "solde_ext_%PIB": 100 * b.solde_exterieur[t] / b.pib_nominal[t],
                     "chomage": b.chomage[t]})
D = pd.DataFrame(rows); D.to_csv(RAC / "labo/fiches/L8/resultats/l804_commerce.csv", index=False)
print(D.round(3).to_string(index=False))
