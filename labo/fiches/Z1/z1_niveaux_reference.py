"""Chantier Z1 — niveaux de référence (p13, R2 centrale) : emploi, population active, chômage, u*, PIB (pour la
décomposition de Δu en offre de travail et emploi). Sortie : resultats/z1_niveaux_reference.csv"""
import pandas as pd
import z1_commun as Z
import m23_regimes as G

env = G.Environnement.charger("p13", "part_constante")
b = G.simuler(env, G.regime_central("R2", "centrale"))["trajectoire"]
ex = Z.exogenes_programme(env, None)
pd.DataFrame({"emploi": b.emploi, "pa": ex.population_active.reindex(b.index), "chomage": b.chomage,
              "ustar": 100 * (1 - b.emploi_structurel / ex.population_active.reindex(b.index)), "pib": b.pib,
              "pib_nominal": b.pib_nominal, "dette_pib": b.dette_pib,
              "z_reference_pib": 100 * b.supplement_demande_fermeture / b.pib}).to_csv(Z.OUT / "z1_niveaux_reference.csv")
print(pd.read_csv(Z.OUT / "z1_niveaux_reference.csv", index_col=0).loc[[2026, 2031, 2036, 2046]].round(2))
