"""C3 — Chocs simples et programmes : pC1 (équations du cœur) contre pC3 (commerce_v1), Z actif et Z neutralisé
(Zdev = 0 : `fermeture_variantes = "aucune"`, option de M8 hors clé du cache : même référence calibrée), comparés aux
variantes publiées de Mésange 2017 (Insee G2017/04, §4.2.2, §4.2.3, §4.3.1 ; taux réels et change constants, sans règle
budgétaire : comparées ici au régime R0).

Chocs (permanents, à partir de 2027) :
  - demande_mondiale_+1%  : demande mondiale adressée +1 % (c_commun) ;
  - depreciation_euro_10% : mise en œuvre de Mésange (§4.2.3) : prix étrangers à l'exportation +5,9 %, prix des
                            importations +4,1 % (baisse de 10 % de l'euro, ≈ 5 % de change effectif) ;
  - productivite_+1%      : efficience du travail +1 % (c_commun, choc_productivite = "efficience" en p9 et après).
Programmes (R2 centrale, effort de la référence imposé) : melenchon, le_pen, philippe.
Usage : python3 labo/fiches/C3/c3_chocs.py [chocs|programmes|tout]
"""
import copy, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from c_commun import *  # noqa
from c_commun import _champ, _pdt
from c3_reference import charger_pC3

RES = pathlib.Path(__file__).parent / "resultats"
HORIZONS = {1: 2027, 2: 2028, 3: 2029, 5: 2031, 10: 2036, 20: 2046}

MESANGE = {  # % d'écart au compte central, horizons 1, 2, 3, 5, 10 ans, LT (G2017/04)
    "demande_mondiale_+1%": {"PIB": [0.27, 0.32, 0.31, 0.26, 0.17, 0.05], "X": [0.72, 0.73, 0.69, 0.61, 0.49, 0.33],
                             "M": [0.42, 0.52, 0.51, 0.47, 0.42, 0.38], "prix_conso": [0.06, 0.18, 0.28, 0.43, 0.58, 0.87],
                             "balance_pt": [0.08, 0.05, 0.05, 0.04, 0.02, 0.00], "chomage_pt": [-0.08, -0.19, -0.21, -0.13, -0.07, -0.02]},
    "depreciation_euro_10%": {"PIB": [0.48, 0.96, 1.36, 1.39, 0.99, 0.02], "X": [1.33, 2.15, 2.37, 2.31, 1.76, 0.47],
                              "M": [0.38, 0.65, 1.14, 1.07, 0.74, 0.29], "prix_conso": [0.58, 1.04, 1.46, 2.25, 3.26, 5.14],
                              "balance_pt": [0.09, 0.25, 0.21, 0.28, 0.24, 0.04], "chomage_pt": [-0.10, -0.38, -0.67, -0.78, -0.41, -0.01]},
    "productivite_+1%": {"PIB": [0.04, 0.15, 0.27, 0.43, 0.61, 0.89], "X": [0.04, 0.16, 0.29, 0.46, 0.70, 1.09],
                         "M": [0.03, 0.05, 0.09, 0.15, 0.19, 0.28], "prix_conso": [-0.09, -0.28, -0.44, -0.63, -0.89, -1.49],
                         "balance_pt": [0.01, 0.04, 0.06, 0.09, 0.15, 0.22], "chomage_pt": [0.06, 0.25, 0.33, 0.23, 0.15, 0.03]},
}


def _depreciation(mod, ex, debut=2027):
    _champ("prix_mondial", 0.059, debut)(mod, ex)
    pm = ex.prix_import.copy()
    pm.loc[pm.index >= debut] *= 1.041
    ex.prix_import = pm


CHOCS_C3 = {"demande_mondiale_+1%": _champ("demande_mondiale", 0.01), "depreciation_euro_10%": _depreciation,
            "productivite_+1%": _pdt(0.01)}


def sans_z(env):
    """Même environnement (même référence calibrée), Zdev = 0."""
    e = copy.copy(env)
    e.spec = dict(env.spec, fermeture_variantes="aucune")
    return e


def indic(a, b, t):
    return {"PIB": 100 * np.log(a.pib[t] / b.pib[t]), "X": 100 * np.log(a.x[t] / b.x[t]), "M": 100 * np.log(a.m[t] / b.m[t]),
            "prix_conso": 100 * np.log(a.pc[t] / b.pc[t]), "chomage_pt": a.chomage[t] - b.chomage[t],
            "balance_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
            "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]}


def chocs(envs):
    reg = G.regime_central("R0", "centrale")
    lignes = []
    for nom_env, env in envs.items():
        b = G.simuler(env, reg)["trajectoire"]
        for nom, f in CHOCS_C3.items():
            a = G.simuler(env, reg, G.Programme(nom, f, nom), ref_traj=b)["trajectoire"]
            for h, t in HORIZONS.items():
                lignes.append({"choc": nom, "config": nom_env, "horizon": h, **indic(a, b, t)})
    df = pd.DataFrame(lignes)
    df.to_csv(RES / "c3_chocs.csv", index=False)
    L = ["# C3 — Chocs simples (R0, écarts à la référence ; Mésange 2017 : 1, 2, 3, 5, 10 ans, LT)", ""]
    for nom in CHOCS_C3:
        L += [f"## {nom}", ""]
        for v in ("PIB", "X", "M", "prix_conso", "balance_pt", "chomage_pt", "Zdev_%PIB"):
            t_ = df[df.choc == nom].pivot(index="config", columns="horizon", values=v)
            if v in MESANGE[nom]:
                t_.loc["Mésange 2017 (LT en 20)"] = MESANGE[nom][v]
            L += [f"### {v}", "", t_.round(2).to_markdown(), ""]
    (RES / "c3_chocs.md").write_text("\n".join(L))
    print("\n".join(L))
    return df


def programmes_(envs):
    tr = traductions()
    progs = {c: P.programme(tr[c][0]) for c in ("melenchon", "le_pen", "philippe")}
    reg = G.regime_central("R2", "centrale")
    lignes = []
    for nom_env, env in envs.items():
        r = G.simuler(env, reg); b = r["trajectoire"]
        for nom, pg in progs.items():
            a = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            for t in (2031, 2036, 2046):
                lignes.append({"programme": nom, "config": nom_env, "annee": t, **indicateurs(a, b, t),
                               "X_%": 100 * np.log(a.x[t] / b.x[t]), "M_%": 100 * np.log(a.m[t] / b.m[t])})
    df = pd.DataFrame(lignes)
    df.to_csv(RES / "c3_programmes.csv", index=False)
    L = ["# C3 — Programmes (R2 centrale, effort de la référence imposé)", ""]
    for t in (2031, 2036, 2046):
        L += [f"## {t}", "", df[df.annee == t].drop(columns="annee").set_index(["programme", "config"]).sort_index().round(2).to_markdown(), ""]
    (RES / "c3_programmes.md").write_text("\n".join(L))
    print("\n".join(L))
    return df


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else "tout"
    e1 = G.Environnement.charger("pC1", "part_constante")
    e3 = charger_pC3()
    envs = {"pC1 Z actif": e1, "pC1 Z=0": sans_z(e1), "pC3 Z actif": e3, "pC3 Z=0": sans_z(e3)}
    if quoi in ("chocs", "tout"):
        chocs(envs)
    if quoi in ("programmes", "tout"):
        programmes_(envs)


if __name__ == "__main__":
    main()
