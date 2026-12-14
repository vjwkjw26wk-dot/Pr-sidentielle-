"""Mandat Z2 — architectures A (fermeture Z historique) et B (sans Z de référence ni fermeture en écart), avec la dérive
de la norme salariale ν ∈ {0 ; 0,002 lent ; 0,005 central ; 0,01 rapide} ; γ = −0,66 ; κ = 0,10 ; β fixé (u* des
programmes inchangé) ; R2 à effort central imposé. Référence et programmes (écarts à la référence de la MÊME
configuration). Règle L8-TRAD : traductions chargées avant l'environnement. Usage : z203 A|B"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import programmes
PROGS = {k: v for k, v in programmes().items() if k in ("melenchon", "le_pen", "philippe")}
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
arch = sys.argv[1]
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); central = r["trajectoire"]
beta0 = 0.018288146274586883
sauv = env.spec.get("fermeture_variantes")
if arch == "B":
    env.spec["fermeture_variantes"] = "aucune"
TR = {"central": central}
for nu in (0.0, 0.002, 0.005, 0.01):
    def v(mod, ex, nu=nu):
        ex.fermeture_offre = 0.2 if arch == "A" else 0.0; ex.kappa_prix = 0.10; M8.E.PHILLIPS = -0.0066
        M8.SPEC["beta_ws_fixe"] = beta0; M8.SPEC["convergence_nu"] = nu
    b = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v)["trajectoire"]; TR[(nu, "reference")] = b
    for p, prog in PROGS.items():
        TR[(nu, p)] = G.simuler(env, reg, prog, effort_impose=r["effort"], ref_traj=b, variante_env=v)["trajectoire"]
    pickle.dump(TR, open(OUT / f"z203_traj_{arch}.pkl", "wb"))
    print(arch, nu, "fait", flush=True)
env.spec["fermeture_variantes"] = sauv
