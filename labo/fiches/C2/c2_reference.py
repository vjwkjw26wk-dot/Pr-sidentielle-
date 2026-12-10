"""C2 — validation (c) : plausibilité de la référence pC2 contre pC1 (R0 et R2) : chômage, u*, inflation, salaire réel."""
from c2_commun import *  # noqa
L = ["# C2 — référence pC1 / pC2 (2026-2046)", ""]
rows = []
for conf in ("pC1", "pC2"):
    env = environnement(conf)
    for code in ("R0", "R2"):
        b = G.simuler(env, G.regime_central(code, "centrale"))["trajectoire"]
        us = ustar(env, b)
        for t in (2026, 2031, 2036, 2041, 2046):
            rows.append({"conf": conf, "regime": code, "annee": t, "chomage": b.chomage[t], "u*": us[t],
                         "inflation_%": 100 * np.log(b.pc[t] / b.pc[t - 1]),
                         "salaire_nominal_%/an": 100 * np.log(b.salaire[t] / b.salaire[t - 1]),
                         "salaire_reel_%/an": 100 * np.log(b.salaire[t] / b.pc[t] / (b.salaire[t - 1] / b.pc[t - 1])),
                         "salaire_reel_cumul_2025_%": 100 * np.log(b.salaire[t] / b.pc[t] / (b.salaire[2025] / b.pc[2025])),
                         "PIB_croissance_%": 100 * np.log(b.pib[t] / b.pib[t - 1]), "dette": b.dette_pib[t],
                         "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t]})
df = pd.DataFrame(rows); df.to_csv(OUT2 / "c2_reference.csv", index=False)
L += [df.set_index(["regime", "annee", "conf"]).sort_index().round(2).to_markdown(), ""]
(OUT2 / "c2_reference.md").write_text("\n".join(L)); print("\n".join(L))
