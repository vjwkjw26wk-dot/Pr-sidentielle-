"""v1.2 — tableaux de synthèse à partir des campagnes phase9 (résultats/*.pkl et *_synthese.csv).
Sorties : phase9/resultats/tab_*.csv (lues par rapport_v11/generer.py)."""
import pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd

OUT = R / "phase9" / "resultats"
NOMS = {"melenchon": "Mélenchon (LFI)", "le_pen": "Le Pen (RN)", "philippe": "Philippe (Horizons)"}
COLS = ["PIB (%)", "emploi (milliers)", "chômage (pt)", "salaire réel (%)", "prix (%)", "pouvoir d'achat (%)",
        "solde (pt PIB)", "dette (pt PIB)"]


def syn(c):
    return pd.read_csv(OUT / f"{c}_synthese.csv").set_index(["simulation", "horizon"])


def ligne(s, sim, h, cols=COLS):
    try:
        return s.loc[(sim, h), cols]
    except KeyError:
        return pd.Series(np.nan, index=cols)


def avant_apres():
    rows = []
    for c, n in NOMS.items():
        s = syn(c)
        for h in (5, 10, 20):
            for sim, lab in (("A_v11", "v1.1"), ("A", "v1.2")):
                rows.append({"programme": n, "horizon (ans)": h, "version": lab, **ligne(s, sim, h).to_dict()})
    return pd.DataFrame(rows)


def fourchettes():
    rows = []
    for c, n in NOMS.items():
        s = syn(c)
        for h in (5, 10, 20):
            sims = [x for x in s.index.get_level_values(0).unique() if x == "A" or x.startswith("A:")
                    and not x.startswith("A:regime") and "|" not in x]
            v = s.loc[[(x, h) for x in sims if (x, h) in s.index], COLS]
            rows.append({"programme": n, "horizon (ans)": h, **{f"{k} bas": v[k].min() for k in COLS[:1] + COLS[2:3] + COLS[7:]},
                         **{f"{k} central": s.loc[("A", h), k] for k in COLS[:1] + COLS[2:3] + COLS[7:]},
                         **{f"{k} haut": v[k].max() for k in COLS[:1] + COLS[2:3] + COLS[7:]}})
    return pd.DataFrame(rows)


def variantes(c, prefixe):
    s = syn(c)
    sims = [x for x in s.index.get_level_values(0).unique() if x.startswith(prefixe) and "|" not in x]
    rows = []
    for sim in sims:
        for h in (5, 10, 20):
            rows.append({"simulation": sim, "horizon (ans)": h, **ligne(s, sim, h).to_dict()})
    return pd.DataFrame(rows)


def chaine(c, mid):
    """Décomposition de la chaîne d'une mesure (retraites, 35 h) : écarts à sa référence aux horizons 5 et 10 ans."""
    D = pickle.load(open(OUT / f"{c}.pkl", "rb"))["trajectoires"]
    a, b = D[f"mesure:{mid}"], D[f"mesure:{mid}|ref"]
    rows = []
    for h, t in ((5, 2031), (10, 2036), (20, 2046)):
        y = b.pib_nominal[t]
        rows.append({"mesure": mid, "horizon (ans)": h,
                     "population active (milliers)": a.population_active[t] - b.population_active[t],
                     "emploi (milliers)": a.emploi[t] - b.emploi[t], "chômage (pt)": a.chomage[t] - b.chomage[t],
                     "prestations (pt PIB)": 100 * (a.prestations[t] / a.pib_nominal[t] - b.prestations[t] / y),
                     "cotisations (pt PIB)": 100 * (a.cotisations[t] / a.pib_nominal[t] - b.cotisations[t] / y),
                     "consommation (%)": 100 * np.log(a.c[t] / b.c[t]), "PIB (%)": 100 * np.log(a.pib[t] / b.pib[t]),
                     "solde (pt PIB)": a.solde_pib[t] - b.solde_pib[t], "dette (pt PIB)": a.dette_pib[t] - b.dette_pib[t]})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    avant_apres().to_csv(OUT / "tab_avant_apres.csv", index=False)
    fourchettes().to_csv(OUT / "tab_fourchettes.csv", index=False)
    variantes("melenchon", "A:").to_csv(OUT / "tab_variantes_lfi.csv", index=False)
    variantes("melenchon", "seul:").to_csv(OUT / "tab_100md_seul.csv", index=False)
    pd.concat([variantes(c, "mesure:" + m) for c, m in (("melenchon", "L24"), ("melenchon", "L04"), ("philippe", "H06"),
                                                        ("philippe", "H08"))]).to_csv(OUT / "tab_mesures_v12.csv", index=False)
    pd.concat([chaine(c, m) for c, m in (("melenchon", "L34"), ("le_pen", "P08"), ("philippe", "H05"),
                                         ("philippe", "H06"))]).to_csv(OUT / "tab_chaines.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    for f in ("tab_avant_apres", "tab_100md_seul", "tab_mesures_v12", "tab_chaines"):
        print(f); print(pd.read_csv(OUT / f"{f}.csv").round(2).to_string())
