"""D4 — Estimation empirique de φ : part d'une variation d'emploi public qui
modifie durablement le chômage.

Données : OCDE Economic Outlook n°120 (data/raw/oecd_eo120_emploi_public.csv),
22 pays, 1970-2025 (projections exclues). Variables : EG emploi des
administrations publiques, ET emploi total, LF population active, UN chômeurs,
POP1574 population 15-74 ans.

Décomposition comptable d'un emploi public supplémentaire (par personne de
15-74 ans) :
    dEP = -c   (éviction de l'emploi privé, effets de demande inclus)
    dLF =  p   (participation)
    dU  =  p - (1 - c)
    φ   = -dU/dEG = 1 - c - p   (part qui réduit le chômage)
φ = 1 : pas d'éviction ni de participation ; φ = 0 : éviction complète.
Le profil retardé (0 à 4 ans) mesure les délais de reconversion.

Spécifications : différences premières avec effets fixes pays et année ;
retards distribués ; différences longues sur 5 ans ; instrument = variation
retardée ; asymétrie créations / suppressions ; France seule.
"""
import numpy as np, pandas as pd, json, pathlib

ICI = pathlib.Path(__file__).parent
RAW = ICI.parents[2] / "data" / "raw" / "oecd_eo120_emploi_public.csv"
OUT = ICI / "resultats"; OUT.mkdir(exist_ok=True)

d = pd.read_csv(RAW)
d = d[(d.TIME_PERIOD <= 2025) & (d.REF_AREA != "EA17")]
w = d.pivot_table(index=["REF_AREA", "TIME_PERIOD"], columns="MEASURE", values="OBS_VALUE")
w = w.dropna(subset=["EG", "ET", "LF", "UN", "POP1574"]).copy()
w.index.names = ["pays", "an"]
for v in ["EG", "ET", "LF", "UN"]:
    w[v.lower()] = w[v] / w["POP1574"]
w["ep"] = w["et"] - w["eg"]
w["lgdp"] = np.log(w["GDPV"]) if "GDPV" in w else np.nan


def ols(y, X, cluster=None):
    X = np.column_stack(X) if isinstance(X, list) else X
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    XtXi = np.linalg.pinv(X.T @ X)
    if cluster is None:
        V = XtXi * (e @ e) / (len(y) - X.shape[1])
    else:  # écarts-types groupés par pays
        meat = np.zeros((X.shape[1], X.shape[1]))
        for g in np.unique(cluster):
            s = X[cluster == g].T @ e[cluster == g]
            meat += np.outer(s, s)
        G = len(np.unique(cluster))
        V = XtXi @ meat @ XtXi * G / max(G - 1, 1)
    ols.V = V
    return b, np.sqrt(np.diag(V))


def demean2(df, cols):
    """Retire effets fixes pays et année (within par itérations)."""
    z = df[cols].copy()
    for _ in range(50):
        z = z - z.groupby(level="pays").transform("mean")
        z = z - z.groupby(level="an").transform("mean")
    return z


def estimer(h=1, retards=0, periode=(1971, 2025), sous=None, iv=False, signe=None, pib=False, niveaux=False):
    g = w.groupby(level="pays")
    D = pd.DataFrame(index=w.index)
    for v in ["eg", "ep", "lf", "un"]:
        D["d_" + v] = w[v] if niveaux else g[v].diff(h)
    if pib:  # contrôle de croissance (comparabilité Behar-Mok ; « mauvais contrôle » : absorbe les effets de demande)
        D["d_pib"] = g["lgdp"].diff(h)
    for k in range(1, retards + 1):
        D[f"d_eg_l{k}"] = D.groupby(level="pays")["d_eg"].shift(k * h)
    if iv:
        D["z"] = D.groupby(level="pays")["d_eg"].shift(h)
    D = D.dropna()
    an = D.index.get_level_values("an")
    D = D[(an >= periode[0]) & (an <= periode[1])]
    if sous is not None:
        D = D[D.index.get_level_values("pays").isin(sous)]
    if h > 1:  # différences longues non chevauchantes
        D = D[(D.index.get_level_values("an") - periode[0]) % h == 0]
    xs = ["d_eg"] + [f"d_eg_l{k}" for k in range(1, retards + 1)] + (["d_pib"] if pib else [])
    if signe is not None:
        D = D.assign(d_eg_pos=D.d_eg.clip(lower=0), d_eg_neg=D.d_eg.clip(upper=0))
        xs = ["d_eg_pos", "d_eg_neg"]
    cols = ["d_ep", "d_lf", "d_un"] + xs + (["z"] if iv else [])
    Z = demean2(D, cols) if D.index.get_level_values("pays").nunique() > 1 else D[cols] - D[cols].mean()
    cl = D.index.get_level_values("pays").values
    res = {"n": int(len(D)), "pays": int(len(set(cl)))}
    for y in ["d_ep", "d_lf", "d_un"]:
        if iv:
            pi, _ = ols(Z["d_eg"].values, [Z["z"].values])
            xhat = Z["z"].values * pi[0]
            b, se = ols(Z[y].values, [xhat], cluster=cl)
            res["premier_etage_coef"] = float(pi[0])
        else:
            b, se = ols(Z[y].values, [Z[x].values for x in xs], cluster=cl if len(set(cl)) > 1 else None)
        res[y] = {x: (round(float(bi), 3), round(float(si), 3)) for x, bi, si in zip(xs, b, se)}
        if pib:
            b, se = b[:-1], se[:-1]; ols.V = ols.V[:-1, :-1]
            res[y] = {x: v for x, v in res[y].items() if x != "d_pib"}
        res[y + "_cumul"] = round(float(b.sum()), 3) if retards else None
        if retards:
            res[y + "_cumul_se"] = round(float(np.sqrt(np.ones(len(b)) @ ols.V @ np.ones(len(b)))), 3)
    # φ = -dU/dEG (cumulé sur les retards)
    if signe is None:
        bu = sum(v[0] for v in res["d_un"].values())
        res["phi"] = round(-bu, 3)
    else:
        res["phi_creations"] = round(-res["d_un"]["d_eg_pos"][0], 3)
        res["phi_suppressions"] = round(-res["d_un"]["d_eg_neg"][0], 3)
    return res


specs = {
    "S1 diff. 1 an, EF pays+année, 1971-2025": dict(),
    "S2 retards 0-4 ans (délais de reconversion)": dict(retards=4),
    "S3 diff. longues 5 ans": dict(h=5),
    "S4 IV variation retardée": dict(iv=True),
    "S5 asymétrie créations/suppressions": dict(signe=True),
    "S6 période 1990-2025": dict(periode=(1990, 2025), retards=4),
    "S7 période 1971-1999 (proche Algan et al.)": dict(periode=(1971, 1999), retards=4),
    "S8 Europe continentale + nordiques": dict(retards=4, sous=["BEL", "DNK", "ESP", "FIN", "FRA", "ITA", "NLD", "NOR", "PRT", "SWE", "LUX"]),
    "S11 diff. 1 an + contrôle croissance du PIB": dict(pib=True),
    "S12 niveaux, EF pays+année (forme Algan et al. / Behar-Mok)": dict(niveaux=True),
    "S9 France seule, retards 0-4": dict(retards=4, sous=["FRA"]),
    "S10 France seule, diff. 5 ans": dict(h=5, sous=["FRA"]),
}
R = {k: estimer(**v) for k, v in specs.items()}
(OUT / "d4_phi.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))

lignes = ["| Spécification | n | emploi privé dEP/dEG | participation dLF/dEG | dU/dEG | φ |", "|---|---|---|---|---|---|"]
for k, r in R.items():
    def tot(y):
        if r.get(y + "_cumul") is not None:
            return f"{r[y + '_cumul']:+.2f} ({r[y + '_cumul_se']:.2f})"
        vals = list(r[y].values())
        return " / ".join(f"{b:+.2f} ({s:.2f})" for b, s in vals)
    phi = r.get("phi", f"cré. {r.get('phi_creations')} / supp. {r.get('phi_suppressions')}")
    lignes.append(f"| {k} | {r['n']} | {tot('d_ep')} | {tot('d_lf')} | {tot('d_un')} | {phi} |")
(OUT / "d4_phi.md").write_text("\n".join(lignes) + "\n")
print("\n".join(lignes))
