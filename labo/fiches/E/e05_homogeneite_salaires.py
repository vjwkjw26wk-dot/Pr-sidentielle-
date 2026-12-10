"""Chantier E — E-C1 : homogénéité de long terme de l'équation de salaire W4 (p8).
W4 estimée : Δln w = c + 0,195 Δln pc + 0,204 Δln prod − 0,137 (ln w − ln pc − ln prod)₋₁ + γ (u − u*), sans contrainte
d'homogénéité dynamique. En régime permanent (inflation π, croissance de la productivité g) :
  ln(w/(pc·prod))* = −[(1 − 0,195) π + (1 − 0,204) g − c] / 0,137 (+ terme de chômage)
soit −5,9 % de salaire réel relatif par point d'inflation durable et −0,58 % par 0,1 pt de croissance de la productivité.
Contre-hypothèse (modèle homogène, convention de Mésange) : une inflation mondiale durablement plus élevée de 1 pt ne
change ni le salaire réel relatif à la productivité ni le chômage à long terme.
Test : prix mondiaux et prix d'importation +1 pt/an à partir de 2027 (et inflation du reste de la zone +1 pt vue par la
BCE), p8 + regime_lot1("R2") ; écarts en 2036 et 2046. Et choc de croissance de la productivité +0,1 pt/an."""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import outils_e as O

def inflation_mondiale(pt=1.0, debut=2027):
    def f(mod, ex):
        k = lambda t: (1 + pt / 100) ** max(0, t - debut + 1)  # noqa: E731
        ex.prix_mondial = pd.Series({t: v * k(t) for t, v in ex.prix_mondial.items()})
        pm = ex.prix_import.copy()
        for t in pm.index:
            pm.loc[t] = pm.loc[t] * k(t)
        ex.prix_import = pm
    return f

def croissance_productivite(g=0.001, debut=2027):
    def f(mod, ex):
        s = ex.productivite.copy() if ex.productivite is not None else pd.Series(dtype=float)
        for t in range(debut, 2061):
            s[t] = float(s.get(t, 0.0)) + g
        ex.productivite = s.sort_index()
    return f

def indic(a, b, prod_cum=None):
    rows = {}
    for t in (2031, 2036, 2041, 2046):
        # productivité marchande : PIB / emploi (approximation agrégée)
        dprod = np.log(b.pib[t] / b.emploi[t]) - np.log(a.pib[t] / a.emploi[t])
        dwr = np.log((b.salaire[t] / b.pc[t]) / (a.salaire[t] / a.pc[t]))
        rows[t] = {"inflation_conso_pt": 100 * (np.log(b.pc[t] / b.pc[t - 1]) - np.log(a.pc[t] / a.pc[t - 1])),
                   "salaire_reel_%": 100 * dwr, "productivite_par_tete_%": 100 * dprod,
                   "salaire_reel_relatif_productivite_%": 100 * (dwr - dprod),
                   "chomage_pt": float(b.chomage[t] - a.chomage[t]), "pib_%": 100 * float(b.pib[t] / a.pib[t] - 1),
                   "dette_pt": float(b.dette_pib[t] - a.dette_pib[t])}
    return rows

out = {}
reg = copy.deepcopy(O.regime("R2")); reg.monetaire.chocs_inflation_ze = {t: 1.0 for t in range(2027, 2048)}
a, b = O.evaluer(inflation_mondiale(1.0), reg_var=reg, nom="inflation_mondiale")
out["inflation_mondiale_+1pt"] = indic(a, b)
a, b = O.evaluer(croissance_productivite(0.001), nom="croissance_productivite")
out["croissance_productivite_+0.1pt"] = indic(a, b)
e = O.env(); p = e.mod.eq["salaires"].res.params
out["prediction_regime_permanent"] = {"par_pt_inflation_%": -100 * (1 - p["dlpc"]) * 0.01 / -p["ecm_c_1"] * -1 * -1,
                                      "par_0.1pt_productivite_%": -100 * (1 - p["dlprod"]) * 0.001 / -p["ecm_c_1"],
                                      "coefficients": {k: float(v) for k, v in p.items()}}
for k, v in out.items():
    print(k); print(pd.DataFrame(v).T.round(3).to_string() if k != "prediction_regime_permanent" else v)
(pathlib.Path(__file__).resolve().parent / "resultats" / "e05_homogeneite_salaires.json").write_text(json.dumps(out, indent=1, default=float))
