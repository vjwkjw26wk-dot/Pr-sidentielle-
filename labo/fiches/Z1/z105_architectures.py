"""Mandat complémentaire Z (14 déc. 2026) — architectures A (fermeture historique) et B (Z désactivé, ajustements
endogènes), référence R2 pG2 à effort budgétaire central imposé ; paramètre A (γ) varié, paramètre B (β, u* des
programmes) découplé et maintenu à sa valeur actuelle (SPEC beta_ws_fixe). Trajectoires sauvegardées pour les
décompositions (z106). Usage : z105_architectures.py ref | prog"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
from c_commun import programmes
OUT = pathlib.Path(__file__).parent / "resultats"
G0 = -0.0025; LAM = None
CONFS = {  # nom : (ρ, κ, γ)
    "A0_actuelle": (0.2, 0.10, G0), "A1_gamma066": (0.2, 0.10, -0.0066), "A2_PW": (0.2, 0.20, -0.0066),
    "B0_sansZ": (0.0, 0.10, G0), "B1_gamma066": (0.0, 0.10, -0.0066), "B2_PW": (0.0, 0.20, -0.0066),
    "B_bas_gamma040": (0.0, 0.10, -0.0040), "B_haut_gamma100": (0.0, 0.10, -0.0100)}
mode = sys.argv[1]
# Règle L8-TRAD : charger les traductions (environnements p5) AVANT l'environnement pG2 ; sinon les globaux de p5
# écrasent ceux de pG2 dans les simulations suivantes (constaté le 14 déc. : Mélenchon +44,4 au lieu de +22,2).
PROGS = programmes() if mode in ("prog", "progB") else None
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
beta0 = env.mod.beta_ws() if hasattr(env, "mod") else None
def var(rho, kap, gam):
    def v(mod, ex):
        ex.fermeture_offre = rho; ex.kappa_prix = kap; M8.E.PHILLIPS = gam
        M8.SPEC["beta_ws_fixe"] = beta0          # β découplé : u* des programmes inchangé
    return v
TR = {"central": b}
noms = (list(CONFS) if mode == "ref" else ["A0_actuelle", "A1_gamma066", "B0_sansZ", "B1_gamma066"] if mode == "prog"
        else ["B0_sansZ", "B1_gamma066", "B2_PW"])
for nom in noms:
    v = var(*CONFS[nom])
    a = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v)["trajectoire"]
    TR[nom] = a
    if mode in ("prog", "progB"):
        sauv_fv = env.spec.get("fermeture_variantes")
        if mode == "progB":   # architecture B complète : ni Z de référence (ρ = 0) ni fermeture en écart des programmes
            env.spec["fermeture_variantes"] = "aucune"
        for p, prog in PROGS.items():
            if p in ("melenchon", "le_pen", "philippe"):
                TR[(nom, p)] = G.simuler(env, reg, prog, effort_impose=r["effort"], ref_traj=a, variante_env=v)["trajectoire"]
        env.spec["fermeture_variantes"] = sauv_fv
    if mode == "prog" and nom == "A0_actuelle":
        assert abs((TR[(nom, "melenchon")].dette_pib[2046] - a.dette_pib[2046]) - 22.2) < 0.1, "contrôle pG2 publié non reproduit"
    pickle.dump({"beta0": beta0, "traj": TR}, open(OUT / f"z105_traj_{mode}.pkl", "wb"))
    print(nom, "fait", flush=True)
