"""Décomposition exacte de l'écart de dette (points de PIB) entre chaque programme et la référence, R2, pG2.
Conventions (identité de M8 en projection : D_t = D_{t-1} − solde_t, ajustement stock-flux nul après 2026, recalculé ici) :
  écart_T = (D^a_T − D^b_T)/Y^a_T + D^b_T (1/Y^a_T − 1/Y^b_T)
  - second terme : effet du PIB nominal (dénominateur) ;
  - premier terme : cumul 2026-T des écarts annuels de flux, rapportés au PIB nominal de la variante en T :
      recettes (−), dépenses primaires (+), intérêts (+), ajustement stock-flux (+) ;
    intérêts = effet de stock (taux apparent de la référence × écart de dette de début d'année : « boule de neige »)
             + effet de taux (écart de taux apparent × dette de la variante) ;
    recettes = induites (recettes de la référence × variation du PIB nominal : taux de prélèvement constant)
             + taux de prélèvement (le reste : mesures et changements de composition) ;
    dépenses primaires = allocations chômage (induites) + indexation (dépenses de la référence hors chômage × écart de
             prix à la consommation : induites) + le reste (mesures et volumes : direct).
  La somme des contributions est égale à l'écart simulé (contrôle : colonne residu).
Usage : l802_decomposition_dette.py [conf]"""
import sys, pathlib, pickle
import numpy as np, pandas as pd
RAC = pathlib.Path(__file__).resolve().parents[3]
conf = sys.argv[1] if len(sys.argv) > 1 else "pG2"
T = pickle.load(open(RAC / "labo/fiches/D8/resultats" / f"d8_traj_{conf}.pkl", "rb"))
b = T[(conf, "reference")]
rows = []
for pn in ("melenchon", "le_pen", "philippe"):
    a = T[(conf, pn)]
    ans = [t for t in a.index if t >= 2026]
    cum = {k: 0.0 for k in ("rec_induites", "rec_taux", "dep_chomage", "dep_indexation", "dep_direct", "int_stock",
                             "int_taux", "stock_flux")}
    for t in ans:
        sf_a = a.dette[t] - a.dette[t - 1] + a.solde[t]
        sf_b = b.dette[t] - b.dette[t - 1] + b.solde[t]
        dY = a.pib_nominal[t] / b.pib_nominal[t] - 1
        drec = a.recettes[t] - b.recettes[t]
        rec_ind = b.recettes[t] * dY
        dpa, dpb = a.depenses[t] - a.interets[t], b.depenses[t] - b.interets[t]
        dch = a.fp_are[t] - b.fp_are[t]
        dind = (dpb - b.fp_are[t]) * (a.pc[t] / b.pc[t] - 1)
        ib = b.interets[t] / b.dette[t - 1]
        i_stock = ib * (a.dette[t - 1] - b.dette[t - 1])
        cum["rec_induites"] -= rec_ind; cum["rec_taux"] -= drec - rec_ind
        cum["dep_chomage"] += dch; cum["dep_indexation"] += dind; cum["dep_direct"] += (dpa - dpb) - dch - dind
        cum["int_stock"] += i_stock; cum["int_taux"] += (a.interets[t] - b.interets[t]) - i_stock
        cum["stock_flux"] += sf_a - sf_b
        Ya = a.pib_nominal[t]
        ecart = a.dette_pib[t] - b.dette_pib[t]
        d0 = 100 * (a.dette[ans[0] - 1] - b.dette[ans[0] - 1]) / Ya
        contr = {k: 100 * v / Ya for k, v in cum.items()}
        contr["ecart_initial"] = d0
        contr["denominateur_PIB"] = 100 * b.dette[t] * (1 / Ya - 1 / b.pib_nominal[t])
        s = sum(contr.values())
        rows.append({"programme": pn, "annee": int(t), "ecart_dette_pt": ecart, **contr, "residu": ecart - s})
D = pd.DataFrame(rows)
out = RAC / "labo/fiches/L8/resultats" / f"l802_decomposition_dette_{conf}.csv"; D.to_csv(out, index=False)
pd.set_option("display.width", 230)
print("résidu max :", D.residu.abs().max())
print(D[D.annee.isin([2030, 2036, 2046])].drop(columns=["residu"]).round(1).to_string(index=False))
