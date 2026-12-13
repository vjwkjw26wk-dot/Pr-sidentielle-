"""Analyse des trajectoires de a202 (aucune simulation, aucune modification). Écrit resultats/a204_*.csv."""
import pathlib, pickle
import numpy as np, pandas as pd
R = pathlib.Path(__file__).parent / "resultats"
T = pickle.load(open(R / "a202_traj.pkl", "rb"))
PROG = ["melenchon", "le_pen", "philippe"]
OKUN, RHO = 1.5, 0.20


def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)


# 1. mécanique de Z (choc de demande et d'offre) : écart de chômage au u* (écart à la référence), Z, part fermée
rows = []
for ch in ("G+1pt", "prod+1%"):
    e, f, b = T["pG2|endogene"][ch], T["pG2|figee"][ch], T["pG2|endogene"]["reference"]
    for t in range(2027, 2048):
        ge = (e.chomage[t] - us(e)[t]) - (b.chomage[t] - us(b)[t]); gf = (f.chomage[t] - us(f)[t]) - (b.chomage[t] - us(b)[t])
        z = 100 * (e.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]
        zp = 100 * (e.supplement_demande_fermeture[t - 1] - b.supplement_demande_fermeture[t - 1]) / b.pib[t - 1]
        gp = (e.chomage[t - 1] - us(e)[t - 1]) - (b.chomage[t - 1] - us(b)[t - 1])
        rows.append({"choc": ch, "annee": t, "ecart_u_ustar_endogene": ge, "ecart_u_ustar_fige": gf,
                     "part_fermee": 1 - ge / gf if abs(gf) > 1e-6 else np.nan, "Z_%PIB": z,
                     "dZ_observe": z - zp, "dZ_formule_rho_okun_g": RHO * OKUN * gp})
M = pd.DataFrame(rows); M.to_csv(R / "a204_mecanique_Z.csv", index=False)


# 2. décomposition exacte de l'effet de Z sur la dette (endogène − figé), conventions de l802
def decomp(a, b):
    cum = dict(rec_induites=0, rec_taux=0, dep_chomage=0, dep_indexation=0, dep_direct=0, int_stock=0, int_taux=0, sf=0)
    out = {}
    for t in [x for x in a.index if x >= 2026]:
        dY = a.pib_nominal[t] / b.pib_nominal[t] - 1; drec = a.recettes[t] - b.recettes[t]; ri = b.recettes[t] * dY
        dpa, dpb = a.depenses[t] - a.interets[t], b.depenses[t] - b.interets[t]
        dch = a.fp_are[t] - b.fp_are[t]; dind = (dpb - b.fp_are[t]) * (a.pc[t] / b.pc[t] - 1)
        ist = b.interets[t] / b.dette[t - 1] * (a.dette[t - 1] - b.dette[t - 1])
        cum["rec_induites"] -= ri; cum["rec_taux"] -= drec - ri; cum["dep_chomage"] += dch; cum["dep_indexation"] += dind
        cum["dep_direct"] += (dpa - dpb) - dch - dind; cum["int_stock"] += ist; cum["int_taux"] += (a.interets[t] - b.interets[t]) - ist
        cum["sf"] += (a.dette[t] - a.dette[t - 1] + a.solde[t]) - (b.dette[t] - b.dette[t - 1] + b.solde[t])
        Ya = a.pib_nominal[t]
        c = {k: 100 * v / Ya for k, v in cum.items()}
        c["denominateur_PIB"] = 100 * b.dette[t] * (1 / Ya - 1 / b.pib_nominal[t])
        c["ecart_initial"] = 100 * (a.dette[2025] - b.dette[2025]) / Ya
        out[t] = {"ecart": a.dette_pib[t] - b.dette_pib[t], **c, "residu": a.dette_pib[t] - b.dette_pib[t] - sum(c.values())}
    return out


rows = []
for p in PROG:
    d = decomp(T["pG2|endogene"][p], T["pG2|figee"][p])
    for t in (2030, 2036, 2046):
        rows.append({"programme": p, "annee": t, **d[t]})
DZ = pd.DataFrame(rows); DZ.to_csv(R / "a204_decomposition_dette_Z.csv", index=False)

# 3. canal comptable : pG2 (Z consommation taxée) / pG2_zf (60/40 sans capital) / neutralité fiscale ex post
PART_D2_CONSO = 0.41
rows = []
for cle, part_c in (("pG2|endogene", 1.0), ("pG2_zf|endogene", 0.6)):
    b = T[cle]["reference"]
    for p in PROG:
        a = T[cle][p]
        cum = 0.0
        for t in range(2026, 2048):
            # TVA et impôts sur les produits assis sur la consommation de fermeture (écart à la référence) : taux apparent
            # D2 × part consommation de D2 rapporté à la consommation nominale (approximation au premier ordre)
            tau = PART_D2_CONSO * b.tva_etc[t] / (b.c[t] * b.pc[t])
            dz = (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) * part_c * a.pc[t]
            i_app = b.interets[t] / b.dette[t - 1]
            cum = cum * (1 + i_app) + tau * dz
            if t in (2036, 2046):
                rows.append({"canal": cle.split("|")[0], "programme": p, "annee": t, "dette_pt": a.dette_pib[t] - b.dette_pib[t],
                             "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "emploi_k": a.emploi[t] - b.emploi[t],
                             "Z_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t],
                             "solde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
                             "fiscalite_directe_Z_cumulee_pt": 100 * cum / a.pib_nominal[t],
                             "dette_sans_incidence_fiscale_pt": a.dette_pib[t] - b.dette_pib[t] + 100 * cum / a.pib_nominal[t]})
pd.DataFrame(rows).to_csv(R / "a204_canal_comptable.csv", index=False)

# 4. matrice de robustesse (2036, 2046) : niveaux absolus, écarts, classement
rows = []
for cle in ("pG2|endogene", "pG2|figee", "pG2_b|endogene", "pG2_b|figee", "pG2_zf|endogene"):
    b = T[cle]["reference"]
    for t in (2036, 2046):
        g = {p: T[cle][p].dette_pib[t] - b.dette_pib[t] for p in PROG}
        y = {p: 100 * np.log(T[cle][p].pib[t] / b.pib[t]) for p in PROG}
        rows.append({"hypothese": cle, "annee": t, "dette_reference_%PIB": b.dette_pib[t],
                     **{f"dette_ecart_{p}": g[p] for p in PROG}, **{f"dette_niveau_{p}": b.dette_pib[t] + g[p] for p in PROG},
                     **{f"PIB_ecart_{p}": y[p] for p in PROG},
                     "classement_dette": " > ".join(sorted(PROG, key=lambda p: -g[p])),
                     "classement_PIB": " > ".join(sorted(PROG, key=lambda p: -y[p]))})
pd.DataFrame(rows).to_csv(R / "a204_robustesse.csv", index=False)

# 5. capacités
rows = []
c0 = T["pG2|endogene"]
for cle in ("pG2|mu_import_0.5", "pG2|mu_import_1.0", "pG2|kappa_prix_0.20"):
    b, b0 = T[cle]["reference"], c0["reference"]
    for p in PROG + ["G+1pt"]:
        a, a0 = T[cle][p], c0[p]
        for t in (2030, 2046):
            rows.append({"sensibilite": cle.split("|")[1], "choc": p, "annee": t,
                         "dPIB_%": 100 * np.log(a.pib[t] / b.pib[t]) - 100 * np.log(a0.pib[t] / b0.pib[t]),
                         "dprix_%": 100 * np.log(a.pc[t] / b.pc[t]) - 100 * np.log(a0.pc[t] / b0.pc[t]),
                         "dsolde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t])
                         - 100 * (a0.solde_exterieur[t] / a0.pib_nominal[t] - b0.solde_exterieur[t] / b0.pib_nominal[t]),
                         "ddette_pt": (a.dette_pib[t] - b.dette_pib[t]) - (a0.dette_pib[t] - b0.dette_pib[t]),
                         "reference_dette_change_pt": b.dette_pib[t] - b0.dette_pib[t]})
pd.DataFrame(rows).to_csv(R / "a204_capacites.csv", index=False)
print("ok")
