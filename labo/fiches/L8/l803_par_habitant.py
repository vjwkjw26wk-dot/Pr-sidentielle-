"""PIB par habitant et revenu disponible par habitant (R2, pG2). Population : projection centrale de l'Insee (référence)
; variante = référence + écart de population de M29 pour le programme Le Pen (restriction de l'immigration, P03, mêmes
paramètres que la traduction) ; Mélenchon et Philippe ne modifient pas la population (âge de départ et participation :
activité, pas effectifs). Décomposition : Δln(PIB/hab) = Δln PIB (production) − Δln population (démographie).
Le revenu disponible réel par habitant n'est pas le pouvoir d'achat par unité de consommation des ménages (M16)."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/V3")]
import numpy as np, pandas as pd
import insee_projections as IP, m29_migrations as M29
from v301_dynamique import scenario_p03, P03_M29
pop = IP.charger("00_central")
pop_tot = pop["pop"].sum() / 1e3                      # « pop » : population totale par âge (personnes) → milliers
pop_tot.index = pop_tot.index.astype(int)
R29 = M29.resultats(scenario_p03(**P03_M29), range(2026, 2048))
dpop = (R29["population"] if isinstance(R29, pd.DataFrame) else pd.Series({r["annee"]: r["population"] for r in R29}))
T = pickle.load(open(RAC / "labo/fiches/D8/resultats/d8_traj_pG2.pkl", "rb")); b = T[("pG2", "reference")]
rows = []
for pn in ("melenchon", "le_pen", "philippe"):
    a = T[("pG2", pn)]
    for t in range(2027, 2048):
        p0 = float(pop_tot.get(t, np.nan))
        dp = float(dpop.get(t, 0.0)) if pn == "le_pen" else 0.0
        dlpop = 100 * np.log((p0 + dp) / p0)
        dlpib = 100 * np.log(a.pib[t] / b.pib[t])
        rows.append({"programme": pn, "annee": t, "population_ref_milliers": p0, "ecart_population_milliers": dp,
                     "PIB_%": dlpib, "population_%": dlpop, "PIB_par_habitant_%": dlpib - dlpop,
                     "RDB_reel_par_habitant_%": 100 * np.log(a.rdb[t] / a.pc[t] / (b.rdb[t] / b.pc[t])) - dlpop})
D = pd.DataFrame(rows); D.to_csv(RAC / "labo/fiches/L8/resultats/l803_par_habitant_pG2.csv", index=False)
print(D[D.annee.isin([2030, 2036, 2046])].round(2).to_string(index=False))
