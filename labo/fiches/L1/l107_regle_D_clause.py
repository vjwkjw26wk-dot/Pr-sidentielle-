"""L1-07 — Règle d'or D : clause de récession conjoncturelle (lot 2) contre clause v4.0, programmes 2027.
Écart d'effort et de dette des programmes à la référence sous la même règle (p8, regime_lot1 ; contrôle p5 taux
exogènes pour la référence v4.0). Sortie : resultats/l107.md
"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1")]
import pandas as pd, m23_regimes as G, m25_programmes as P
from v802_sensibilites import traductions, CAND
from l104_programmes_dette import indic
OUT = pathlib.Path(__file__).parent / "resultats"

trads = traductions(G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique"))
rows = []
for conf, mon in (("p5", None), ("p8", {"type": "bce", "prime": "seuil_estime"})):
    env = G.Environnement.charger(conf, "part_constante")
    b0 = G.simuler(env, G.regime("R0", monetaire=mon))["trajectoire"]
    rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
    for clause in ("v4.0", "lot 2"):
        reg = G.regime("RD", monetaire=mon, d_recettes_ref=rec, d_clause_ancienne=(clause == "v4.0"))
        rf = G.simuler(env, reg); bd = rf["trajectoire"]
        rows.append({"conf": conf, "clause": clause, "programme": "référence", "effort_2046": float(rf["effort"].get(2046, 0)), "dette_2046": float(bd.dette_pib[2046])})
        for c in CAND:
            a = G.simuler(env, reg, P.programme(trads[c][0]), ref_traj=bd)
            x = indic(a["trajectoire"], bd, 2046)
            rows.append({"conf": conf, "clause": clause, "programme": c, "effort_2046": float(a["effort"].get(2046, 0) - rf["effort"].get(2046, 0)),
                         "dette_2046": x["dette_pt"], "PIB_2046": x["PIB_pct"], "rdb_reel_2046": x["rdb_reel_pct"]})
d = pd.DataFrame(rows); d.to_csv(OUT / "l107.csv", index=False)
(OUT / "l107.md").write_text("# L1-07 — Clause de récession de la règle d'or D (référence : niveaux ; programmes : écarts)\n\n" + d.round(2).to_markdown(index=False) + "\n")
print(d.round(2).to_string(index=False))
