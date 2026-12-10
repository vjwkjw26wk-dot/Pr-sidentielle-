"""Chantier C — effet des pénuries de main-d'œuvre sur les salaires relatifs et la production (panel européen).

Données ouvertes (Eurostat) :
- enquêtes de conjoncture harmonisées (Commission européenne) : part des entreprises citant le manque de main-d'œuvre
  comme facteur limitant — industrie (ei_bsin_q_r2, BS-FLP3-PC, trimestriel), services (ei_bsse_q_r2, BS-FLB3-PC,
  trimestriel), construction (ei_bsbu_m_r2, BS-FLBA4-PC, mensuel) ; part citant une demande insuffisante (contrôle) ;
- comptes nationaux annuels par branche (nama_10_a10 : D1 rémunérations, B1G VA en volume CLV15 ; nama_10_a10_e :
  salariés SAL_DC) : industrie = B-E, construction = F, services marchands = G-I + J + M_N + R-U.

Équations (pays c, secteur s, année t ; effets fixes pays × année α_ct et pays × secteur γ_cs) :
  (W) Δln w_cst = α_ct + γ_cs + θ_W · L_cs,t−1 + ε        (w : rémunération par salarié)
  (Q) Δln q_cst = α_ct + γ_cs + θ_Q · L_cst + δ · Dm_cst + ε   (q : VA en volume ; Dm : part « demande insuffisante »)
θ_W : surcroît de croissance du salaire du secteur, relativement aux autres secteurs du même pays la même année, par
point de part d'entreprises en pénurie. Erreurs types groupées par pays. Période 2005-2024 (2020-2021 exclues en
variante : chômage partiel et aides). Sortie : resultats/c4_salaires_tensions.json et .md.
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
from telechargement import eurostat  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
PAYS = ["AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "EL", "ES", "FI", "FR", "HR", "HU", "IE", "IT", "LT", "LU", "LV",
        "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"]
SECT = {"industrie": ["B-E"], "construction": ["F"], "services": ["G-I", "J", "M_N", "R-U"]}


def _annuel(d: dict, indic: str) -> pd.DataFrame:
    rows = []
    for k, v in d.items():
        if indic not in k:
            continue
        geo, per = k[-2], k[-1]
        rows.append((geo, int(str(per)[:4]), v))
    s = pd.DataFrame(rows, columns=["geo", "annee", "v"]).groupby(["geo", "annee"]).v.mean()
    return s


def enquetes() -> pd.DataFrame:
    f = {"freq": "Q", "s_adj": "SA", "unit": "PC", "geo": PAYS}
    ind = eurostat("ei_bsin_q_r2", {**{k: v for k, v in f.items() if k != "unit"}, "indic": ["BS-FLP3-PC", "BS-FLP2-PC"]},
                   nom="eurostat_ei_bsin_q_r2_flp_UE.json")
    ser = eurostat("ei_bsse_q_r2", {**{k: v for k, v in f.items() if k != "unit"}, "indic": ["BS-FLB3-PC", "BS-FLB2-PC"]},
                   nom="eurostat_ei_bsse_q_r2_flb_UE.json")
    con = eurostat("ei_bsbu_m_r2", {"freq": "M", "s_adj": "SA", "geo": PAYS, "indic": ["BS-FLBA4-PC", "BS-FLBA2-PC"]},
                   nom="eurostat_ei_bsbu_m_r2_flba_UE.json")
    out = []
    for nom, d, il, idm in (("industrie", ind, "BS-FLP3-PC", "BS-FLP2-PC"), ("services", ser, "BS-FLB3-PC", "BS-FLB2-PC"),
                            ("construction", con, "BS-FLBA4-PC", "BS-FLBA2-PC")):
        a = pd.DataFrame({"penurie": _annuel(d, il), "demande": _annuel(d, idm)}).reset_index()
        a["secteur"] = nom
        out.append(a)
    return pd.concat(out)


def comptes() -> pd.DataFrame:
    br = sum(SECT.values(), [])
    a = eurostat("nama_10_a10", {"geo": PAYS, "nace_r2": br, "na_item": ["D1"], "unit": "CP_MEUR"}, nom="eurostat_nama_10_a10_D1_UE.json")
    v = eurostat("nama_10_a10", {"geo": PAYS, "nace_r2": br, "na_item": ["B1G"], "unit": "CLV15_MEUR"}, nom="eurostat_nama_10_a10_B1G_clv_UE.json")
    e = eurostat("nama_10_a10_e", {"geo": PAYS, "nace_r2": br, "na_item": ["SAL_DC"], "unit": "THS_PER"}, nom="eurostat_nama_10_a10_e_sal_UE.json")

    def tab(d):
        rows = [(k[-3] if len(k) >= 3 else None, k[-2], int(k[-1]), val) for k, val in d.items()]
        # clés : (freq?, unit, nace, na_item, geo, time) selon le jeu ; on retrouve nace et geo par appartenance
        out = []
        for k, val in d.items():
            nace = next(x for x in k if x in br)
            geo = next(x for x in k if x in PAYS)
            out.append((nace, geo, int(k[-1]), val))
        return pd.DataFrame(out, columns=["nace", "geo", "annee", "v"]).set_index(["nace", "geo", "annee"]).v
    D1, Q, S = tab(a), tab(v), tab(e)
    rows = []
    for s, codes in SECT.items():
        d1 = sum(D1.xs(c, level=0) for c in codes)
        q = sum(Q.xs(c, level=0) for c in codes)
        sal = sum(S.xs(c, level=0) for c in codes)
        x = pd.DataFrame({"w": d1 / sal, "q": q}).reset_index()
        x["secteur"] = s
        rows.append(x)
    return pd.concat(rows)


def regression(df: pd.DataFrame, y: str, xs: list) -> dict:
    """MCO avec effets fixes pays×année et pays×secteur (double centrage itératif), erreurs groupées par pays."""
    d = df.dropna(subset=[y] + xs).copy()
    cols = [y] + xs
    z = d[cols].astype(float).copy()
    for _ in range(200):
        prev = z.copy()
        z = z - z.groupby([d.geo, d.annee]).transform("mean")
        z = z - z.groupby([d.geo, d.secteur]).transform("mean")
        if float((z - prev).abs().max().max()) < 1e-10:
            break
    X, Y = z[xs].values, z[y].values
    XtX = X.T @ X
    b = np.linalg.solve(XtX, X.T @ Y)
    u = Y - X @ b
    inv = np.linalg.inv(XtX)
    meat = np.zeros_like(XtX)
    for gg, idx in d.groupby("geo").indices.items():
        sg = X[idx].T @ u[idx]
        meat += np.outer(sg, sg)
    G, N, K = d.geo.nunique(), len(d), len(xs)
    V = inv @ meat @ inv * G / (G - 1) * (N - 1) / (N - K)
    se = np.sqrt(np.diag(V))
    return {"coef": dict(zip(xs, b.tolist())), "se": dict(zip(xs, se.tolist())), "n": int(N), "pays": int(G)}


def main():
    E = enquetes()
    C = comptes()
    df = C.merge(E, on=["geo", "annee", "secteur"], how="inner").sort_values(["geo", "secteur", "annee"])
    df["dlw"] = df.groupby(["geo", "secteur"]).w.transform(lambda s: np.log(s).diff())
    df["dlq"] = df.groupby(["geo", "secteur"]).q.transform(lambda s: np.log(s).diff())
    df["pen_1"] = df.groupby(["geo", "secteur"]).penurie.shift(1)
    df["pen_d"] = df.groupby(["geo", "secteur"]).penurie.diff()
    df = df[(df.annee >= 2005) & (df.annee <= 2024)]
    df = df[np.isfinite(df.dlw) | np.isfinite(df.dlq)]
    hors = df[~df.annee.isin([2020, 2021])]
    res = {
        "W_niveau_retarde": regression(df, "dlw", ["pen_1"]),
        "W_niveau_retarde_hors_2020_2021": regression(hors, "dlw", ["pen_1"]),
        "W_contemporain": regression(df, "dlw", ["penurie"]),
        "Q_penurie_et_demande": regression(df, "dlq", ["penurie", "demande"]),
        "Q_variation_penurie": regression(hors.assign(dem_d=hors.groupby(["geo", "secteur"]).demande.diff()), "dlq", ["pen_d", "dem_d"]),
    }
    fr = df[df.geo == "FR"].pivot(index="annee", columns="secteur", values="penurie")
    res["france_penurie_pct"] = {int(k): {s: (None if pd.isna(v) else round(float(v), 1)) for s, v in r.items()} for k, r in fr.iterrows()}
    res["moyenne_ue_penurie_pct"] = float(df.penurie.mean())
    res["ecart_type_intra_penurie_pct"] = float((df.penurie - df.groupby(["geo", "secteur"]).penurie.transform("mean")).std())
    OUT.mkdir(exist_ok=True)
    (OUT / "c4_salaires_tensions.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    L = ["# C4 — Pénuries de main-d'œuvre, salaires relatifs et production (panel UE, Eurostat)", "",
         f"Panel : {df.geo.nunique()} pays × 3 secteurs × 2005-2024 ; part moyenne d'entreprises citant le manque de main-d'œuvre : {res['moyenne_ue_penurie_pct']:.1f} % ; écart type intra (pays × secteur) : {res['ecart_type_intra_penurie_pct']:.1f} pts.", "",
         "| Équation | Variable | Coefficient | Erreur type | N | Pays |", "|---|---|---|---|---|---|"]
    for k, r in res.items():
        if not isinstance(r, dict) or "coef" not in r:
            continue
        for v in r["coef"]:
            L.append(f"| {k} | {v} | {r['coef'][v]:.5f} | {r['se'][v]:.5f} | {r['n']} | {r['pays']} |")
    L += ["", "Lecture : coefficient W = surcroît de croissance annuelle (log) du salaire par salarié d'un secteur, relativement aux autres secteurs du même pays la même année, par point de pourcentage d'entreprises du secteur déclarant une pénurie l'année précédente.",
          "", "France, part d'entreprises citant le manque de main-d'œuvre (%) :", "", fr.round(1).to_markdown()]
    (OUT / "c4_salaires_tensions.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
