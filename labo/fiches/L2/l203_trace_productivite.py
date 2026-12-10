"""L2-03 — Trace d'un choc de productivité (+0,1 pt/an à partir de 2027, branches marchandes) : potentiel, demande,
salaires, prix, marges, investissement, échanges, emploi, finances publiques. Écarts à la référence (p7, regime_lot1,
effort figé). Sortie : resultats/l203_trace.csv et .md
"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V4")]
import numpy as np, pandas as pd
import m23_regimes as G
from v402_sensibilites import prod

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
CONF = sys.argv[1] if len(sys.argv) > 1 else "p7"
LOG = ("pib", "pib_potentiel", "c", "fbcf", "x", "m", "emploi", "salaire", "pc", "pva_m", "px", "rdb", "pib_nominal", "recettes", "depenses", "capital_marchand")
NIV = ("chomage", "taux_marge", "ecart_production", "dette_pib", "solde_pib", "supplement_demande_fermeture", "lpgf_implicite")


def trace(conf=CONF, reg=None, f=None):
    env = G.Environnement.charger(conf, "part_constante")
    reg = reg or G.regime_lot1("R2")
    ref = G.simuler(env, reg); b = ref["trajectoire"]
    a = G.simuler(env, reg, G.Programme("prod", f or prod(0.001), "prod"), effort_impose=ref["effort"], ref_traj=b)["trajectoire"]
    rows = []
    for t in (2027, 2028, 2030, 2032, 2036, 2041, 2046):
        r = {"annee": t}
        for c in LOG:
            r[c + "_pct"] = float(100 * np.log(a[c][t] / b[c][t]))
        for c in NIV:
            r[c] = float(a[c][t] - b[c][t])
        r["salaire_reel_pct"] = r["salaire_pct"] - r["pc_pct"]
        r["productivite_tete_pct"] = r["pib_pct"] - r["emploi_pct"]
        rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    d = trace()
    d.to_csv(OUT / f"l203_trace_{CONF}.csv", index=False)
    cols = ["annee", "pib_potentiel_pct", "pib_pct", "productivite_tete_pct", "emploi_pct", "salaire_reel_pct", "pc_pct", "px_pct", "taux_marge", "fbcf_pct", "c_pct", "x_pct", "m_pct", "pib_nominal_pct", "recettes_pct", "depenses_pct", "dette_pib", "supplement_demande_fermeture", "ecart_production"]
    print(d[cols].round(2).to_string(index=False))
    (OUT / f"l203_trace_{CONF}.md").write_text("# L2-03 — Trace du choc de productivité (écarts à la référence)\n\n" + d[cols].round(2).to_markdown(index=False) + "\n")


def niveau(dx=0.01, an=2027):
    """Choc de niveau : +dx (log) de productivité par tête en `an`, permanent."""
    def f(mod, ex):
        base = ex.productivite if ex.productivite is not None else pd.Series(dtype=float)
        ex.productivite = pd.Series({t: float(base.get(t, 0.0)) + (dx if t == an else 0.0) for t in range(2023, 2048)})
    return f
