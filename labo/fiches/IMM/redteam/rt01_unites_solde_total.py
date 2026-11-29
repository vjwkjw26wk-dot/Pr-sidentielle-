"""IMM-RT-01 — Variante « solde_total » de projeter() : unités incohérentes et solde net traité comme des entrées brutes.

(a) Docstring de Scenario : solde_total en MILLIERS. projeter() calcule delta = cible/1e3 − cen/1e3 (cible lue en
    personnes) alors que programme_demographique() calcule delta = cible − cen/1e3 (cible en milliers).
    Test : passer le solde central Insee (150 milliers) doit donner un écart nul.
(b) Le solde visé est NET (profil marginal Insee, déjà net des sorties) mais il est injecté comme entrées du motif
    « autres », puis soumis au hasard de réémigration (0,05 puis 0,02) : les sorties sont comptées deux fois.
    Test : +80 000/an de solde net pendant 10 ans → population supplémentaire ≈ 800 000 × survie (> 0,97).
"""
from commun import M

ans = range(2026, 2037)
r150 = M.resultats(M.Scenario("s150", solde_total={2026: 150}), ans)
r_pers = M.resultats(M.Scenario("s150000", solde_total={2026: 150_000}), ans)
print(f"(a) solde visé = central exprimé en milliers (150)  → Δ immigrés 2036 = {r150.immigres[2036]:+.0f} milliers"
      f" (attendu 0)")
print(f"    solde visé = central exprimé en personnes (150 000) → Δ immigrés 2036 = {r_pers.immigres[2036]:+.0f}")
r = M.resultats(M.Scenario("s230000", solde_total={2026: 230_000}), ans)
cum = 80 * 10
print(f"(b) +80 000/an net pendant 10 ans : Δ immigrés 2036 = {r.immigres[2036]:.0f} milliers pour {cum} attendus "
      f"(× survie ≈ 0,98) → {100*(1-r.immigres[2036]/(0.98*cum)):.0f} % de pertes par double comptage des sorties")
