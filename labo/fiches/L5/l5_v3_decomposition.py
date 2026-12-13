"""Décomposition de l'écart entre cas central et médiane de l'émulateur v3 (dette 2046, R2) : contribution moyenne de
chaque dimension = Σ_v poids(v) × effet principal(v), interactions mesurées incluses ; poids de l'état central."""
import pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parents[1] / "D4" / "resultats"
V = pd.concat([pd.read_csv(D / "eP_variantes.csv"), pd.read_csv(D / "eQ_variantes.csv")])
V = V[(V.regime == "R2") & (V.annee == 2046)].drop_duplicates(["conf", "variante"], keep="last")
P = V.pivot(index="conf", columns="variante", values="dette_pt")[["melenchon", "le_pen", "philippe"]]
e = P - P.loc["pG2"]
rows = {}
# ρ : poids marginaux 0,10 / 0,35 / 0,55 ; β : 0,5 ; dépendance ρ|β ; allocation 0,5 ; φ 0,5 ; M44 0,25/0,5/0,25
rows["rho (marginal)"] = 0.10 * e.loc["pG2_r10"] + 0.55 * e.loc["pG2_r35"]
rows["beta 0,044 (×0,5)"] = 0.5 * e.loc["pG2_b"]
inter = e.loc["pG2_r35_b"] - e.loc["pG2_r35"] - e.loc["pG2_b"]
rows["interaction rho0,35×beta (×0,5×0,65)"] = 0.5 * 0.65 * inter
rows["dependance rho|beta"] = 0.5 * ((0.05 - 0.10) * e.loc["pG2_r10"] + (0.65 - 0.55) * e.loc["pG2_r35"]) \
    + 0.5 * ((0.15 - 0.10) * e.loc["pG2_r10"] + (0.45 - 0.55) * e.loc["pG2_r35"])
rows["allocation Z 60/40 (×0,5)"] = 0.5 * e.loc["pG2_zf"]
rows["phi 0 (×0,5)"] = 0.5 * e.loc["pG2_phi0"]
rows["M44 bas/haut"] = 0.25 * e.loc["pG2_kbas"] + 0.25 * e.loc["pG2_khaut"]
T = pd.DataFrame(rows).T
T.loc["somme (≈ moyenne − central)"] = T.sum()
poids_central = 0.5 * 0.40 * 0.5 * 0.5 * 0.5
out = pathlib.Path(__file__).parent / "resultats" / "l5_v3_decomposition.csv"
T.round(2).to_csv(out)
print(T.round(1).to_string()); print("poids de l'état central dans la grille (hors commerce) :", poids_central)
