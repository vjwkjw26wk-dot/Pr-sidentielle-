"""IMM-RT-07 — Horizon 2047 et cycle de vie : un flux permanent jugé sur sa phase d'activité.

Contre-hypothèse : les entrées de 2028-2047 (âge médian 26 ans) n'atteignent 63 ans qu'après 2060 ; à l'horizon du
modèle (2047), les pensions (et la dépendance, la santé des âges élevés) sont quasi nulles, alors que les
cotisations sont perçues dès l'emploi. Le solde d'un flux évalué en 2047 est donc structurellement plus favorable
que son solde en régime permanent (et symétriquement une réduction des entrées est pénalisée).
Test : prolonger la projection des cohortes jusqu'en 2090 (m29 seul ; mortalité et fécondité figées après 2070) et
comparer la structure des dépenses par personne et le ratio emplois/population en 2047 et en 2090.
Second point : pension proratisée par la DURÉE DE SÉJOUR (y compris l'enfance) et non par la durée d'emploi ;
pension × efficacité seulement, sans le taux d'emploi (une personne sans carrière reçoit une pension proratisée).
"""
from commun import M, proportionnel

r = M.resultats(M.Scenario("p100long", entrees=proportionnel(100)), range(2026, 2091))
dep = M.depenses_publiques(r)
print("année  pop(k)  emplois/pop  pensions(M€)  dépenses/pers(€ 2024)  part pensions")
for t in (2037, 2047, 2060, 2075, 2090):
    pp = (dep.conso_publique_Meur[t] + dep.prestations_Meur[t]) * 1e3 / r.population[t]
    print(f"{t}  {r.population[t]:7.0f}  {r.emplois[t]/r.population[t]:.3f}        {r.pensions_Meur[t]:8.0f}"
          f"      {pp:7.0f}               {r.pensions_Meur[t]/(dep.conso_publique_Meur[t]+dep.prestations_Meur[t]):.2f}")
# pension d'une personne arrivée à 8 ans, jamais employée (famille, femme) : formule de _indicateurs
p = {k: v[1] for k, v in M.FOURCHETTES.items()}
d = 40
print(f"Pension annuelle attribuée à 63 ans à une arrivante de 8 ans (durée plafonnée à {d}) : "
      f"{M.PENSION_COMPLETE*min(1, d/43)*M._efficacite('famille', d, p):.0f} €, indépendamment de son taux d'emploi")
