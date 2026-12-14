"""Arbitrage Z3b — réconciliation exacte de l'effet de la règle des autres dépenses sur les écarts de dette 2046.
Comparaison, pour chaque programme, de sa trajectoire sous la candidate C1 (a1) et sous le central C0 (a0) ; les
références sont identiques (ancrage), à effort budgétaire identique : Δécart = a1.ratio − a0.ratio.
Identité : Δratio = (D1 − D0)/Y1 + D0·(1/Y1 − 1/Y0) ; D1 − D0 = Σ_t [ΔE_prim + ΔI − ΔR]."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
T = {}
for f in OUT.glob("z322_traj_*.pkl"):
    T.update(pickle.load(open(f, "rb")))
c = T["central"]
rows = []
for cand in ("C1_autres_volume_prix_PIB", "C1s1_investissement_prix_FBCF", "C1s2_transferts_courants_PIB_nominal", "C2_C1_theta05"):
    for p in ("melenchon", "le_pen", "philippe"):
        a0, a1 = T[("C0_central", p)], T[(cand, p)]
        ans = range(2027, 2047); Y1, Y0 = a1.pib_nominal[2046], a0.pib_nominal[2046]
        cum = lambda f: sum(f(a1, t) - f(a0, t) for t in ans) / Y1 * 100  # noqa: E731
        d_autres = cum(lambda x, t: x.fp_autres_depenses[t])
        d_rem = cum(lambda x, t: x.fp_remunerations_publiques[t])
        d_prim = cum(lambda x, t: x.depenses[t] - x.interets[t])
        d_rec = cum(lambda x, t: x.recettes[t])
        d_int = cum(lambda x, t: x.interets[t])
        d_sf = cum(lambda x, t: x.dette[t] - x.dette[t - 1] + x.solde[t])
        denom = 100 * a0.dette[2046] * (1 / Y1 - 1 / Y0)
        total = a1.dette_pib[2046] - a0.dette_pib[2046]
        rows.append({"candidate": cand, "prog": p, "delta_ecart_dette": total,
                     "autres_depenses_nominales": d_autres, "remunerations_publiques": d_rem, "autres_depenses_primaires_second_tour": d_prim - d_autres - d_rem,
                     "recettes_(signe_dette)": -d_rec, "solde_primaire_(signe_dette)": d_prim - d_rec, "interets": d_int, "stock_flux": d_sf,
                     "dette_nominale_Md_2046": (a1.dette[2046] - a0.dette[2046]) / 1e3, "denominateur": denom,
                     "residu": total - (d_prim - d_rec + d_int + d_sf + denom),
                     "autres_dep_prog_vs_ref_nominal_%_C0": 100 * np.log(a0.fp_autres_depenses[2046] / c.fp_autres_depenses[2046]),
                     "autres_dep_prog_vs_ref_nominal_%_C1": 100 * np.log(a1.fp_autres_depenses[2046] / c.fp_autres_depenses[2046]),
                     "autres_dep_reelles_vs_ref_%_C0": 100 * np.log(a0.fp_autres_depenses[2046] / a0.pc[2046] / (c.fp_autres_depenses[2046] / c.pc[2046])),
                     "autres_dep_reelles_vs_ref_%_C1": 100 * np.log(a1.fp_autres_depenses[2046] / a1.pc[2046] / (c.fp_autres_depenses[2046] / c.pc[2046])),
                     "PIB_reel_prog_vs_ref_%_C0": 100 * np.log(a0.pib[2046] / c.pib[2046]), "PIB_reel_a1_vs_a0_%": 100 * np.log(a1.pib[2046] / a0.pib[2046]),
                     "PIB_nominal_a1_vs_a0_%": 100 * np.log(Y1 / Y0)})
R = pd.DataFrame(rows); R.to_csv(OUT / "z323_reconciliation.csv", index=False)
pd.set_option("display.width", 250); print(R.set_index(["candidate", "prog"]).T.round(2).to_string())
# niveaux et écarts des configurations
niv = []
for k, tr in T.items():
    if isinstance(k, tuple) and k[1] == "reference":
        b = tr
        for t in (2036, 2046):
            row = {"configuration": k[0], "annee": t, "ref_dette": b.dette_pib[t], "ref_solde_primaire": 100 * (b.solde[t] + b.interets[t]) / b.pib_nominal[t],
                   "ref_PIB_nominal_Md": b.pib_nominal[t] / 1e3, "ref_chomage": b.chomage[t]}
            for p in ("melenchon", "le_pen", "philippe"):
                a = T[(k[0], p)]
                row.update({f"{p}_dette": a.dette_pib[t] - b.dette_pib[t], f"{p}_PIB_%": 100 * np.log(a.pib[t] / b.pib[t]),
                            f"{p}_solde_primaire": 100 * ((a.solde[t] + a.interets[t]) / a.pib_nominal[t] - (b.solde[t] + b.interets[t]) / b.pib_nominal[t]),
                            f"{p}_dette_nominale_%": 100 * np.log(a.dette[t] / b.dette[t])})
            niv.append(row)
N = pd.DataFrame(niv).sort_values(["configuration", "annee"]); N.to_csv(OUT / "z323_configurations.csv", index=False)
print(N[N.annee == 2046].round(2).to_string(index=False))
