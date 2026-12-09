"""L2-01 — Décomposition de la croissance française 1995-2019 par branche (EU KLEMS & INTANProd, édition 2025).

Recalcule, à partir des comptes de base (valeur ajoutée en volume, rémunérations du travail et du capital, indices de
services du travail et du capital), les contributions de Törnqvist à la croissance de la valeur ajoutée :
  Δln VA = v̄_L Δln L + v̄_K Δln K + PGF,   v̄_L = moyenne des parts LAB / VA_CP de t−1 et t, v̄_K = 1 − v̄_L,
et les confronte aux contributions publiées (VAConH + VAConLC pour le travail ; VAConTangNICT + VAConTangICT +
VAConIntang pour le capital ; VAConTFP). Décompose aussi le travail en heures et composition (capital humain) et le
capital en TIC, hors TIC et immatériel (contributions publiées).
Sorties : resultats/l201_decomposition.csv (branche × période), resultats/l201_controle.json, resultats/l201.md
Statut : [D] données EU KLEMS (comptes nationaux Eurostat retraités) ; [E] contributions recalculées.
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
from telechargement import telecharger

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
URL = "https://www.dropbox.com/s/9nboo27zfp89lia/FR_growth%20accounts.xlsx?dl=1"
PERIODES = {"1995-2019": (1996, 2019), "1995-2007": (1996, 2007), "2008-2019": (2008, 2019)}


def feuilles():
    x = pd.read_excel(telecharger(URL, "euklems2025_FR_growth_accounts.xlsx"), sheet_name=None)
    out = {}
    for k, d in x.items():
        if k == "Legend":
            continue
        ans = [c for c in d.columns if str(c).isdigit()]
        out[k] = d.set_index("nace_r2_code")[ans].rename(columns=int).astype(float)
    return out


def main():
    f = feuilles()
    va, lab, cap = f["VA_CP"], f["LAB"], f["CAP"]
    vL = (lab / va).clip(0, 1)
    vbL = (vL + vL.shift(1, axis=1)) / 2
    dl = lambda s: 100 * np.log(s / s.shift(1, axis=1))  # noqa: E731
    con_L = vbL * dl(f["LAB_QI"])
    con_K = (1 - vbL) * dl(f["CAP_QI"])
    g = dl(f["VA_Q"])
    tfp = g - con_L - con_K
    pub_L = f["VAConH"] + f["VAConLC"]
    pub_K = f["VAConTangNICT"] + f["VAConTangICT"] + f["VAConIntang"]
    ctl = {}
    for nom, a, b in (("travail", con_L, pub_L), ("capital", con_K, pub_K), ("pgf", tfp, f["VAConTFP"]), ("va", g, f["VA_G"])):
        e = (a - b).loc[:, 1996:2019].abs()
        ctl[nom] = {"ecart_moyen_pt": float(np.nanmean(e.values)), "ecart_p95_pt": float(np.nanpercentile(e.values, 95)),
                    "ecart_total_economie_moyen_pt": float(e.loc["TOT"].mean()) if "TOT" in e.index else None}
    rows = []
    for br in f["VA_G"].index:
        for p, (a0, a1) in PERIODES.items():
            sl = slice(a0, a1)
            m = lambda s: float(s.loc[br, sl].mean()) if br in s.index else np.nan  # noqa: E731
            rows.append({"branche": br, "periode": p, "croissance_va": m(f["VA_G"]), "heures": m(f["VAConH"]),
                         "composition_travail": m(f["VAConLC"]), "capital_tic": m(f["VAConTangICT"]),
                         "capital_hors_tic": m(f["VAConTangNICT"]), "immateriel": m(f["VAConIntang"]), "pgf": m(f["VAConTFP"]),
                         "travail_recalcule": m(con_L), "capital_recalcule": m(con_K), "pgf_recalculee": m(tfp)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "l201_decomposition.csv", index=False)
    (OUT / "l201_controle.json").write_text(json.dumps(ctl, indent=1))
    t = df[df.branche == "TOT"].set_index("periode")
    L = ["# L2-01 — Sources de la croissance de la valeur ajoutée, France (EU KLEMS 2025), points de % par an", "",
         "| Période | Croissance VA | Heures | Composition du travail | Capital TIC | Capital hors TIC | Immatériel | PGF |", "|---|---|---|---|---|---|---|---|"]
    for p, r in t.iterrows():
        L.append(f"| {p} | {r.croissance_va:.2f} | {r.heures:.2f} | {r.composition_travail:.2f} | {r.capital_tic:.2f} | {r.capital_hors_tic:.2f} | {r.immateriel:.2f} | {r.pgf:.2f} |")
    L += ["", "Contrôle (recalcul de Törnqvist contre contributions publiées, toutes branches, 1996-2019) : " +
          "; ".join(f"{k} écart moyen {v['ecart_moyen_pt']:.3f} pt (95e centile {v['ecart_p95_pt']:.3f})" for k, v in ctl.items())]
    (OUT / "l201.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
