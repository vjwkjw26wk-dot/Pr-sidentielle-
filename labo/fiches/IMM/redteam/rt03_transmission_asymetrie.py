"""IMM-RT-03 — Asymétrie de la transmission du chômage structurel à M8 (programme().appliquer).

Contre-hypothèse : `u_nouv = 100·(1 − de/da) if da > 1e-9 else u_ref` ; pour une RÉDUCTION des entrées (da < 0),
le taux de chômage propre aux immigrés retirés est remplacé par celui de la référence. Le chômage structurel transmis
à M8 ne baisse donc pas quand on retire des actifs à chômage élevé, alors qu'il monte quand on en ajoute.
Test : ±20 000 entrées familiales par an ; l'écart de chômage structurel doit être antisymétrique (à l'ordre 1).
Exécution : environnement factice (aucune calibration, M8 non exécuté).
"""
from commun import M, transmettre

plus = transmettre(M.Scenario("famille+20", entrees={"famille": {"delta": 20, "debut": 2028}}))
moins = transmettre(M.Scenario("famille-20", entrees={"famille": {"delta": -20, "debut": 2028}}))
u0 = 7.0
print("année  Δu*(+20k)  Δu*(−20k)  ΔPA(+)  ΔPA(−)  emplois implicites retirés (−) / emplois m29")
r = M.resultats(M.Scenario("famille-20", entrees={"famille": {"delta": -20, "debut": 2028}}), range(2022, 2048))
for t in (2030, 2035, 2040, 2047):
    dup, dum = plus.chomage_structurel[t] - u0, moins.chomage_structurel[t] - u0
    dpa_m = moins.population_active[t] - 31_000
    emp_m8 = (31_000 + dpa_m) * (1 - moins.chomage_structurel[t] / 100) - 31_000 * (1 - u0 / 100)
    print(f"{t}  {dup:+.4f}    {dum:+.4f}    {plus.population_active[t]-31_000:+.1f}  {dpa_m:+.1f}  "
          f"{emp_m8:+.1f} / {r.emplois[t]:+.1f}")
ok = abs((plus.chomage_structurel[2040] - u0) + (moins.chomage_structurel[2040] - u0)) < 1e-3
print("ANTISYMÉTRIE :", "respectée" if ok else "VIOLÉE (erreur démontrée)")
