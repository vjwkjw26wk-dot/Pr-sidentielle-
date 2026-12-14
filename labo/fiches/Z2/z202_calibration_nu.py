"""Mandat Z2 — calibration de ν (dérive de la norme salariale) sur un choc pur de u* (+1 pt dès 2027), architecture B
(sans Z ni fermeture en écart), γ = −0,66, β fixé, R2 à effort central imposé. Mesure : écart relatif
e_t = (u − u*)_choc − (u − u*)_réf ; demi-vie depuis e_2027 ≈ −1. Cible empirique (z201) : 1,5 (rapide) – 3 (central)
– 6 ans (lent). La cible est un moment empirique indépendant de R2 et des programmes. Usage : z202 ν1 ν2 ..."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg)
beta0 = 0.018288146274586883
sauv = env.spec.get("fermeture_variantes"); env.spec["fermeture_variantes"] = "aucune"
def ustar(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
rows = []
for nu in map(float, sys.argv[1:]):
    def v(mod, ex, nu=nu):
        ex.fermeture_offre = 0.0; ex.kappa_prix = 0.10; M8.E.PHILLIPS = -0.0066
        M8.SPEC["beta_ws_fixe"] = beta0; M8.SPEC["convergence_nu"] = nu
    b = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v)["trajectoire"]
    def choc(mod, ex):
        cs = ex.chomage_structurel.copy(); cs[cs.index >= 2027] += 1.0; ex.chomage_structurel = cs
    prog = G.Programme("ustar_+1", choc, "ustar_+1")
    a = G.simuler(env, reg, prog, effort_impose=r["effort"], ref_traj=b, variante_env=v)["trajectoire"]
    e = (a.chomage - ustar(a)) - (b.chomage - ustar(b))
    hl = next((t - 2027 for t in range(2027, 2047) if e[t] > 0.5 * e[2027]), np.nan)
    for t in range(2027, 2047):
        rows.append({"nu": nu, "annee": t, "ecart_relatif": e[t], "du_star": ustar(a)[t] - ustar(b)[t], "du": a.chomage[t] - b.chomage[t],
                     "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])), "prix_%": 100 * np.log(a.pc[t] / b.pc[t]),
                     "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "dette_pt": a.dette_pib[t] - b.dette_pib[t], "demi_vie": hl,
                     "ref_ecart_u_ustar": b.chomage[t] - ustar(b)[t], "ref_dette": b.dette_pib[t]})
    pd.DataFrame(rows).to_csv(OUT / f"z202_{'_'.join(sys.argv[1:])}.csv", index=False)
    print(nu, "demi-vie", hl, "e2027", round(e[2027], 2), "e2036", round(e[2036], 2), "e2046", round(e[2046], 2), flush=True)
env.spec["fermeture_variantes"] = sauv
