"""IMM-RT-05 — Départs « irréguliers » : la colonne ame_Meur devient NaN et contamine la consommation publique.

_ajouter_departs écrit out.loc[t, "ame_Meur"] = out.loc[t].get("ame_Meur", 0.0) + … : à la première année la colonne
est créée (NaN ailleurs) ; aux années suivantes .get renvoie NaN → NaN. depenses_publiques() additionne ame_Meur à
conso_publique_Meur, que programme() ajoute à Exogenes.conso_publique : M8 recevrait des NaN dès la 2e année.
Le test existant test_scenario_nul ne couvre pas les départs.
"""
import numpy as np
from commun import M

sc = M.Scenario("irr", departs={"milliers": 20, "debut": 2028, "duree": 5, "profil": "irreguliers"})
r = M.resultats(sc, range(2026, 2036))
dep = M.depenses_publiques(r)
n_nan = int(np.isnan(dep.conso_publique_Meur).sum())
print(r[["population", "emplois", "ame_Meur"]].T.round(1).to_string())
print(f"années avec conso_publique_Meur = NaN : {n_nan} / {len(dep)}",
      "→ ERREUR DÉMONTRÉE" if n_nan else "→ correct")
sc2 = M.Scenario("irr+ame", departs=sc.departs, ame={"suppression": True, "debut": 2028})
r2 = M.resultats(sc2, range(2026, 2036))
print("avec suppression de l'AME en plus : ame_Meur 2030 =", r2.ame_Meur[2030])
