"""Mandat complémentaire Z — décomposition des effets (R2, 2046 et 2036) : (1) suppression de Z (central → B0) ;
(2) paramètre A (B0 → B1, B_bas, B_haut, B2) ; et architecture A (central → A1). Variables réelles et nominales,
recettes par catégorie, dépenses, et décomposition exacte de l'écart de dette (identité de L8-02 : dénominateur,
recettes induites / taux de prélèvement, indexation, chômage, dépenses directes, intérêts stock / taux).
Contrôle : résidu comptable S12 (c_commun.residu_s12) et somme des contributions de dette."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import residu_s12
OUT = pathlib.Path(__file__).parent / "resultats"
T = pickle.load(open(OUT / "z105_traj_ref.pkl", "rb"))["traj"]
def dette(a, b, T_):
    cum = dict.fromkeys(("rec_induites", "rec_taux", "dep_chomage", "dep_indexation", "dep_direct", "int_stock", "int_taux", "stock_flux"), 0.0)
    for t in [t for t in a.index if 2026 <= t <= T_]:
        sf_a = a.dette[t] - a.dette[t - 1] + a.solde[t]; sf_b = b.dette[t] - b.dette[t - 1] + b.solde[t]
        dY = a.pib_nominal[t] / b.pib_nominal[t] - 1; drec = a.recettes[t] - b.recettes[t]; rec_ind = b.recettes[t] * dY
        dpa, dpb = a.depenses[t] - a.interets[t], b.depenses[t] - b.interets[t]; dch = a.fp_are[t] - b.fp_are[t]
        dind = (dpb - b.fp_are[t]) * (a.pc[t] / b.pc[t] - 1); i_stock = b.interets[t] / b.dette[t - 1] * (a.dette[t - 1] - b.dette[t - 1])
        cum["rec_induites"] -= rec_ind; cum["rec_taux"] -= drec - rec_ind; cum["dep_chomage"] += dch; cum["dep_indexation"] += dind
        cum["dep_direct"] += (dpa - dpb) - dch - dind; cum["int_stock"] += i_stock; cum["int_taux"] += (a.interets[t] - b.interets[t]) - i_stock
        cum["stock_flux"] += sf_a - sf_b
    out = {k: 100 * v / a.pib_nominal[T_] for k, v in cum.items()}
    out["denominateur"] = 100 * b.dette[T_] * (1 / a.pib_nominal[T_] - 1 / b.pib_nominal[T_])
    out["total"] = 100 * (a.dette[T_] / a.pib_nominal[T_] - b.dette[T_] / b.pib_nominal[T_])
    out["residu"] = out["total"] - sum(v for k, v in out.items() if k != "total")
    return out
def reel(a, b, t):
    lg = lambda x, y: 100 * np.log(x / y)  # noqa: E731
    w_r = lg(a.salaire[t] / a.pc[t], b.salaire[t] / b.pc[t])
    return {"salaire_nominal_%": lg(a.salaire[t], b.salaire[t]), "prix_conso_%": lg(a.pc[t], b.pc[t]),
            "deflateur_PIB_%": lg(a.pib_nominal[t] / a.pib[t], b.pib_nominal[t] / b.pib[t]), "salaire_reel_%": w_r,
            "emploi_%": lg(a.emploi[t], b.emploi[t]), "emploi_k": a.emploi[t] - b.emploi[t], "chomage_pt": a.chomage[t] - b.chomage[t],
            "masse_salariale_reelle_%": w_r + lg(a.emploi[t], b.emploi[t]), "RDB_reel_%": lg(a.rdb[t] / a.pc[t], b.rdb[t] / b.pc[t]),
            "conso_%": lg(a.c[t] + a.conso_fermeture[t], b.c[t] + b.conso_fermeture[t]), "conso_comportementale_%": lg(a.c[t], b.c[t]),
            "export_%": lg(a.x[t], b.x[t]), "import_%": lg(a.m[t], b.m[t]), "PIB_reel_%": lg(a.pib[t], b.pib[t]), "PIB_nominal_%": lg(a.pib_nominal[t], b.pib_nominal[t]),
            "solde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
            "recettes_%": lg(a.recettes[t], b.recettes[t]), "tva_etc_%": lg(a.tva_etc[t], b.tva_etc[t]), "cotisations_%": lg(a.cotisations[t], b.cotisations[t]),
            "impots_menages_%": lg(a.fp_impots_menages[t], b.fp_impots_menages[t]), "IS_%": lg(a.is_[t], b.is_[t]),
            "depenses_primaires_%": lg(a.depenses[t] - a.interets[t], b.depenses[t] - b.interets[t]), "prestations_%": lg(a.prestations[t], b.prestations[t]),
            "ARE_%": lg(a.fp_are[t], b.fp_are[t]), "interets_%": lg(a.interets[t], b.interets[t]),
            "recettes_pt_PIB": 100 * (a.recettes[t] / a.pib_nominal[t] - b.recettes[t] / b.pib_nominal[t]),
            "depenses_primaires_pt_PIB": 100 * ((a.depenses[t] - a.interets[t]) / a.pib_nominal[t] - (b.depenses[t] - b.interets[t]) / b.pib_nominal[t]),
            "residu_S12_ecart": float(residu_s12(a)[t] - residu_s12(b)[t])}
PAIRES = [("suppression_Z", "B0_sansZ", "central"), ("gamma066_sansZ", "B1_gamma066", "B0_sansZ"), ("gamma040_sansZ", "B_bas_gamma040", "B0_sansZ"),
          ("gamma100_sansZ", "B_haut_gamma100", "B0_sansZ"), ("PW_sansZ", "B2_PW", "B0_sansZ"), ("gamma066_avecZ", "A1_gamma066", "central"),
          ("PW_avecZ", "A2_PW", "central"), ("total_B1_vs_central", "B1_gamma066", "central")]
rows, dec = [], []
for t in (2036, 2046):
    for nom, a, b in PAIRES:
        rows.append({"effet": nom, "annee": t, **reel(T[a], T[b], t)})
        dec.append({"effet": nom, "annee": t, **dette(T[a], T[b], t)})
R, Dd = pd.DataFrame(rows), pd.DataFrame(dec)
niv = pd.DataFrame([{"conf": k, "dette_2046": T[k].dette_pib[2046], "dette_2036": T[k].dette_pib[2036], "Z_%PIB_2046": 100 * T[k].supplement_demande_fermeture[2046] / T[k].pib[2046],
                     "ecart_production_2046": T[k].ecart_production[2046], "chomage_2046": T[k].chomage[2046], "inflation_moy_2027_2046": 100 * np.log(T[k].pc[2046] / T[k].pc[2026]) / 20,
                     "taux_epargne_2046": T[k].taux_epargne[2046]} for k in T])
R.to_csv(OUT / "z106_effets.csv", index=False); Dd.to_csv(OUT / "z106_dette.csv", index=False); niv.to_csv(OUT / "z106_niveaux.csv", index=False)
pd.set_option("display.width", 250)
print(niv.round(2).to_string(index=False))
print(R[R.annee == 2046].set_index("effet").T.round(2).to_string())
print(Dd[Dd.annee == 2046].set_index("effet").T.round(2).to_string())
