"""Chantier E — E-D1 : regime_lot1("RD") sans d_recettes_ref (défaut) : C1 ne voit pas les hausses d'impôts de la règle
elle-même (tp_ref = tp). Comparaison p8 : défaut contre d_recettes_ref = taux de prélèvement de la référence R0."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import outils_e as O, m23_regimes as G
e = O.env()
b0 = O.reference("p8", "R0")["trajectoire"]
rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
out = {}
for nom, reg in (("defaut", G.regime_lot1("RD")), ("avec_recettes_ref", G.regime_lot1("RD", d_recettes_ref=rec))):
    o = G.simuler(e, reg); tr = o["trajectoire"]
    out[nom] = {"effort_2036": o["effort"][2036], "effort_2046": o["effort"][2046], "dette_2046": float(tr.dette_pib[2046]),
                "chomage_2046": float(tr.chomage[2046]), "ecart_production_2046": float(tr.ecart_production[2046])}
print(json.dumps(out, indent=1))
(pathlib.Path(__file__).resolve().parent / "resultats" / "e08_regle_D_recettes_ref.json").write_text(json.dumps(out, indent=1))
