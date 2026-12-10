"""Chantier Z1 — mission 2 : pourquoi l'effet de Mélenchon sur la dette 2046 change de signe entre p10 (Zdev hors
comptes) et p12 (Zdev en exportations nettes). Décomposition comptable exacte de l'écart de ratio de dette :
    d_a − d_b = (D_a − D_b)/Y_a + D_b (1/Y_a − 1/Y_b)
    D_a − D_b = Σ_{2027..2046} [Δdépenses − Δrecettes] (+ ajustement stock-flux, contrôlé)
Recettes par assiette (TVA et impôts sur les produits, impôts courants des ménages, IS, cotisations, autres), dépenses
(rémunérations publiques, consommation publique hors rémunérations, prestations, intérêts, autres) ; le terme de
dénominateur est partagé entre volume et prix au prorata des logs. Toutes les contributions en points de PIB 2046 de la
variante. Sortie : resultats/z1_dette.csv / .md"""
import numpy as np
import pandas as pd
import z1_commun as Z
import m23_regimes as G

REC = {"TVA et impôts sur les produits": "tva_etc", "Impôts courants des ménages (IR, CSG…)": "fp_impots_menages",
       "IS": "is_", "Cotisations": "cotisations", "Autres recettes (∝ PIB nominal)": "fp_autres_recettes"}
DEP = {"Rémunérations publiques": "fp_remunerations_publiques", "Conso. publique hors rémunérations": "fp_conso_publique_hors_remun",
       "Prestations (pensions, ARE…)": "prestations", "Intérêts": "interets", "Autres dépenses (∝ PIB nominal)": "fp_autres_depenses"}
T1 = 2046


def decomposer(a, b, t1=T1, t0=2027):
    ans = list(range(t0, t1 + 1))
    Ya, Yb = float(a.pib_nominal[t1]), float(b.pib_nominal[t1])
    out = {}
    for nom, c in REC.items():
        out["R: " + nom] = -float((a[c][ans] - b[c][ans]).sum()) / Ya * 100
    out["R: résidu (calage)"] = -float(((a.recettes - b.recettes)[ans] - sum((a[c] - b[c])[ans] for c in REC.values())).sum()) / Ya * 100
    for nom, c in DEP.items():
        out["D: " + nom] = float((a[c][ans] - b[c][ans]).sum()) / Ya * 100
    out["D: résidu (calage)"] = float(((a.depenses - b.depenses)[ans] - sum((a[c] - b[c])[ans] for c in DEP.values())).sum()) / Ya * 100
    dD = float(a.dette[t1] - b.dette[t1])
    out["Stock-flux et dette initiale"] = dD / Ya * 100 - sum(out.values())
    den = float(b.dette[t1]) * (1 / Ya - 1 / Yb) * 100
    lv, lp = np.log(float(a.pib[t1] / b.pib[t1])), np.log(Ya / Yb) - np.log(float(a.pib[t1] / b.pib[t1]))
    out["Dénominateur : volume du PIB"] = den * lv / (lv + lp)
    out["Dénominateur : prix du PIB"] = den * lp / (lv + lp)
    out["TOTAL (écart de ratio de dette)"] = float(a.dette_pib[t1] - b.dette_pib[t1])
    out["contrôle (somme − total)"] = sum(v for k, v in out.items() if not k.startswith("TOTAL")) - out["TOTAL (écart de ratio de dette)"]
    return out


def bases(a, b, t1=T1):
    """Assiettes et grandeurs explicatives (écarts variante − référence)."""
    lg = Z.lg
    return {"PIB volume %": lg(a.pib[t1], b.pib[t1]), "PIB nominal %": lg(a.pib_nominal[t1], b.pib_nominal[t1]),
            "Prix conso %": lg(a.pc[t1], b.pc[t1]), "Conso ménages volume %": lg(a.c[t1], b.c[t1]),
            "Conso ménages nominale %": lg(a.c[t1] * a.pc[t1], b.c[t1] * b.pc[t1]),
            "Emploi (k)": float(a.emploi[t1] - b.emploi[t1]), "Salaire nominal %": lg(a.salaire[t1], b.salaire[t1]),
            "Exportations volume %": lg(a.x[t1], b.x[t1]), "Importations volume %": lg(a.m[t1], b.m[t1]),
            "Zdev % PIB": 100 * float(a.supplement_demande_fermeture[t1] - b.supplement_demande_fermeture[t1]) / float(b.pib[t1]),
            "Solde extérieur pt PIB": 100 * float(a.solde_exterieur[t1] / a.pib_nominal[t1] - b.solde_exterieur[t1] / b.pib_nominal[t1]),
            "Taux apparent pt": float(a.taux_apparent[t1] - b.taux_apparent[t1]),
            "OAT pt": float(a.mon_oat[t1] - b.mon_oat[t1]) if "mon_oat" in a else float("nan")}


if __name__ == "__main__":
    progs = Z.programmes()
    sel = {"melenchon": progs["melenchon"]}
    res, bs = {}, {}
    for conf in ("p10", "p12"):
        _, tr = Z.executer(conf, sel, annees=[T1], garder=True)
        res[conf] = decomposer(tr["melenchon"], tr["reference"])
        bs[conf] = bases(tr["melenchon"], tr["reference"])
        for t in (2031, 2036):
            res[f"{conf}_{t}"] = decomposer(tr["melenchon"], tr["reference"], t1=t)
    df = pd.DataFrame(res); df["p12 − p10 (2046)"] = df["p12"] - df["p10"]
    db = pd.DataFrame(bs); db["p12 − p10"] = db["p12"] - db["p10"]
    df.to_csv(Z.OUT / "z1_dette.csv"); db.to_csv(Z.OUT / "z1_dette_bases.csv")
    L = ["# Z1 — Mélenchon : décomposition comptable de l'effet sur la dette, p10 contre p12 (R2 centrale)", "",
         "Contributions à l'écart de ratio de dette (points de PIB de l'année), cumul 2027-année ; recettes : signe + = moins de recettes.", "",
         "| Poste | " + " | ".join(df.columns) + " |", "|---|" + "---|" * len(df.columns)]
    for k, x in df.iterrows():
        L.append(f"| {k} | " + " | ".join(f"{v:+.2f}" for v in x) + " |")
    L += ["", "## Assiettes et grandeurs, 2046", "", "| Grandeur | p10 | p12 | p12 − p10 |", "|---|---|---|---|"]
    for k, x in db.iterrows():
        L.append(f"| {k} | " + " | ".join(f"{v:+.2f}" for v in x) + " |")
    (Z.OUT / "z1_dette.md").write_text("\n".join(L)); print("\n".join(L))
