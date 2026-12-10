"""Chantier E — E-C5 (omission) : la politique d'éducation de M36 (+10 pts de diplômés du supérieur dès les sortants 2030)
ne retire aucun actif pendant l'allongement des études. Calcul d'ordre de grandeur avec les données de M36 :
  effectif d'une génération en emploi à 30-34 ans (recensement 2022) × 10 pts × années d'études supplémentaires
  (passage du niveau faible au niveau élevé ≈ 5 ans, de l'intermédiaire à l'élevé ≈ 3 ans ; moitié-moitié comme dans
  M36 → 4 ans [H]) × taux d'emploi des 20-29 ans non étudiants [≈ 0,75, H].
Comparé au gain de productivité de M36 (même politique) : effet net approché sur le PIB potentiel = gain × 1 (M36) −
(1 − α) × perte d'emploi relative (α = 0,35)."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "src"))
import numpy as np, pandas as pd
import m36_competences as C
g = C.agregats()
emp = g[g.statut == "emploi"].groupby("age").poids.sum()
pop = g.groupby("age").poids.sum()
cohorte = float(pop.loc[20:24].mean())                 # taille d'une génération (personnes)
emploi_total = float(emp.sum())
annees_sup, taux_emploi = 4.0, 0.75
q = C.qualite_travail(choc_eleve_pts=10, cohorte_debut=2030, g=g)
rows = {}
for t in (2032, 2034, 2036, 2041, 2046):
    gens = min(max(t - 2030 + 1, 0), annees_sup)        # générations encore en études supplémentaires l'année t
    retires = cohorte * 0.10 * gens * taux_emploi
    perte = retires / emploi_total
    gain = float(q.ecart_politique_niveau_pct.get(t, np.nan)) / 100
    rows[t] = {"emplois_retires_k": retires / 1e3, "perte_emploi_%": 100 * perte, "gain_productivite_M36_%": 100 * gain,
               "effet_net_potentiel_%": 100 * (gain - 0.65 * perte)}
d = pd.DataFrame(rows).T
print(f"génération ≈ {cohorte/1e3:.0f} k ; emploi {emploi_total/1e6:.1f} M"); print(d.round(3).to_string())
(pathlib.Path(__file__).resolve().parent / "resultats" / "e07_education_duree_etudes.json").write_text(json.dumps(rows, indent=1))
