"""IMM-RT-10 — Levier « intégration » (gains_integration) : effet temporaire par cohorte, base brute, actifs sans
emploi ni composition.

Docstring de Scenario : gain_emploi = « points (0,05 = +5 pts à durée longue) ». Code : n_rec = entrées brutes 2024 ×
min(5, années écoulées) → seules les 5 dernières cohortes bénéficient du gain, qui disparaît pour chaque cohorte au
bout de 5 ans (fenêtre glissante) ; base = entrées BRUTES (sans réémigration ni mortalité) ; gain ajouté à la
population active (chômage structurel inchangé, efficacité moyenne implicite = 1, pas l'efficacité des
primo-arrivants : surestimation du PIB par emploi ajouté).
Test (exogènes factices, M8 non exécuté) : trajectoire de l'écart de population active ; comparaison avec un effet
« durée longue » cumulatif (toutes les cohortes depuis le début, nettes des départs).
"""
import pandas as pd
from commun import M, env_factice

env, mod, mk = env_factice()
ex = mk()
sc = M.Scenario("C4", integration={"gain_emploi": 0.05, "motifs": ["famille", "humanitaire", "autres"],
                                   "cout": 3_000, "debut": 2028})
M.gains_integration(sc, env, ex)
dpa = ex.population_active - 31_000
# effet cumulatif « durée longue » : cohortes nettes des départs (m29 : entrées 2024 des motifs visés, 18-64 ans)
r = M.resultats(M.Scenario("ref_motifs", entrees={m: {"delta": M.ENTREES_2024 * M.PARTS_MOTIF[m], "debut": 2028}
                                                  for m in ["famille", "humanitaire", "autres"]}), range(2026, 2048))
N = r.attrs["etat"][0]
print("année  ΔPA codée  ΔPA « durée longue » (0,05 × immigrés 18-64 des cohortes depuis 2028)")
for t in (2030, 2033, 2038, 2047):
    print(f"{t}  {dpa[t]:7.1f}")
adultes = r.attrs["etat"][0][:, :, 18:65, :].sum()
print(f"2047 (fin) : {dpa[2047]:.1f} codé contre {0.05*adultes:.1f} cumulatif ; coût annuel "
      f"{M.resultats(sc, range(2026, 2048)).integration_Meur[2047]:.0f} M€")
