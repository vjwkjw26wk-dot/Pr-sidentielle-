"""AUD-12 — incidence de Z dans la référence à effort budgétaire identique : référence R2 publiée contre même
référence avec ρ = 0 (Z figé au niveau calé de 2025) et l'effort de R2 imposé. Non publié."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
def v_rho0(mod, ex): ex.fermeture_offre = 0.0
a = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v_rho0)["trajectoire"]
rows = []
for t in (2027, 2030, 2036, 2041, 2046):
    lg = lambda x, y: 100 * np.log(x / y)  # noqa: E731
    rows.append({"annee": t, "Z_ref_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                 "Z_sansZ_%PIB": 100 * a.supplement_demande_fermeture[t] / a.pib[t],
                 "effort_ref": float(b.impose_effort[t]), "effort_sansZ": float(a.impose_effort[t]),
                 "PIB_%": lg(b.pib[t], a.pib[t]), "conso_%": lg(b.c[t], a.c[t]), "import_%": lg(b.m[t], a.m[t]),
                 "prix_%": lg(b.pc[t], a.pc[t]), "emploi_k": b.emploi[t] - a.emploi[t], "chomage_pt": b.chomage[t] - a.chomage[t],
                 "recettes_pt": 100 * (b.recettes[t] / b.pib_nominal[t] - a.recettes[t] / a.pib_nominal[t]),
                 "tva_pt": 100 * (b.tva_etc[t] / b.pib_nominal[t] - a.tva_etc[t] / a.pib_nominal[t]),
                 "dette_ref": b.dette_pib[t], "dette_sansZ": a.dette_pib[t],
                 "taux_epargne_ref": b.taux_epargne[t], "taux_epargne_sansZ": a.taux_epargne[t]})
D = pd.DataFrame(rows); D.to_csv(OUT / "a206_reference_sansZ_effort.csv", index=False)
print(D.round(2).T.to_string())
