"""L6-01 — décomposition du coût budgétaire des mesures de prélèvements (points de PIB de la variante, écart à la référence)."""
import sys, pathlib, pickle
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
f = sys.argv[1] if len(sys.argv) > 1 else "l601_resultats_pG1.pkl"
R = pickle.load(open(OUT / f, "rb")); b = R["_reference"]
REC = ["cotisations", "fp_impots_menages", "tva_etc", "is_", "fp_autres_recettes"]
DEP = ["fp_remunerations_publiques", "fp_conso_publique_hors_remun", "fp_are", "fp_prestations_base", "fp_pensions_ajust",
       "fp_autres_depenses"]
cles = sys.argv[2:] or ["M08_cotis_employeurs_-10Md", "M12_CSG_activite_-1pt"]
rows = []
for k in cles:
    a = R[k]["traj"]
    for t in (2028, 2030, 2036, 2046):
        pa, pb = a.pib_nominal[t], b.pib_nominal[t]
        d = {c: 100 * (a[c][t] / pa - b[c][t] / pb) for c in REC + DEP}
        d.update({"recettes": 100 * (a.recettes[t] / pa - b.recettes[t] / pb),
                  "dep_primaires": 100 * ((a.depenses[t] - a.interets[t]) / pa - (b.depenses[t] - b.interets[t]) / pb),
                  "solde_primaire": 100 * ((a.solde[t] + a.interets[t]) / pa - (b.solde[t] + b.interets[t]) / pb),
                  "emploi_k": a.emploi[t] - b.emploi[t], "chomage_pt": a.chomage[t] - b.chomage[t],
                  "salaire_brut_%": 100 * np.log(a.salaire[t] / b.salaire[t]), "prix_%": 100 * np.log(a.pc[t] / b.pc[t]),
                  "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
                  "PIB_vol_%": 100 * np.log(a.pib[t] / b.pib[t]), "PIB_nom_%": 100 * np.log(pa / pb),
                  "conso_%": 100 * np.log(a.c[t] / b.c[t])})
        rows.append({"mesure": k, "annee": t, **d})
D = pd.DataFrame(rows)
D.to_csv(OUT / "l604_decomposition.csv", index=False)
pd.set_option("display.width", 250)
print(D.set_index(["mesure", "annee"]).T.round(3).to_string())
