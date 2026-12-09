"""L1-01 — Prime souveraine : dette, déficit, inflation relative, non-linéarité (lot 1, décembre 2026).

Panel de 9 pays de la zone euro (écart de taux à 10 ans au Bund), 2000-2025, effets fixes pays et années, erreurs
groupées par pays (comme M24). Spécifications comparées :
  S0  dette_{t−1}, solde_{t−1}                              (M24, référence)
  S1  S0 + écart d'inflation au reste de la zone (IPCH, t−1)  (canal de Fisher dans l'union monétaire)
  S2  S1 + dette au-delà d'un seuil (90, 100, 110, 120 % du PIB), terme linéaire par morceaux
  S3  S2 estimé hors crise de la zone euro (2010-2013 exclues)
Sorties : resultats/l101_prime.json (coefficients, erreurs, n, R²) et l101_prime.md.
Statut des nombres : [E] estimés ; échantillon court (≈ 230 observations), à lire comme ordre de grandeur.
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd, statsmodels.api as sm
import m24_monetaire as M24
from telechargement import telecharger, jsonstat_dict

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
PAYS = M24.PAYS_PANEL


def inflation_panel():
    url = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_aind?format=JSON&lang=en&"
           "unit=RCH_A_AVG&coicop=CP00&" + "&".join(f"geo={g}" for g in ["DE", "EA20"] + PAYS))
    s = jsonstat_dict(json.loads(telecharger(url, "eurostat_prc_hicp_aind_panel_ZE.json").read_text()))
    return {(k[-2], int(k[-1])): float(v) for k, v in s.items() if v is not None}


def ols(y, X, g):
    return sm.OLS(y, sm.add_constant(X), missing="drop").fit(cov_type="cluster", cov_kwds={"groups": g})


def main():
    p = M24.panel_souverain().copy()
    inf = inflation_panel()
    p["infl_rel_1"] = [inf.get((c, t - 1), np.nan) - inf.get(("EA20", t - 1), np.nan) for c, t in zip(p.pays, p.annee)]
    p = p.dropna().reset_index(drop=True)
    fe = pd.get_dummies(p[["pays", "annee"]].astype(str), drop_first=True).astype(float)
    res = {}

    def fit(nom, cols, masque=None, extra=None):
        q = p if masque is None else p[masque]
        X = fe.loc[q.index].copy()
        for c in cols:
            X[c] = q[c]
        if extra:
            for k, v in extra.items():
                X[k] = v.loc[q.index]
        m = ols(q.ecart, X, q.pays)
        keep = cols + list(extra or {})
        res[nom] = {"n": int(m.nobs), "r2": float(m.rsquared),
                    "coef": {k: float(m.params[k]) for k in keep}, "se": {k: float(m.bse[k]) for k in keep}}
        return m

    fit("S0", ["dette_1", "solde_1"])
    fit("S1", ["dette_1", "solde_1", "infl_rel_1"])
    for s in (90, 100, 110, 120):
        fit(f"S2_{s}", ["dette_1", "solde_1", "infl_rel_1"], extra={f"dette_sup_{s}": (p.dette_1 - s).clip(lower=0)})
    best = min((k for k in res if k.startswith("S2_")), key=lambda k: -res[k]["r2"])
    s = int(best.split("_")[1])
    hors = ~p.annee.between(2010, 2013)
    fit("S3_hors_crise", ["dette_1", "solde_1", "infl_rel_1"], masque=hors, extra={f"dette_sup_{s}": (p.dette_1 - s).clip(lower=0)})
    fit("S1_hors_crise", ["dette_1", "solde_1", "infl_rel_1"], masque=hors)
    res["seuil_retenu"] = s
    (OUT / "l101_prime.json").write_text(json.dumps(res, indent=1))
    L = ["# L1-01 — Prime souveraine (panel zone euro, écart au Bund, points de pourcentage)", "",
         "| Spéc. | n | R² | dette (pp/pt) | solde (pp/pt) | inflation relative (pp/pt) | dette au-delà du seuil |", "|---|---|---|---|---|---|---|"]
    for k, v in res.items():
        if not isinstance(v, dict):
            continue
        c, e = v["coef"], v["se"]
        f = lambda n: f"{c[n]:+.4f} ({e[n]:.4f})" if n in c else "—"  # noqa: E731
        sup = next((n for n in c if n.startswith("dette_sup")), None)
        L.append(f"| {k} | {v['n']} | {v['r2']:.2f} | {f('dette_1')} | {f('solde_1')} | {f('infl_rel_1')} | {f(sup) if sup else '—'} |")
    (OUT / "l101_prime.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
