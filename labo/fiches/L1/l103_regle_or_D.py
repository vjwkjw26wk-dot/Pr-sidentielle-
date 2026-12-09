"""L1-03 — Règle d'or D réimplémentée (lot 1) : référence sous la règle, comparaison avec le rapport v4.0.

Le rapport v4.0 (doc 38) indique, en p5 et taux exogènes : règle saturée dans tous les mondes, effort +0,8 pt/an,
15 points de PIB en 2046, dette de référence 189 % du PIB. La réimplémentation suit la spécification du chapitre 7 du
rapport v4.0 (`rapport_v40/chapitres/07_regle_or.md`) ; le code d'origine (agent V5) est perdu.
Sortie : resultats/l103_regle_or.json
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R / "tests")]
import pandas as pd, m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)


def reference_sous_regle(conf, monetaire=None, **kw):
    env = G.Environnement.charger(conf, "part_constante")
    reg0 = G.regime("R0", monetaire=monetaire)
    b0 = G.simuler(env, reg0)["trajectoire"]
    rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
    reg = G.regime("RD", monetaire=monetaire, d_recettes_ref=rec, **kw)
    r = G.simuler(env, reg)
    b, j = r["trajectoire"], r["journal"]
    out = {}
    for t in (2027, 2028, 2031, 2036, 2041, 2046):
        x = j.get(t, {})
        out[t] = {"effort": float(r["effort"].get(t, 0.0)), "contrainte": x.get("contrainte_active"), "dette_pib": float(b.dette_pib[t]),
                  "dette_R0": float(b0.dette_pib[t]), "solde_pib": float(b.solde_pib[t]), "chomage": float(b.chomage[t]),
                  "pib_vs_R0_pct": float(100 * (b.pib[t] / b0.pib[t] - 1)), "ecart_c1": x.get("ecart_c1"), "ecart_c2": x.get("ecart_c2")}
    return out


if __name__ == "__main__":
    res = {"p5_taux_exogenes": reference_sous_regle("p5"),
           "p6_lot1": reference_sous_regle("p6", monetaire={"type": "bce", "prime": "seuil_estime"})}
    (OUT / "l103_regle_or.json").write_text(json.dumps(res, indent=1, default=str))
    for k, v in res.items():
        print(k)
        for t, x in v.items():
            print(" ", t, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in x.items()})
