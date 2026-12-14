"""Mandat Z5 — bornes basse et médiane de u* par programme (la borne haute = valeurs actuelles, z401), sous pAC1, pour
trois fermetures : F0 Z historique (ρ 0,20), F3 ρ 0,10, F6 sans Z. R2 à effort central imposé. Usage : z502 F0|F3|F6"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z5")]
import numpy as np, pandas as pd
from c_commun import traductions
TRD = {p: traductions()[p][0] for p in ("melenchon", "le_pen", "philippe")}       # L8-TRAD
import m23_regimes as G, m25_programmes as P
from z5_commun import borne, indicateurs
OUT = pathlib.Path(__file__).parent / "resultats"
conf = sys.argv[1]
OPT = {"F0": {}, "F3": {"rho": 0.10}, "F6": {"rho": 0.0, "fv": "aucune"},
       # interactions (z505) : réaction salariale (β fixé) et comptabilité « extérieure » de Zdev, bornes basse / médiane / haute
       "F0g40": {"gam": -0.0040}, "F0g66": {"gam": -0.0066}, "F0K2": {"spec": {"fermeture_comptable": "exterieur"}}}[conf]
NIVEAUX = ("basse", "mediane") if conf in ("F0", "F3", "F6") else ("basse", "mediane", "haute")
import m8_modele as M8
env_spec_extra = OPT.get("spec", {})
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); EFF = r["effort"]; SAUV = env.spec.get("fermeture_variantes")
def v(mod, ex):
    if "gam" in OPT:
        M8.E.PHILLIPS = OPT["gam"]; M8.SPEC["beta_ws_fixe"] = 0.018288146274586883
    if "rho" in OPT:
        ex.fermeture_offre = OPT["rho"]
        if getattr(ex, "fermeture_ecart", None) is not None:
            ex.fermeture_ecart = OPT["rho"]
env.spec["fermeture_variantes"] = OPT.get("fv", SAUV); SAUV_SPEC = dict(env.spec); env.spec.update(env_spec_extra)
b = G.simuler(env, reg, effort_impose=EFF, variante_env=v)["trajectoire"]
TR, rows = {"reference": b}, []
for p, t0 in TRD.items():
    for niv in NIVEAUX:
        a = G.simuler(env, reg, P.programme(borne(p, niv, t0)), effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]; TR[(p, niv)] = a
        for t in (2036, 2046):
            rows.append({"fermeture": conf, "prog": p, "borne": niv, "annee": t, **indicateurs(a, b, t)})
        print(conf, p, niv, round(rows[-1]["du_star"], 2), round(rows[-1]["dette_pt"], 2), flush=True)
        pd.DataFrame(rows).to_csv(OUT / f"z502_{conf}.csv", index=False); pickle.dump(TR, open(OUT / f"z502_traj_{conf}.pkl", "wb"))
env.spec.clear(); env.spec.update(SAUV_SPEC); env.spec["fermeture_variantes"] = SAUV
