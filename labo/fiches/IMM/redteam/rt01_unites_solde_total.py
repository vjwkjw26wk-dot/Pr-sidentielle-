"""IMM-RT-01 — Variante « solde_total » : unités incohérentes entre la documentation, projeter() et
programme_demographique().

Docstring de Scenario : « solde_total : {année: solde migratoire total visé (milliers)} ». projeter() calcule
delta = cible/1e3 − cen/1e3 (cible lue en PERSONNES) ; programme_demographique() calcule delta = cible − cen/1e3
(cible lue en MILLIERS, conforme à la docstring). labo/fiches/IMM/scenarios.py passe des personnes (70_000).
Test : le solde central Insee (150 000 personnes = 150 milliers) doit donner un écart nul quelle que soit la fonction
utilisée avec la convention documentée.
Historique : dans la version lue à 11 h (avant le commit 48b008e), le solde net était en outre injecté comme entrées
brutes soumises au hasard de réémigration (−18 % sur 10 ans) ; la version de travail de 11 h 34 a corrigé ce point
(cohortes N2 sans hasard). Le test (b) vérifie la correction.
"""
from commun import M

ans = range(2026, 2037)
r150 = M.resultats(M.Scenario("s150", solde_total={2026: 150}), ans)
r_pers = M.resultats(M.Scenario("s150000", solde_total={2026: 150_000}), ans)
print(f"(a) convention documentée (milliers, 150) → Δ immigrés 2036 = {r150.immigres[2036]:+.0f} milliers (attendu 0)"
      f"  {'ERREUR' if abs(r150.immigres[2036]) > 1 else 'ok'}")
print(f"    personnes (150 000)                    → Δ immigrés 2036 = {r_pers.immigres[2036]:+.0f}")
print("    programme_demographique(solde_total) lit des milliers : la même entrée {2028: 70_000} y produirait un"
      " solde de +70 millions par an.")
r = M.resultats(M.Scenario("s230000", solde_total={2026: 230_000}), ans)
cum = 80 * 10
print(f"(b) +80 000/an net pendant 10 ans : Δ immigrés 2036 = {r.immigres[2036]:.0f} milliers pour {cum} attendus × survie"
      f" (≈ 0,99) → écart {100*(1-r.immigres[2036]/(0.99*cum)):+.0f} %")
