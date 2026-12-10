"""Chantier E — E-C4 : la règle d'or D est-elle saturée par son plafond de variation (d_plafond_effort = 0,8 pt/an [H]) ?
Si l'effort de 2046 vaut 19 × plafond quel que soit le plafond, le chiffre publié (« effort 15,2 pts en 2046 », doc 38,
p5) est un artefact de l'hypothèse de plafond, non une mesure de l'effort requis par C1-C3. Test : p5 (taux exogènes,
référence du doc 38) et p8 + lot 1, plafonds 0,6 / 0,8 / 1,2."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import outils_e as O, m23_regimes as G
out = {}
for conf, mon in (("p5", None), ("p8", {"type": "bce", "prime": "seuil_estime"})):
    e = O.env(conf)
    b0 = G.simuler(e, G.regime("R0", monetaire=mon))["trajectoire"]
    rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
    for pl in (0.6, 0.8, 1.2):
        o = G.simuler(e, G.regime("RD", monetaire=mon, d_recettes_ref=rec, d_plafond_effort=pl))
        j = o["journal"]
        sat = sum(1 for t in range(2028, 2047) if abs(j[t].get("delta_effort", 0) - pl) < 1e-9)
        out[f"{conf}_plafond_{pl}"] = {"effort_2046": round(o["effort"][2046], 3), "rapport_effort_plafond": round(o["effort"][2046] / pl, 2),
                                       "annees_au_plafond_2028_2046": sat, "dette_2046": round(float(o["trajectoire"].dette_pib[2046]), 1),
                                       "chomage_2046": round(float(o["trajectoire"].chomage[2046]), 2)}
        print(conf, pl, out[f"{conf}_plafond_{pl}"], flush=True)
(pathlib.Path(__file__).resolve().parent / "resultats" / "e09_regle_D_saturation.json").write_text(json.dumps(out, indent=1))
