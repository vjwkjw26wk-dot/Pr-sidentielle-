"""Mandat Z4 — contribution des déplacements de u* à la formation de la fermeture des programmes (Zdev), sous pAC1
(Z historique). Traductions modifiées en copie (aucune modification du modèle) :
 a) actuel ; b) sans déplacement WS (niveaux coin_socio_fiscal et smic_ws à 0 : seule la conversion en u* est retirée,
 les coûts effectifs — cotisations, SMIC — restent) ; c) sans effets directs sur u_b (écart chomage_structurel à 0 :
 composition du SMIC, assurance chômage, RSA, migrations) ; d) sans aucun déplacement de u*."""
import sys, pathlib, pickle, copy
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import traductions
import m25_programmes as P
TRD = {p: traductions()[p][0] for p in ("melenchon", "le_pen", "philippe")}     # L8-TRAD : avant l'environnement
import m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"
def sans_ws(t0):
    t = copy.deepcopy(t0)
    if "niveaux" in t["ecarts"]:
        mode, niv = t["ecarts"]["niveaux"]; niv = {k: v for k, v in dict(niv).items() if k not in ("coin_socio_fiscal", "smic_ws")}
        t["ecarts"]["niveaux"] = (mode, niv)
    return t
def sans_ub(t0):
    t = copy.deepcopy(t0)
    if "chomage_structurel" in t["ecarts"]:
        mode, cs = t["ecarts"]["chomage_structurel"]; t["ecarts"]["chomage_structurel"] = (mode, cs * 0.0)
    return t
V = {"a_actuel": lambda t: t, "b_sans_WS": sans_ws, "c_sans_ub": sans_ub, "d_sans_ustar": lambda t: sans_ub(sans_ws(t))}
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]; EFF = r["effort"]
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
rows, TR = [], {"reference": b}
for p, t0 in TRD.items():
    for k, f in V.items():
        a = G.simuler(env, reg, P.programme(f(t0)), effort_impose=EFF, ref_traj=b)["trajectoire"]; TR[(p, k)] = a
        for t in (2030, 2036, 2046):
            rows.append({"prog": p, "variante": k, "annee": t, "du_star": us(a)[t] - us(b)[t], "du": a.chomage[t] - b.chomage[t],
                         "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t],
                         "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "emploi_k": a.emploi[t] - b.emploi[t],
                         "prix_%": 100 * np.log(a.pc[t] / b.pc[t]), "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
                         "dette_pt": a.dette_pib[t] - b.dette_pib[t]})
        print(p, k, round(rows[-1]["du_star"], 2), round(rows[-1]["Zdev_%PIB"], 2), round(rows[-1]["dette_pt"], 2), flush=True)
pd.DataFrame(rows).to_csv(OUT / "z402_ustar_Z.csv", index=False); pickle.dump(TR, open(OUT / "z402_traj.pkl", "wb"))
