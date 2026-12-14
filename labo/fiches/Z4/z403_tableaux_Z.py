"""Mandat Z4 — tableaux comparatifs des formulations de Z (z401) : références (niveaux, 2036 et 2046) et programmes
(écarts à la référence de la même formulation), avec séparation des effets directs (taux de prélèvement, dépenses
directes) et induits (recettes induites, indexation, chômage, intérêts, dénominateur) de l'écart de dette (identité L8-02)."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
src = open(RAC / "labo/fiches/Z1/z106_decomposition.py").read().split("PAIRES =")[0].replace('T = pickle.load(open(OUT / "z105_traj_ref.pkl", "rb"))["traj"]', "")
ns = {"__file__": str(RAC / "labo/fiches/Z1/z106_decomposition.py")}; exec(src, ns); dette = ns["dette"]
T = {}
for f in sorted(OUT.glob("z401_traj_*.pkl")):
    T.update(pickle.load(open(f, "rb")))
F0 = T[("F0_Z_historique", "reference")]
FORMS = sorted({k[0] for k in T if isinstance(k, tuple)})
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
def ind(x, t):
    return {"Z_%PIB": 100 * x.supplement_demande_fermeture[t] / x.pib[t], "conso_totale": x.c[t] + x.conso_fermeture[t], "taux_epargne": x.taux_epargne[t],
            "emploi_k": x.emploi[t], "chomage": x.chomage[t], "u_star": us(x)[t], "prix": x.pc[t], "salaire": x.salaire[t], "pib": x.pib[t], "pib_nominal": x.pib_nominal[t],
            "recettes_%PIB": 100 * x.recettes[t] / x.pib_nominal[t], "depenses_%PIB": 100 * x.depenses[t] / x.pib_nominal[t], "solde_%PIB": x.solde_pib[t], "dette": x.dette_pib[t]}
ref, prog = [], []
for F in FORMS:
    b = T[(F, "reference")]
    for t in (2036, 2046):
        i, i0 = ind(b, t), ind(F0, t)
        ref.append({"formulation": F, "annee": t, "Z_%PIB": i["Z_%PIB"], "PIB_reel_vs_F0_%": 100 * np.log(i["pib"] / i0["pib"]),
                    "PIB_nominal_vs_F0_%": 100 * np.log(i["pib_nominal"] / i0["pib_nominal"]), "conso_vs_F0_%": 100 * np.log(i["conso_totale"] / i0["conso_totale"]),
                    "taux_epargne": i["taux_epargne"], "emploi_vs_F0_k": i["emploi_k"] - i0["emploi_k"], "chomage": i["chomage"], "u_moins_ustar": i["chomage"] - i["u_star"],
                    "prix_vs_F0_%": 100 * np.log(i["prix"] / i0["prix"]), "salaire_reel_vs_F0_%": 100 * np.log(i["salaire"] / i["prix"] / (i0["salaire"] / i0["prix"])),
                    "recettes_%PIB": i["recettes_%PIB"], "depenses_%PIB": i["depenses_%PIB"], "solde_%PIB": i["solde_%PIB"], "dette": i["dette"]})
        for p in ("melenchon", "le_pen", "philippe"):
            a = T[(F, p)]; ia, ib = ind(a, t), ind(b, t)
            row = {"formulation": F, "prog": p, "annee": t, "Zdev_%PIB": ia["Z_%PIB"] * a.pib[t] / b.pib[t] - ib["Z_%PIB"],
                   "PIB_reel_%": 100 * np.log(ia["pib"] / ib["pib"]), "PIB_nominal_%": 100 * np.log(ia["pib_nominal"] / ib["pib_nominal"]),
                   "conso_%": 100 * np.log(ia["conso_totale"] / ib["conso_totale"]), "taux_epargne_pt": ia["taux_epargne"] - ib["taux_epargne"],
                   "emploi_k": ia["emploi_k"] - ib["emploi_k"], "chomage_pt": ia["chomage"] - ib["chomage"], "du_star": ia["u_star"] - ib["u_star"],
                   "prix_%": 100 * np.log(ia["prix"] / ib["prix"]), "salaire_reel_%": 100 * np.log(ia["salaire"] / ia["prix"] / (ib["salaire"] / ib["prix"])),
                   "recettes_pt": ia["recettes_%PIB"] - ib["recettes_%PIB"], "depenses_pt": ia["depenses_%PIB"] - ib["depenses_%PIB"],
                   "solde_pt": ia["solde_%PIB"] - ib["solde_%PIB"], "dette_pt": ia["dette"] - ib["dette"]}
            if t == 2046:
                d = dette(a, b, 2046)
                row.update({"dette_effets_directs": d["rec_taux"] + d["dep_direct"], "dette_effets_induits": d["rec_induites"] + d["dep_indexation"] + d["dep_chomage"]
                            + d["int_stock"] + d["int_taux"] + d["denominateur"] + d["stock_flux"], "dont_recettes_induites": d["rec_induites"],
                            "dont_interets": d["int_stock"] + d["int_taux"], "dont_denominateur": d["denominateur"], "residu": d["residu"]})
            prog.append(row)
R, Pp = pd.DataFrame(ref), pd.DataFrame(prog)
R.to_csv(OUT / "z403_references.csv", index=False); Pp.to_csv(OUT / "z403_programmes.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
print(R[R.annee == 2046].round(2).to_string(index=False))
print(Pp[Pp.annee == 2046].drop(columns=["annee"]).round(2).to_string(index=False))
print(Pp[Pp.annee == 2036][["formulation", "prog", "Zdev_%PIB", "PIB_reel_%", "chomage_pt", "du_star", "prix_%", "dette_pt"]].round(2).to_string(index=False))
