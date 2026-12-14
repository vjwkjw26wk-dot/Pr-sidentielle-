"""Mandat Z6 — simulations sous la configuration de travail W = pAC1 + résidu explicite (fermeture_comptable False)
+ réaction salariale −0,40 (β fixé) + ρ 0,20 (référence et programmes). Sélection (pas de produit cartésien) :
 W_bornes : u* révisé basse / centrale / haute ; W_ancien : u* actuel (isole la révision) ;
 rho010 / rho035 : u* central ; g066 / g025 : u* central ; sansZ : u* central (ρ 0, sans fermeture en écart).
Chaque bloc a sa propre référence (mêmes conventions). Usage : z601 bloc1 bloc2 ..."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z6")]
import numpy as np, pandas as pd
from c_commun import traductions
TRD = {p: traductions()[p][0] for p in ("melenchon", "le_pen", "philippe")}      # L8-TRAD
import m23_regimes as G, m25_programmes as P, m8_modele as M8
from z6_commun import reviser, indicateurs, us
OUT = pathlib.Path(__file__).parent / "resultats"
BETA0 = 0.018288146274586883
BLOCS = {"W_bornes": dict(niveaux=("basse", "centrale", "haute")), "W_ancien": dict(niveaux=("ancien",)),
         "rho010": dict(rho=0.10, niveaux=("centrale",)), "rho035": dict(rho=0.35, niveaux=("centrale",)),
         "g066": dict(gam=-0.0066, niveaux=("centrale",)), "g025": dict(gam=-0.0025, niveaux=("centrale",)),
         "sansZ": dict(rho=0.0, fv="aucune", niveaux=("centrale",)),
         "W_zero": dict(niveaux=("zero",)), "sansZ_zero": dict(rho=0.0, fv="aucune", niveaux=("zero",))}
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); EFF = r["effort"]; SAUV = dict(env.spec)
for bloc in sys.argv[1:]:
    o = BLOCS[bloc]; gam = o.get("gam", -0.0040); rho = o.get("rho", 0.20)
    def v(mod, ex, gam=gam, rho=rho):
        M8.E.PHILLIPS = gam; M8.SPEC["beta_ws_fixe"] = BETA0
        ex.fermeture_offre = rho
        if getattr(ex, "fermeture_ecart", None) is not None:
            ex.fermeture_ecart = rho
    env.spec.update({"fermeture_comptable": False})
    if "fv" in o:
        env.spec["fermeture_variantes"] = o["fv"]
    b = G.simuler(env, reg, effort_impose=EFF, variante_env=v)["trajectoire"]
    TR, rows = {"reference": b}, []
    for t in (2036, 2046):
        rows.append({"bloc": bloc, "prog": "reference", "niveau": "", "annee": t, "ref_dette": b.dette_pib[t], "ref_Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                     "ref_chomage": b.chomage[t], "ref_u_moins_ustar": b.chomage[t] - us(b)[t], "ref_epargne": b.taux_epargne[t], "ref_solde": b.solde_pib[t]})
    for p, t0 in TRD.items():
        for niv in o["niveaux"]:
            tr = t0 if niv == "ancien" else reviser(p, niv, t0)
            a = G.simuler(env, reg, P.programme(tr), effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]; TR[(p, niv)] = a
            for t in (2036, 2046):
                rows.append({"bloc": bloc, "prog": p, "niveau": niv, "annee": t, **indicateurs(a, b, t)})
            print(bloc, p, niv, round(rows[-1]["du_star"], 2), round(rows[-1]["dette_pt"], 2), flush=True)
    env.spec.clear(); env.spec.update(SAUV)
    pd.DataFrame(rows).to_csv(OUT / f"z601_{bloc}.csv", index=False); pickle.dump(TR, open(OUT / f"z601_traj_{bloc}.pkl", "wb"))
