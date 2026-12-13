"""D7 — Trajectoires complètes de Mélenchon (et Philippe) sous pE3 pour une grille de ρ, référence comprise.
Enregistre les trajectoires (pickle) pour les décompositions ; vérifie la régularité en ρ (pas d'effet de seuil)."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()                       # avant tout chargement (L2-E4)
env = G.Environnement.charger("pE3", "part_constante")
reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
res = {"reference": b, "effort": r["effort"]}
grille = [float(x) for x in (sys.argv[1:] or [0.10, 0.125, 0.15, 0.175, 0.20, 0.25, 0.30, 0.35])]
for rho in grille:
    env.R["exogenes"].fermeture_ecart = rho
    for pn in ("melenchon", "philippe"):
        a = G.simuler(env, reg, progs[pn], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        res[(pn, rho)] = a
        print(pn, rho, round(float(a.dette_pib[2046] - b.dette_pib[2046]), 2), flush=True)
pickle.dump(res, open(OUT / "d7_trajectoires.pkl", "wb"))
print(list(b.columns))
