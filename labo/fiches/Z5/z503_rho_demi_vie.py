"""Mandat Z5 — identification indirecte de ρ (fermeture en écart Zdev) : choc pur de u* de +1 point dès 2027 (aucune
autre mesure), pAC1, Z de référence inchangé (ρ_réf = 0,20) ; seule la vitesse ρ de la fermeture des variantes
(ex.fermeture_ecart) varie : 0 ; 0,05 ; 0,10 ; 0,20 ; 0,35 ; 0,50, avec γ = −0,25 (central) et −0,66 (β fixé).
Mesures : demi-vie de l'écart relatif (u − u*) − (u − u*)_réf, dépassement, chemins de l'emploi, des salaires, des prix,
de la demande (Zdev) et de la dette par point de u*. Usage : z503 γ (−0.0025 | −0.0066)"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z5")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
from z5_commun import us, indicateurs
OUT = pathlib.Path(__file__).parent / "resultats"
gam = float(sys.argv[1]); BETA0 = 0.018288146274586883
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); EFF = r["effort"]
def vg(mod, ex):
    M8.E.PHILLIPS = gam; M8.SPEC["beta_ws_fixe"] = BETA0
b = G.simuler(env, reg, effort_impose=EFF, variante_env=vg)["trajectoire"]
rows = []
for rho in (0.0, 0.05, 0.10, 0.20, 0.35, 0.50):
    def v(mod, ex, rho=rho):
        vg(mod, ex)
    def choc(mod, ex, rho=rho):
        cs = ex.chomage_structurel.copy(); cs[cs.index >= 2027] += 1.0; ex.chomage_structurel = cs
        ex.fermeture_ecart = rho
    a = G.simuler(env, reg, G.Programme("ustar+1", choc, "ustar+1"), effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]
    e = (a.chomage - us(a)) - (b.chomage - us(b))
    hl = next((t - 2027 for t in range(2027, 2047) if e[t] > 0.5 * e[2027]), np.nan)
    for t in range(2027, 2047):
        rows.append({"gamma": gam, "rho": rho, "annee": t, "ecart_relatif": e[t], "demi_vie": hl, "depassement_max": float(e.loc[2027:2046].max()), **indicateurs(a, b, t)})
    pd.DataFrame(rows).to_csv(OUT / f"z503_rho_gamma{abs(gam)}.csv", index=False)
    print(gam, rho, "demi-vie", hl, "e2030", round(e[2030], 2), "e2036", round(e[2036], 2), "e2046", round(e[2046], 2), "dette2046", round(a.dette_pib[2046] - b.dette_pib[2046], 2), flush=True)
