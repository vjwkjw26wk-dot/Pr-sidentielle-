"""Phase G — données complémentaires des figures du rapport (depuis les trajectoires g01, non versionnées) :
décomposition de l'écart de dette (euros / dénominateur / intérêts), séries de lecture B, Zdev. Sorties versionnées."""
import pathlib, pickle
import numpy as np, pandas as pd
D = pathlib.Path(__file__).parent / "resultats"; O = pathlib.Path(__file__).parent / "rapport_materiaux"
T = pickle.load(open(D / "g01_A1.pkl", "rb")); b = T["reference"]; rows = []
for p in ("melenchon", "le_pen", "philippe"):
    a = T[p]
    for t in range(2027, 2048):
        eur = 100 * (a.dette[t] - b.dette[t]) / b.pib_nominal[t]
        den = 100 * a.dette[t] * (1 / a.pib_nominal[t] - 1 / b.pib_nominal[t])
        dint = sum(a.interets[s] - b.interets[s] for s in range(2027, t + 1)) * 100 / b.pib_nominal[t]
        rows.append({"programme": p, "annee": t, "total": a.dette_pib[t] - b.dette_pib[t], "euros_hors_interets": eur - dint,
                     "interets_cumules": dint, "denominateur": den,
                     "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]})
pd.DataFrame(rows).to_csv(O / "f_dette_decomposition.csv", index=False, float_format="%.3f")
B = pickle.load(open(D / "g01_V_B.pkl", "rb")); rows = []
for p in ("melenchon", "le_pen", "philippe"):
    for t in range(2027, 2048):
        rows.append({"programme": p, "annee": t, "effort_objectif": float(B[p].impose_effort_objectif[t]), "solde_B": float(B[p].solde_pib[t]),
                     "solde_A": float(T[p].solde_pib[t]), "PIB_B_%": 100 * np.log(B[p].pib[t] / B["reference"].pib[t])})
pd.DataFrame(rows).to_csv(O / "f_lecture_B.csv", index=False, float_format="%.3f")
print("ok")
