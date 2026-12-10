"""Chantier A (L2-02) — outils communs : environnement, référence, chocs, écarts."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L2"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
_ENV, _REF = {}, {}


def env(conf, opts=None):
    """Environnement `conf` ; `opts` : interrupteurs SPEC supplémentaires (même calibration : les options du chantier A
    sont hors clé du cache de la référence et nulles dans la référence)."""
    import copy
    if conf not in _ENV:
        _ENV[conf] = G.Environnement.charger(conf, "part_constante")
    if not opts:
        return _ENV[conf]
    cle = conf + "|" + repr(sorted(opts.items()))
    if cle not in _ENV:
        e = copy.copy(_ENV[conf]); e.spec = {**_ENV[conf].spec, **opts}
        for k in [k for k in vars(e) if k.startswith("_refmon_")]:
            delattr(e, k)
        _ENV[cle] = e
    return _ENV[cle]


def regime():
    return G.regime_lot1("R2")


def reference(conf, opts=None):
    cle = conf + "|" + repr(sorted((opts or {}).items()))
    if cle not in _REF:
        _REF[cle] = G.simuler(env(conf, opts), regime())
    return _REF[cle]


def variante(conf, f, nom="choc", opts=None, comportements=None):
    ref = reference(conf, opts)
    g = f
    if comportements:
        def g(mod, ex):
            f(mod, ex)
            ex.comportements = {**(ex.comportements or {}), **comportements}
    return G.simuler(env(conf, opts), regime(), G.Programme(nom, g, nom), effort_impose=ref["effort"], ref_traj=ref["trajectoire"])["trajectoire"]


LOG = ("pib", "pib_potentiel", "c", "fbcf", "x", "m", "emploi", "salaire", "pc", "pva_m", "px", "rdb", "pib_nominal",
       "capital_marchand", "emploi_structurel")
NIV = ("chomage", "taux_marge", "ecart_production", "dette_pib", "solde_pib", "taux_epargne")


def ecarts(a, b, annees=(2027, 2028, 2030, 2032, 2036, 2041, 2046)):
    rows = []
    for t in annees:
        r = {"annee": t}
        for c in LOG:
            if c in a:
                r[c] = float(100 * np.log(a[c][t] / b[c][t]))
        for c in NIV:
            if c in a:
                r[c] = float(a[c][t] - b[c][t])
        r["Z_pt"] = float(100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t])
        r["salaire_reel"] = r["salaire"] - r["pc"]
        r["cout_reel_va"] = r["salaire"] - r["pva_m"]
        r["prod_tete"] = r["pib"] - r["emploi"]
        rows.append(r)
    return pd.DataFrame(rows).set_index("annee")
