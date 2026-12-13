"""D7 — Décomposition de la sensibilité à ρ de l'effet Mélenchon (et Philippe) sur la dette 2046, pE3, R2."""
import pickle, pathlib, numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
T = pickle.load(open(OUT / "d7_trajectoires.pkl", "rb"))
b = T["reference"]
REC = ["cotisations", "tva_etc", "is_", "fp_impots_menages", "fp_autres_recettes"]
DEP = ["prestations", "fp_remunerations_publiques", "fp_conso_publique_hors_remun", "fp_are", "fp_pensions_ajust", "fp_autres_depenses"]


def decomp(a, t=2046, t0=2026):
    yb, ya = b.pib_nominal[t], a.pib_nominal[t]
    r = {"dette_pt": a.dette_pib[t] - b.dette_pib[t]}
    # identité de la dette : D_t = D_{t-1} − solde_t + ajustements (résidu)
    for nom, x in (("a", a), ("b", b)):
        dd = x.dette.diff().loc[t0 + 1:t]
        r[f"ajust_stock_{nom}_%PIB"] = 100 * float((dd + x.solde.loc[t0 + 1:t]).sum()) / yb
    r["effet_numerateur"] = 100 * (a.dette[t] - b.dette[t]) / yb
    r["effet_denominateur"] = 100 * a.dette[t] * (1 / ya - 1 / yb)
    # numérateur : déficits cumulés (euros courants) rapportés au PIB nominal de référence 2046
    sl = slice(t0 + 1, t)
    cum = lambda c: 100 * float((a[c].loc[sl] - b[c].loc[sl]).sum()) / yb  # noqa
    r["recettes_cum"] = -cum("recettes")
    r["depenses_primaires_cum"] = cum("depenses") - cum("interets")
    r["interets_cum"] = cum("interets")
    r["dette_initiale_et_ajust"] = r["effet_numerateur"] - (r["recettes_cum"] + r["depenses_primaires_cum"] + r["interets_cum"])
    for c in REC:
        r["rec_" + c] = -cum(c)
    for c in DEP:
        r["dep_" + c] = cum(c)
    # dénominateur : PIB réel et prix
    r["PIB_reel_%"] = 100 * np.log(a.pib[t] / b.pib[t])
    r["deflateur_%"] = 100 * np.log((ya / a.pib[t]) / (yb / b.pib[t]))
    r["PIB_nominal_%"] = 100 * np.log(ya / yb)
    r["prix_conso_%"] = 100 * np.log(a.pc[t] / b.pc[t])
    r["inflation_moy_ecart_pt"] = 100 * float(np.log(a.pc[t] / a.pc[t0]) - np.log(b.pc[t] / b.pc[t0])) / (t - t0)
    r["denom_part_reel"] = r["effet_denominateur"] * r["PIB_reel_%"] / r["PIB_nominal_%"]
    r["denom_part_prix"] = r["effet_denominateur"] - r["denom_part_reel"]
    r["taux_apparent_ecart_pt"] = float(a.taux_apparent[t] - b.taux_apparent[t])
    r["chomage_pt"] = a.chomage[t] - b.chomage[t]
    r["Zdev_%PIB"] = 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]
    r["Zdev_cum_%PIB"] = 100 * float(((a.supplement_demande_fermeture - b.supplement_demande_fermeture) / b.pib).loc[sl].sum())
    return r


rows = {f"{pn} ρ={rho}": decomp(a) for (k, a) in T.items() if isinstance(k, tuple) for pn, rho in [k]}
D = pd.DataFrame(rows).T
D.round(2).to_csv(OUT / "d7_decomposition.csv")
cols = ["dette_pt", "effet_numerateur", "effet_denominateur", "denom_part_reel", "denom_part_prix", "recettes_cum",
        "depenses_primaires_cum", "interets_cum", "dette_initiale_et_ajust", "PIB_reel_%", "deflateur_%", "prix_conso_%",
        "inflation_moy_ecart_pt", "taux_apparent_ecart_pt", "chomage_pt", "Zdev_%PIB", "Zdev_cum_%PIB"]
print(D[cols].round(2).to_string())
det = [c for c in D.columns if c.startswith(("rec_", "dep_"))]
print(D.loc[[i for i in D.index if i.endswith(("0.1", "0.2", "0.35"))], det].round(2).T.to_string())
# chemins annuels ρ 0,10 et 0,20
for pn in ("melenchon",):
    p = pd.DataFrame({f"{v} ρ={rho}": (100 * np.log(T[(pn, rho)][c] / b[c]) if c != "dette_pib" else T[(pn, rho)][c] - b[c])
                      for rho in (0.1, 0.2) for v, c in (("prix", "pc"), ("PIB", "pib"), ("dette", "dette_pib"))}).loc[2027:2046:3]
    print(p.round(2).to_string())
