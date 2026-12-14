"""Mandat Z4 (14 déc. 2026) — comparaison des formulations de Z sous l'architecture de travail C1 (configuration pAC1 :
pG2 + autres dépenses en volume de la référence × prix du PIB). Même base, même effort budgétaire (celui de la
référence centrale R2), mêmes traductions. Chaque formulation : référence propre + 3 programmes ; écarts des
programmes à la référence de la MÊME formulation.
F0 Z historique ; F1 Z figé (programmes sans fermeture propre) ; F2 vecteur de demande cohérent (Z 100 % consommation,
AUD-11) ; F3/F4 vitesse ρ = 0,10 / 0,35 ; F5 Z + réaction salariale estimée (γ −0,66, β fixé, Z1) ; F6 sans Z ;
F7 sans Z + γ −0,66 + dérive de la norme salariale ν = 0,005 (Z2). Usage : z401 F0 F1 ..."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import programmes
PROGS = {k: v for k, v in programmes().items() if k in ("melenchon", "le_pen", "philippe")}   # L8-TRAD : avant l'environnement
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
BETA0 = 0.018288146274586883
F = {"F0_Z_historique": dict(), "F1_Z_fige": dict(fv="aucune"), "F2_Z_vecteur_coherent": dict(spec={"fermeture_vecteur_coherent": True}),
     "F3_Z_rho010": dict(rho=0.10), "F4_Z_rho035": dict(rho=0.35), "F5_Z_salaires_estimes": dict(gam=-0.0066),
     "F6_sans_Z": dict(rho=0.0, fv="aucune"), "F7_sans_Z_salaires_derive": dict(rho=0.0, fv="aucune", gam=-0.0066, nu=0.005)}
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); central = r["trajectoire"]; EFF = r["effort"]
SAUV_FV = env.spec.get("fermeture_variantes")
TR = {"central_pAC1": central}
for nom in sys.argv[1:]:
    o = F[nom]
    def v(mod, ex, o=o):
        if "rho" in o:
            ex.fermeture_offre = o["rho"]
            if getattr(ex, "fermeture_ecart", None) is not None:
                ex.fermeture_ecart = o["rho"]
        M8.SPEC.update(o.get("spec", {}))
        if "gam" in o:
            M8.E.PHILLIPS = o["gam"]; M8.SPEC["beta_ws_fixe"] = BETA0
        if "nu" in o:
            M8.SPEC["convergence_nu"] = o["nu"]
    env.spec["fermeture_variantes"] = o.get("fv", SAUV_FV)
    b = G.simuler(env, reg, effort_impose=EFF, variante_env=v)["trajectoire"]; TR[(nom, "reference")] = b
    for p, prog in PROGS.items():
        TR[(nom, p)] = G.simuler(env, reg, prog, effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]
    env.spec["fermeture_variantes"] = SAUV_FV
    if nom == "F0_Z_historique":   # validation C1 : reproduction de Z3b (C1 : 33,50 / 34,75 / −14,57) et de la référence pG2
        assert abs(b.dette_pib[2046] - 202.77) < 0.01
        for p, x in (("melenchon", 33.50), ("le_pen", 34.75), ("philippe", -14.57)):
            assert abs(TR[(nom, p)].dette_pib[2046] - b.dette_pib[2046] - x) < 0.02, (p, TR[(nom, p)].dette_pib[2046] - b.dette_pib[2046])
    pickle.dump(TR, open(OUT / f"z401_traj_{'_'.join(sys.argv[1:])}.pkl", "wb"))
    print(nom, round(b.dette_pib[2046], 2), {p: round(TR[(nom, p)].dette_pib[2046] - b.dette_pib[2046], 2) for p in PROGS}, flush=True)
