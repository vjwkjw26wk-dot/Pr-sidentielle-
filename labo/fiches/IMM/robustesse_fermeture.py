"""Sensibilité des scénarios migratoires à la fermeture d'offre (absorption des chocs de population active)."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m29_migrations as M
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import scenarios as S
env = G.Environnement.charger("p4", "part_constante")
pop = M._population_reference()
rows = []
noms = [n for n in S.SCENARIOS if n.startswith(("D1", "E1", "RN"))]
for rn, kw in G.REGIMES_ROBUSTESSE.items():
    if not any(k in rn for k in ("principal", "fermeture")):
        continue
    reg = G.regime(**kw)
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    for n in noms:
        sc = S.SCENARIOS[n]
        r = M.resultats(sc, range(2026, 2048))
        a = G.evaluer(env, reg, M.programme(sc, env), ref=ref)["variante"]["trajectoire"]
        for t in (2036, 2046):
            rows.append({"regime": rn, "scenario": n[:30], "annee": t, "actifs_k": r.actifs[t], "emploi_k": a.emploi[t] - b.emploi[t],
                         "chomage_pt": a.chomage[t] - b.chomage[t], "pib_pct": 100 * np.log(a.pib[t] / b.pib[t]),
                         "pib_hab_pct": 100 * (np.log(a.pib[t] / (pop[t] + r.population[t])) - np.log(b.pib[t] / pop[t])),
                         "solde_pt": a.solde_pib[t] - b.solde_pib[t], "dette_pt": a.dette_pib[t] - b.dette_pib[t]})
    print(rn, flush=True)
d = pd.DataFrame(rows); d.to_csv(pathlib.Path(__file__).parent / "resultats" / "robustesse_fermeture.csv", index=False)
print(d.round(2).to_string(index=False))
