"""Consolidation C — outils communs : programmes (traductions v4.0), chocs simples, indicateurs, Z, bouclage."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"),
                str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P

OUT = pathlib.Path(__file__).parent / "resultats"
_TRADS = None


def traductions():
    global _TRADS
    if _TRADS is None:
        from v802_sensibilites import traductions as tr
        _TRADS = tr(G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique"))
    return _TRADS


def _pdt(niveau, debut=2027):
    def f(mod, ex):
        ex.productivite = pd.Series({t: (niveau if t == debut else 0.0) for t in range(2023, 2048)})
    return f


def _champ(nom, delta, debut=2027):
    def f(mod, ex):
        s = getattr(ex, nom).copy()
        for t in s.index:
            if t >= debut:
                s[t] = s[t] * (1 + delta)
        setattr(ex, nom, s)
    return f


CHOCS = {"productivite_+1%": _pdt(0.01), "population_active_-1%": _champ("population_active", -0.01),
         "demande_mondiale_+1%": _champ("demande_mondiale", 0.01), "conso_publique_+1ptPIB": _champ("conso_publique", 0.01 / 0.23)}


def programmes():
    tr = traductions()
    d = {c: P.programme(tr[c][0]) for c in ("melenchon", "le_pen", "philippe")}
    d.update({k: G.Programme(k, f, k) for k, f in CHOCS.items()})
    return d


def residu(a):
    return 100 * (a.capacite_menages + a.capacite_s11 + a.solde - a.solde_exterieur) / a.pib_nominal


def residu_s12(a):
    """Résidu comptable (somme des capacités de financement − solde extérieur) en incluant l'épargne des sociétés
    financières sur les intérêts supplémentaires. Correction du 13 déc. 2026 : le terme S12 était soustrait au lieu
    d'être ajouté (résidus publiés le 11 déc. faux de 2 × S12)."""
    return residu(a) + (100 * a.capacite_s12_interets / a.pib_nominal if "capacite_s12_interets" in a else 0.0)


def indicateurs(a, b, t):
    return {"PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "emploi_k": (a.emploi[t] - b.emploi[t]),
            "chomage_pt": a.chomage[t] - b.chomage[t], "prix_%": 100 * np.log(a.pc[t] / b.pc[t]),
            "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
            "solde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
            "dette_pt": a.dette_pib[t] - b.dette_pib[t],
            "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]}


def evaluer(conf, regime=None, annees=(2031, 2036, 2046), progs=None):
    """Référence et variantes d'une configuration (R2 centrale, effort de la référence imposé)."""
    env = G.Environnement.charger(conf, "part_constante")
    reg = regime or G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    lignes = []
    for nom, pg in (progs or programmes()).items():
        a = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in annees:
            lignes.append({"conf": conf, "variante": nom, "annee": t, **indicateurs(a, b, t)})
    return r, pd.DataFrame(lignes)


def reference(conf, annees=(2026, 2031, 2036, 2046)):
    env = G.Environnement.charger(conf, "part_constante")
    out = {}
    for code in ("R0", "R2"):
        r = G.simuler(env, G.regime_central(code, "centrale")); b = r["trajectoire"]
        for t in annees:
            out[(code, t)] = {"PIB_croissance_%": 100 * np.log(b.pib[t] / b.pib[t - 1]), "chomage": b.chomage[t],
                              "chomage_struct": 100 * (1 - b.emploi_structurel[t] / (b.emploi[t] / (1 - b.chomage[t] / 100))),
                              "inflation_%": 100 * np.log(b.pc[t] / b.pc[t - 1]), "dette": b.dette_pib[t],
                              "interets_%PIB": 100 * b.interets[t] / b.pib_nominal[t], "solde_ext_%PIB": 100 * b.solde_exterieur[t] / b.pib_nominal[t],
                              "M/PIB_vol": b.m[t] / b.pib[t], "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                              "residu_bouclage": residu(b)[t], "phi": b.get("phi_imports", pd.Series(dtype=float)).get(t, np.nan),
                              "effort": float(r["effort"].get(t, 0.0)) if code == "R2" else 0.0}
    return pd.DataFrame(out).T
