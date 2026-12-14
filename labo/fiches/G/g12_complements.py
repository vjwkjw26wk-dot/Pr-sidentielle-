"""Phase G — indicateurs complémentaires pour le rapport (aucune nouvelle simulation) : PIB par habitant (population :
projection centrale Insee de M30 ; écart de population de Le Pen : module migrations M29, scénario P03 de la traduction),
productivité apparente, PIB potentiel, capital, taux de marge, commerce extérieur, épargne, charge d'intérêts, solde
primaire ; A1 et plage entre les 11 variantes de lecture A."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/V3")]
import numpy as np, pandas as pd
import m30_population_active as M30, m29_migrations as M29, v301_dynamique as V
D = pathlib.Path(__file__).parent / "resultats"
POP = {t: (np.asarray(M30.population_insee(t)["F"], float).sum() + np.asarray(M30.population_insee(t)["M"], float).sum()) for t in range(2026, 2048)}
DPOP_LP = M29.resultats(V.scenario_p03(**V.P03_M29))["population"]          # milliers, écart à la référence
VAR = ["A1", "V_ustar_bas", "V_ustar_haut", "V_ustar_ancien", "V_rho010", "V_rho035", "V_g066", "V_g025", "V_sansZ", "V_prime0", "V_refR0"]
rows = []
for v in VAR:
    T = pickle.load(open(D / f"g01_{v}.pkl", "rb")); b = T["reference"]
    for p in ("melenchon", "le_pen", "philippe"):
        a = T[p]
        for t in (2031, 2036, 2046):
            dpop = float(DPOP_LP.get(t, 0.0)) if p == "le_pen" else 0.0
            lg = lambda x, y: 100 * np.log(x / y)
            rows.append({"variante": v, "programme": p, "annee": t,
                         "PIB_par_habitant_%": lg(a.pib[t] / (POP[t] + 1e3 * dpop), b.pib[t] / POP[t]), "population_k": dpop,
                         "productivite_apparente_%": lg(a.pib[t] / a.emploi[t], b.pib[t] / b.emploi[t]),
                         "PIB_potentiel_%": lg(a.pib_potentiel[t], b.pib_potentiel[t]), "capital_marchand_%": lg(a.capital_marchand[t], b.capital_marchand[t]),
                         "taux_marge_pt": 100 * (a.taux_marge[t] - b.taux_marge[t]) if a.taux_marge[t] < 1.5 else a.taux_marge[t] - b.taux_marge[t],
                         "exportations_%": lg(a.x[t], b.x[t]), "importations_%": lg(a.m[t], b.m[t]),
                         "solde_exterieur_pt_PIB": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
                         "taux_epargne_pt": a.taux_epargne[t] - b.taux_epargne[t],
                         "interets_pt_PIB": 100 * (a.interets[t] / a.pib_nominal[t] - b.interets[t] / b.pib_nominal[t]),
                         "solde_primaire_pt": a.solde_primaire_pib[t] - b.solde_primaire_pib[t],
                         "population_active_k": (a.emploi[t] / (1 - a.chomage[t] / 100)) - (b.emploi[t] / (1 - b.chomage[t] / 100))})
R = pd.DataFrame(rows); R.to_csv(D / "g12_complements.csv", index=False, float_format="%.4g")
c = [x for x in R.columns if x not in ("variante", "programme", "annee")]
s = R.groupby(["programme", "annee"])[c].agg(["min", "max"]); a1 = R[R.variante == "A1"].set_index(["programme", "annee"])[c]
pd.set_option("display.width", 250)
print(a1.round(2).T.to_string()); print(s.round(2).T.to_string())
