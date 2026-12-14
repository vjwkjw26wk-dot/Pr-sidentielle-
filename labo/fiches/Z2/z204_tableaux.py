"""Mandat Z2 — tableaux : références (niveaux) et programmes (écarts à la référence de la même configuration),
2036 et 2046 ; écart relatif u − u* ; décomposition de la dette (fonction de z106) ; contrôles (identité emploi +
chômeurs = population active, résidu S12, convergence Δu → Δu*)."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z1")]
import numpy as np, pandas as pd
from c_commun import residu_s12
OUT = pathlib.Path(__file__).parent / "resultats"
import importlib.util
spec = importlib.util.spec_from_file_location("z106", RAC / "labo/fiches/Z1/z106_decomposition.py")
src = open(RAC / "labo/fiches/Z1/z106_decomposition.py").read().split("PAIRES =")[0].replace('T = pickle.load(open(OUT / "z105_traj_ref.pkl", "rb"))["traj"]', "")
ns = {"__file__": str(RAC / "labo/fiches/Z1/z106_decomposition.py")}; exec(src, ns); dette = ns["dette"]
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
ref, prog, dec = [], [], []
for arch in ("A", "B"):
    T = pickle.load(open(OUT / f"z203_traj_{arch}.pkl", "rb"))
    for nu in (0.0, 0.002, 0.005, 0.01):
        b = T[(nu, "reference")]
        for t in (2036, 2046):
            ref.append({"arch": arch, "nu": nu, "annee": t, "dette": b.dette_pib[t], "chomage": b.chomage[t], "u_moins_ustar": b.chomage[t] - us(b)[t],
                        "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t], "inflation_moy_27_t": 100 * np.log(b.pc[t] / b.pc[2026]) / (t - 2026),
                        "salaire_reel_vs_central_%": 100 * np.log(b.salaire[t] / b.pc[t] / (T["central"].salaire[t] / T["central"].pc[t])),
                        "PIB_vs_central_%": 100 * np.log(b.pib[t] / T["central"].pib[t]), "PIB_nominal_vs_central_%": 100 * np.log(b.pib_nominal[t] / T["central"].pib_nominal[t]),
                        "epargne": b.taux_epargne[t], "identite_emploi_chomage": float(abs(b.emploi[t] / (1 - b.chomage[t] / 100) - b.emploi[t] - b.chomage[t] / 100 * b.emploi[t] / (1 - b.chomage[t] / 100))),
                        "residu_S12": float(residu_s12(b)[t])})
            for p in ("melenchon", "le_pen", "philippe"):
                a = T[(nu, p)]
                prog.append({"arch": arch, "nu": nu, "prog": p, "annee": t, "dette_pt": a.dette_pib[t] - b.dette_pib[t],
                             "chomage_pt": a.chomage[t] - b.chomage[t], "du_star": us(a)[t] - us(b)[t],
                             "ecart_relatif_u_ustar": (a.chomage[t] - us(a)[t]) - (b.chomage[t] - us(b)[t]),
                             "emploi_k": a.emploi[t] - b.emploi[t], "salaire_nominal_%": 100 * np.log(a.salaire[t] / b.salaire[t]),
                             "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])), "prix_%": 100 * np.log(a.pc[t] / b.pc[t]),
                             "inflation_pt": 100 * np.log(a.pc[t] / a.pc[t - 1]) - 100 * np.log(b.pc[t] / b.pc[t - 1]),
                             "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "PIB_nominal_%": 100 * np.log(a.pib_nominal[t] / b.pib_nominal[t]),
                             "residu_S12_ecart": float(residu_s12(a)[t] - residu_s12(b)[t])})
                if t == 2046 and nu in (0.0, 0.005):
                    dec.append({"arch": arch, "nu": nu, "prog": p, **dette(a, b, 2046)})
R, P, D = pd.DataFrame(ref), pd.DataFrame(prog), pd.DataFrame(dec)
R.to_csv(OUT / "z204_references.csv", index=False); P.to_csv(OUT / "z204_programmes.csv", index=False); D.to_csv(OUT / "z204_dette.csv", index=False)
pd.set_option("display.width", 250)
print(R[R.annee == 2046].round(2).to_string(index=False))
print(P[P.annee == 2046].drop(columns=["annee"]).round(2).to_string(index=False))
print(P[(P.annee == 2036)][["arch", "nu", "prog", "dette_pt", "ecart_relatif_u_ustar", "inflation_pt"]].round(2).to_string(index=False))
print(D.round(1).to_string(index=False))
