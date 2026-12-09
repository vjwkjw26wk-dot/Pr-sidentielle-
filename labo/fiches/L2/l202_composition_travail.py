"""L2-02 — Indice de qualité (composition) du travail par niveau d'éducation, âge et sexe (EU KLEMS 2025).

Indice de Törnqvist : Δln Q = Σ_c w̄_c Δln h_c, où h_c = part de l'emploi (heures) de la cellule c (3 niveaux
d'éducation × 3 âges × 2 sexes) et w̄_c la part moyenne de la cellule dans la masse salariale (t−1, t). La croissance de
la composition est comparée à celle publiée (LAB_QI / heures : VAConLC / v̄_L). Salaires relatifs par éducation :
(part de la masse salariale) / (part de l'emploi), qui servent de rendements dans le module de capital humain.
Sorties : resultats/l202_composition.json, l202.md
Statuts : [D] EU KLEMS ; [E] indice recalculé.
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
from telechargement import telecharger

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
URL = "https://www.dropbox.com/s/yn7pbrgyo3rgu8z/FR_labour%20accounts.xlsx?dl=1"
URLG = "https://www.dropbox.com/s/9nboo27zfp89lia/FR_growth%20accounts.xlsx?dl=1"


def charger():
    x = pd.read_excel(telecharger(URL, "euklems2025_FR_labour_accounts.xlsx"), sheet_name=None)
    ans = [c for c in x["Share_E"].columns if str(c).isdigit()]
    E = x["Share_E"].set_index(["code", "education", "age", "gender"])[ans].astype(float).rename(columns=int)
    W = x["Share_W"].set_index(["code", "education", "age", "gender"])[ans].astype(float).rename(columns=int)
    return E, W


def indice(E, W, code):
    e, w = E.loc[code], W.loc[code]
    e, w = e / e.sum(), w / w.sum()
    out = {}
    for t in e.columns[1:]:
        wb = (w[t] + w[t - 1]) / 2
        ok = (e[t] > 0) & (e[t - 1] > 0)
        out[t] = float(100 * (wb[ok] * np.log(e[t][ok] / e[t - 1][ok])).sum())
    return pd.Series(out)


def main():
    E, W = charger()
    g = pd.read_excel(telecharger(URLG, "euklems2025_FR_growth_accounts.xlsx"), sheet_name=None)
    f = lambda k: g[k].set_index("nace_r2_code")[[c for c in g[k].columns if str(c).isdigit()]].astype(float).rename(columns=int)  # noqa: E731
    vL = (f("LAB") / f("VA_CP")).clip(0, 1); vbL = (vL + vL.shift(1, axis=1)) / 2
    pub = (f("VAConLC") / vbL)
    res = {}
    for code in ("TOT", "MARKT", "C", "F", "G", "J", "M", "N", "O", "P", "Q"):
        if code not in E.index.get_level_values(0):
            continue
        s = indice(E, W, code)
        p = pub.loc[code].reindex(s.index) if code in pub.index else pd.Series(dtype=float)
        res[code] = {"composition_1996_2019_pt_an": float(s.loc[1996:2019].mean()),
                     "publie_1996_2019_pt_an": float(p.loc[1996:2019].mean()) if len(p) else None,
                     "correlation_annuelle": float(np.corrcoef(s.loc[1996:2019], p.loc[1996:2019])[0, 1]) if len(p) else None}
    e, w = E.loc["TOT"], W.loc["TOT"]
    rel = {}
    for t in (1995, 2007, 2019, int(e.columns[-1])):
        by = (w[t].groupby(level="education").sum() / w[t].sum()) / (e[t].groupby(level="education").sum() / e[t].sum())
        sh = e[t].groupby(level="education").sum() / e[t].sum()
        rel[t] = {"salaire_relatif": by.round(3).to_dict(), "part_emploi": sh.round(3).to_dict()}
    out = {"indice": res, "salaires_relatifs_education": rel,
           "note": "codage EU KLEMS déduit des données (salaires relatifs et parts) : 1 = élevé (CITE 5-8), 2 = intermédiaire (3-4), 3 = faible (0-2) ; agrégat TOT incomplet avant 2008 (indice recalculé = composition au sein de l agrégat, sans réallocation entre branches)"}
    (OUT / "l202_composition.json").write_text(json.dumps(out, indent=1, default=str))
    L = ["# L2-02 — Composition du travail (capital humain), France, EU KLEMS 2025", "",
         "| Branche | Indice recalculé (pt/an, 1996-2019) | Publié (pt/an) | Corrélation annuelle |", "|---|---|---|---|"]
    for k, v in res.items():
        L.append(f"| {k} | {v['composition_1996_2019_pt_an']:.2f} | {v['publie_1996_2019_pt_an']:.2f} | {v['correlation_annuelle']:.2f} |")
    L += ["", "Salaires relatifs (masse salariale / emploi) et parts de l'emploi par niveau d'éducation (ensemble) :", ""]
    for t, v in rel.items():
        L.append(f"- {t} : salaires relatifs {v['salaire_relatif']} ; parts {v['part_emploi']}")
    (OUT / "l202.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
