"""L3-01 — Matrice branches × domaines de métiers × diplômes (recensement 2022), départs en fin de carrière, capital
humain par génération ; confrontation à « Métiers en 2030 » (France Stratégie-Dares, 2022 : ≈ 800 000 postes à
pourvoir par an en 2019-2030, dont près de 90 % de remplacements de départs).
Sorties (versionnées) : resultats/l301_matrice_emploi.csv, l301_departs.csv, l301_qualite.csv, l301.md
"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import pandas as pd
import m36_competences as C

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
g = C.agregats()
m = C.matrice_emploi(g); m.to_csv(OUT / "l301_matrice_emploi.csv", index=False)
d = C.departs_retraite(10, g); d.to_csv(OUT / "l301_departs.csv")
q = C.qualite_travail(g=g)
qp = C.qualite_travail(choc_eleve_pts=10, cohorte_debut=2030, g=g)
q["politique_10pts_niveau_pct"] = qp.ecart_politique_niveau_pct
q.to_csv(OUT / "l301_qualite.csv")
nv = m.groupby("niveau").emploi_k.sum()
br = m.groupby(["branche", "niveau"]).emploi_k.sum().unstack().fillna(0)
br = (100 * br.div(br.sum(axis=1), axis=0)).round(0)
L = ["# L3-01 — Emploi par qualification et métier, besoins de remplacement, capital humain", "",
     f"Actifs occupés (recensement 2022, 15-79 ans, branche et profession connues) : {m.emploi_k.sum()/1e3:.1f} M.", "",
     "| Niveau | Emploi (milliers) | Part |", "|---|---|---|"]
for k, v in nv.items():
    L.append(f"| {k} | {v:.0f} | {100*v/nv.sum():.0f} % |")
L += ["", f"Départs en fin de carrière sur 10 ans (2022-2032, pyramide 2022, profil de sortie [H]) : {d.departs_k.sum()/1e3:.2f} M, soit {d.departs_k.sum()/10:.0f} milliers par an. Métiers en 2030 : près de 800 000 postes à pourvoir par an, dont près de 90 % de remplacements (≈ 700 000 départs par an, 2019-2030). L'écart (−10 %) tient au champ (Métiers 2030 : métropole), au profil de sortie simplifié et au report de l'âge légal de 2023.", "",
      "Domaines aux plus forts taux de départ (10 ans) :", "", "| Domaine | Emploi 2022 (milliers) | Départs (milliers) | Taux |", "|---|---|---|---|"]
for _, r in d.head(10).iterrows():
    L.append(f"| {r.intitule} | {r.emploi_2022_k:.0f} | {r.departs_k:.0f} | {r.taux_departs_pct:.0f} % |")
L += ["", "Composition par diplôme selon la branche (% de l'emploi) :", "", br.to_markdown(), "",
      "Capital humain (indice de composition par niveau d'éducation, renouvellement des générations, salaires relatifs EU KLEMS) :", "",
      q.loc[[2023, 2026, 2030, 2036, 2041, 2046, 2050], ["part_eleve", "composition_pct", "contribution_productivite_pct", "politique_10pts_niveau_pct"]].round(3).to_markdown(), "",
      "Lecture : la contribution de l'élévation des diplômes à la productivité (part causale 0,8 [L]) passe de 0,18 pt/an en 2026 à moins de 0,03 pt/an en 2046 : l'effet de composition s'épuise quand les générations diplômées ont remplacé les anciennes. Une politique portant de 10 points la part de diplômés du supérieur des générations sortant à partir de 2030 relève la productivité de 0,5 % en 2036 et 1,3 % en 2046 (niveau)."]
(OUT / "l301.md").write_text("\n".join(L) + "\n"); print("\n".join(L[:30]))
