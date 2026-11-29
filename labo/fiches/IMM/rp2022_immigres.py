"""Stock d'immigrés au recensement 2022 (fichier détail, licence ouverte) : effectifs, activité, emploi, diplôme,
logement et territoires selon la durée de séjour (ANARR : < 5 ans, 5-9, 10-19, 20 ans ou plus), le sexe et l'âge.
Sert à contrôler les courbes d'intégration de m29 (coupe transversale : effets de durée et de cohorte confondus).

Sortie : labo/fiches/IMM/rp2022_immigres.csv et rp2022_synthese.md
Usage : python3 labo/fiches/IMM/rp2022_immigres.py
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

R = pathlib.Path(__file__).resolve().parents[3]
F = R / "data" / "raw" / "insee_rp2022_indreg.parquet"
OUT = pathlib.Path(__file__).parent
COLS = ["IMMI", "INAT", "NATC", "ANARR", "AGEREV", "SEXE", "TACT", "DIPL", "HLML", "STOCD", "REGION", "IPONDI"]


def agreger():
    """Agrégation par groupe de lignes (17,5 M d'individus) : sommes de poids par cellule, sans tout charger."""
    pf = pq.ParquetFile(F)
    cell = []
    for i in range(pf.num_row_groups):
        d = pf.read_row_group(i, columns=COLS).to_pandas()
        for c in COLS[:-1]:
            d[c] = d[c].astype(str).str.replace("\u200c", "", regex=False)
        d["age"] = pd.to_numeric(d.AGEREV, errors="coerce")
        d["w"] = pd.to_numeric(d.IPONDI, errors="coerce")
        d["groupe"] = np.where(d.IMMI == "1", "immigre", "non_immigre")
        d["duree"] = d.ANARR.map({"0": "<5", "1": "5-9", "2": "10-19", "3": "20-29", "4": "30+", "5": "30+", "6": "30+",
                                  "7": "30+", "8": "30+", "9": "non_declare"}).fillna("ne_en_France")
        d["classe_age"] = pd.cut(d.age, [0, 15, 25, 40, 55, 65, 75, 121], right=False).astype(str)
        d["etranger_hors_ue"] = ((d.INAT == "21") & (d.NATC != "2")).astype(int)
        for k, cond in (("actif", d.TACT.isin(["11", "12"])), ("emploi", d.TACT == "11"), ("etudiant", d.TACT == "22"),
                        ("hlm", d.HLML == "1"), ("sup", d.DIPL.isin(["16", "17", "18", "19"])),
                        ("sans_diplome", d.DIPL.isin(["01", "02", "03", "11", "12"]))):
            d["w_" + k] = d.w * cond
        cols = ["w", "w_actif", "w_emploi", "w_etudiant", "w_hlm", "w_sup", "w_sans_diplome"]
        cell.append(d.groupby(["groupe", "duree", "SEXE", "classe_age", "etranger_hors_ue", "REGION"], observed=True)[cols].sum())
        del d
    return pd.concat(cell).groupby(level=[0, 1, 2, 3, 4, 5]).sum().reset_index()


def taux(df, keys):
    g = df.groupby(keys)[["w", "w_actif", "w_emploi", "w_etudiant", "w_hlm", "w_sup", "w_sans_diplome"]].sum()
    out = pd.DataFrame({"effectif_k": g.w / 1e3})
    for k in ("actif", "emploi", "etudiant", "hlm", "sup", "sans_diplome"):
        out["taux_" + k] = g["w_" + k] / g.w
    return out


def main():
    c = agreger()
    c.to_csv(OUT / "rp2022_cellules.csv.gz", index=False)
    a = c[c.classe_age.isin(["[15, 25)", "[25, 40)", "[40, 55)", "[55, 65)"])]
    imm = c[c.groupe == "immigre"]
    L = ["# Recensement 2022 : stock d'immigrés (fichier détail, poids IPONDI)\n",
         "Population (millions) par groupe :\n", (c.groupby("groupe").w.sum() / 1e6).round(3).to_markdown(),
         f"\nÉtrangers hors UE (millions) : {c[c.etranger_hors_ue == 1].w.sum() / 1e6:.3f}\n",
         "## 15-64 ans, par groupe\n", taux(a, ["groupe"]).round(3).to_markdown(),
         "\n## Immigrés : structure par âge\n", (imm.groupby("classe_age").w.sum() / imm.w.sum()).round(3).to_markdown(),
         "\n## Immigrés : 5 premières régions (part)\n",
         (imm.groupby("REGION").w.sum() / imm.w.sum()).sort_values(ascending=False).head(5).round(3).to_markdown(),
         "\n## Immigrés 15-64 ans par durée de séjour et sexe (1 = hommes, 2 = femmes)\n",
         taux(a[a.groupe == "immigre"], ["duree", "SEXE"]).round(3).to_markdown(),
         "\n## Immigrés 25-54 ans par durée de séjour et sexe\n",
         taux(c[(c.groupe == "immigre") & c.classe_age.isin(["[25, 40)", "[40, 55)"])], ["duree", "SEXE"]).round(3).to_markdown(),
         "\n## Non-immigrés 25-54 ans par sexe\n",
         taux(c[(c.groupe == "non_immigre") & c.classe_age.isin(["[25, 40)", "[40, 55)"])], ["SEXE"]).round(3).to_markdown(),
         "\n## Étrangers hors UE (tous âges) : part HLM et effectifs\n",
         taux(c[c.etranger_hors_ue == 1], ["groupe"]).round(3).to_markdown()]
    (OUT / "rp2022_synthese.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
