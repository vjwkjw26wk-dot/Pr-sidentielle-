"""Figures et tableaux du rapport économique v3.0 (V6). Usage : python3 rapport_v30/figures.py
Lit les résultats versionnés ou régénérables (labo/fiches/V3, V4, V6) et écrit rapport_v30/figures/*.pdf|png et
rapport_v30/tableaux/*.md (inclus dans rapport.md)."""
import json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests")]
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

F = pathlib.Path(__file__).parent / "figures"; F.mkdir(exist_ok=True)
T = pathlib.Path(__file__).parent / "tableaux"; T.mkdir(exist_ok=True)
V3 = R / "labo/fiches/V3/resultats"; V4 = R / "labo/fiches/V4/resultats"; V6 = R / "labo/fiches/V6/resultats"
NOMS = {"melenchon": "Mélenchon", "le_pen": "Le Pen", "philippe": "Philippe"}
COUL = {"melenchon": "#c0392b", "le_pen": "#1f4e9c", "philippe": "#e6a700", "reference": "#555555",
        "C1": "#2e8b57", "C2": "#6a3d9a", "C3": "#17becf", "C3b": "#7fb3d5"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 150})


def sauver(fig, nom):
    fig.tight_layout()
    fig.savefig(F / f"{nom}.pdf"); fig.savefig(F / f"{nom}.png", dpi=150)
    plt.close(fig)


def md(df, nom, fmt="{:.2f}"):
    d = df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]):
            d[c] = d[c].map(lambda x: "" if pd.isna(x) else fmt.format(x).replace(".", ",").replace("-", "−"))
    # libellés regroupés : évite les colonnes étroites qui se chevauchent dans les tableaux larges
    if "Programme" in d.columns and "Bloc de mesures" in d.columns:
        d["Bloc de mesures"] = d["Programme"].astype(str) + " — " + d["Bloc de mesures"].astype(str)
        d = d.drop(columns="Programme")
    for k in ("Programme", "Combinaison"):
        if k in d.columns and "Année" in d.columns:
            d[k] = d[k].astype(str) + " " + d["Année"].astype(str)
            d = d.drop(columns="Année")
    # colonnes de texte : en-tête élargi (espaces insécables) pour que pandoc leur donne une largeur suffisante
    ren = {}
    for c in d.columns:
        if d[c].dtype == object:
            L = int(d[c].astype(str).map(len).max()) if len(d) else 0
            L = min(L, 26)
            if len(str(c)) < L + 7:
                ren[c] = str(c) + "\u00a0" * (L + 7 - len(str(c)))
    d = d.rename(columns=ren)
    (T / f"{nom}.md").write_text(latex_table(d))


def latex_table(d):
    """Tableau LaTeX (longtable) à largeurs explicites : colonnes de texte larges, colonnes numériques alignées à droite."""
    esc = lambda x: str(x).replace("\u00a0", " ").strip().replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")
    txt = [d[c].astype(str).str.contains(r"[A-Za-zéèàç]", regex=True).any() for c in d.columns]
    poids = [min(max(d[c].astype(str).map(len).max(), 8), 30) if t else 8 for c, t in zip(d.columns, txt)]
    tot = sum(poids); n = len(poids)
    spec = "".join((">{\\raggedright\\arraybackslash}" if t else ">{\\raggedleft\\arraybackslash}") +
                   f"p{{\\dimexpr {p / tot:.3f}\\linewidth-2\\tabcolsep\\relax}}" for p, t in zip(poids, txt))
    tete = " & ".join("\\textbf{" + esc(c) + "}" for c in d.columns) + " \\\\"
    lignes = [" & ".join(esc(v) for v in r) + " \\\\" for r in d.itertuples(index=False)]
    corps = "\n".join(lignes)
    return ("```{=latex}\n{\\small\\setlength{\\tabcolsep}{3pt}\n\\begin{longtable}{" + spec + "}\n\\toprule\n" + tete +
            "\n\\midrule\n\\endhead\n" + corps + "\n\\bottomrule\n\\end{longtable}}\n```\n")


ref = pickle.load(open(V3 / "v301_reference_p5.pkl", "rb"))
b = ref["macro"]
syn = json.loads((V3 / "v302_synthese_p5.json").read_text())
prog = {c: pickle.load(open(V3 / f"v301_{c}_p5.pkl", "rb")) for c in NOMS}
ANS = list(range(2024, 2037))

# ------------------------------------------------------------------ F1 référence
fig, ax = plt.subplots(1, 4, figsize=(11, 2.8))
g = 100 * np.log(b.pib / b.pib.shift(1))
ax[0].bar(ANS, g.loc[ANS], color="#777"); ax[0].set_title("Croissance du PIB (%)")
ax[1].plot(ANS, b.chomage.loc[ANS], color="#333"); ax[1].set_title("Chômage (%)")
ax[2].plot(ANS, b.dette_pib.loc[ANS], color="#333"); ax[2].set_title("Dette publique (% du PIB)")
ax[3].plot(ANS, b.solde_pib.loc[ANS], color="#333", label="solde"); ax[3].plot(ANS, b.solde_primaire_pib.loc[ANS], "--", color="#999", label="solde primaire")
ax[3].set_title("Solde public (% du PIB)"); ax[3].legend(frameon=False, fontsize=7)
sauver(fig, "f01_reference")

# tableau de référence
tab = pd.DataFrame({"Année": [2024, 2027, 2031, 2036],
                    "Croissance (%)": [float(g[t]) for t in (2024, 2027, 2031, 2036)],
                    "Chômage (%)": [float(b.chomage[t]) for t in (2024, 2027, 2031, 2036)],
                    "Inflation (%)": [float(100 * np.log(b.pc[t] / b.pc[t - 1])) for t in (2024, 2027, 2031, 2036)],
                    "Solde (% PIB)": [float(b.solde_pib[t]) for t in (2024, 2027, 2031, 2036)],
                    "Dette (% PIB)": [float(b.dette_pib[t]) for t in (2024, 2027, 2031, 2036)],
                    "Intérêts (% recettes)": [float(100 * b.interets[t] / b.recettes[t]) for t in (2024, 2027, 2031, 2036)]})
tab["Année"] = tab["Année"].astype(str)
md(tab, "t01_reference", "{:.1f}")

# ------------------------------------------------------------------ F2 effets macro des programmes
fig, ax = plt.subplots(2, 3, figsize=(11, 5.4))
series = [("PIB (%)", lambda a: 100 * np.log(a.pib / b.pib)), ("Emploi (milliers)", lambda a: a.emploi - b.emploi),
          ("Chômage (points)", lambda a: a.chomage - b.chomage), ("Prix à la consommation (%)", lambda a: 100 * np.log(a.pc / b.pc)),
          ("Revenu disponible réel (%)", lambda a: 100 * np.log(a.rdb / a.pc / (b.rdb / b.pc))),
          ("Dette publique (points de PIB)", lambda a: a.dette_pib - b.dette_pib)]
for k, (tit, f) in enumerate(series):
    x = ax.flat[k]
    for c in NOMS:
        y = f(prog[c]["macro_D"]).loc[2026:2036]
        x.plot(y.index, y.values, color=COUL[c], label=NOMS[c], lw=1.8)
    x.axhline(0, color="k", lw=0.6); x.set_title(tit)
ax.flat[0].legend(frameon=False, fontsize=7)
sauver(fig, "f02_macro_programmes")

rows = []
for c in NOMS:
    a = prog[c]["macro_D"]
    for t in (2031, 2036):
        rows.append({"Programme": NOMS[c], "Année": str(t), "PIB (%)": float(100 * np.log(a.pib[t] / b.pib[t])),
                     "PIB/hab. (%)": float(100 * np.log(a.pib[t] / b.pib[t])),
                     "Emploi (milliers)": float(a.emploi[t] - b.emploi[t]), "Chômage (pt)": float(a.chomage[t] - b.chomage[t]),
                     "Salaire réel (%)": float(100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t]))),
                     "Prix (%)": float(100 * np.log(a.pc[t] / b.pc[t])),
                     "RDB réel (%)": float(100 * np.log(a.rdb[t] / a.pc[t] / (b.rdb[t] / b.pc[t]))),
                     "Investissement (%)": float(100 * np.log(a.fbcf[t] / b.fbcf[t])),
                     "Solde (pt PIB)": float(a.solde_pib[t] - b.solde_pib[t]), "Dette (pt PIB)": float(a.dette_pib[t] - b.dette_pib[t])})
md(pd.DataFrame(rows), "t02_macro_programmes", "{:.1f}")

# ------------------------------------------------------------------ F3 niveau de vie : S / H / D
lab = ["S statique\n(2024)", "H hybride\n(v1.2)", "D dynamique\n(+ boucle)"]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
for k, t in enumerate(("2031", "2036")):
    for i, c in enumerate(NOMS):
        o = syn["programmes"][c]
        v = [o["S"]["moyen_pct"], o["H"][t]["moyen_pct"], o["D"][t]["global"]["pct"]]
        ax[k].bar(np.arange(3) + (i - 1) * 0.27, v, width=0.27, color=COUL[c], label=NOMS[c])
    ax[k].set_xticks(range(3)); ax[k].set_xticklabels(lab); ax[k].axhline(0, color="k", lw=0.6)
    ax[k].set_title(f"Niveau de vie réel moyen, {t} (% d'écart à la référence)")
ax[0].legend(frameon=False, fontsize=7)
sauver(fig, "f03_niveau_de_vie_methodes")

# ------------------------------------------------------------------ F4 déciles (décile de 2024), D et H, 2036
fig, ax = plt.subplots(1, 3, figsize=(11, 3.0), sharey=False)
for k, c in enumerate(NOMS):
    o = syn["programmes"][c]
    for t, st in (("2031", ":"), ("2036", "-")):
        d = o["D"][t]["decile_2024"]
        y = [d[str(i)]["pct"] for i in range(1, 11)]
        ax[k].plot(range(1, 11), y, st, color=COUL[c], lw=1.8, label=f"dynamique {t}")
    h = o["H"]["2036"]["deciles"]
    ax[k].plot(range(1, 11), [h[str(i)] for i in range(1, 11)], "--", color="#888", lw=1.2, label="hybride 2036")
    ax[k].axhline(0, color="k", lw=0.6); ax[k].set_title(NOMS[c]); ax[k].set_xticks(range(1, 11)); ax[k].set_xlabel("décile de niveau de vie en 2024")
ax[0].set_ylabel("% du niveau de vie réel"); ax[0].legend(frameon=False, fontsize=7)
sauver(fig, "f04_deciles")

# ------------------------------------------------------------------ F5 générations
GEN = ["avant 1945", "1945-1954", "1955-1964", "1965-1974", "1975-1984", "1985-1994", "1995-2009", "après 2010"]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.2), sharey=True)
for k, t in enumerate(("2031", "2036")):
    for i, c in enumerate(NOMS):
        d = syn["programmes"][c]["D"][t]["generation"]
        ax[k].bar(np.arange(len(GEN)) + (i - 1) * 0.27, [d.get(gg, {}).get("pct", np.nan) for gg in GEN], width=0.27, color=COUL[c], label=NOMS[c])
    ax[k].set_xticks(range(len(GEN))); ax[k].set_xticklabels(GEN, rotation=35, ha="right"); ax[k].axhline(0, color="k", lw=0.6)
    ax[k].set_title(f"Par génération de naissance de la personne de référence, {t}")
ax[0].set_ylabel("% du niveau de vie réel"); ax[0].legend(frameon=False, fontsize=7)
sauver(fig, "f05_generations")

# ------------------------------------------------------------------ F6 gagnants / perdants et tableau distributif
rows = []
for c in NOMS:
    o = syn["programmes"][c]
    for t in ("2031", "2036"):
        D = o["D"][t]
        rows.append({"Programme": NOMS[c], "Année": t, "Moyen (%)": D["global"]["pct"],
                     "Médian (%)": 100 * (D["mediane_programme"] / D["mediane_reference"] - 1),
                     "Gagnants (%)": 100 * D["global"]["gagnants"], "Perdants (%)": 100 * D["global"]["perdants"],
                     "D1 (%)": D["decile_2024"]["1"]["pct"], "D5 (%)": D["decile_2024"]["5"]["pct"], "D10 (%)": D["decile_2024"]["10"]["pct"],
                     "Pauvreté (pt)": D["pauvrete_programme"] - D["pauvrete_reference"], "Gini (×100)": 100 * (D["gini_programme"] - D["gini_reference"])})
dist = pd.DataFrame(rows)
md(dist, "t03_distribution", "{:.1f}")
fig, ax = plt.subplots(figsize=(7, 2.6))
y = np.arange(6)
lbl = [f"{r['Programme']} {r['Année']}" for _, r in dist.iterrows()]
ax.barh(y, dist["Gagnants (%)"], color="#2e8b57", label="gagnants (> +0,5 %)")
ax.barh(y, -dist["Perdants (%)"], color="#c0392b", label="perdants (< −0,5 %)")
ax.set_yticks(y); ax.set_yticklabels(lbl); ax.axvline(0, color="k", lw=0.6); ax.set_xlabel("% des personnes")
ax.legend(frameon=False, fontsize=7, loc="lower right")
sauver(fig, "f06_gagnants_perdants")

# tableau par groupes
rows = []
for c in NOMS:
    D = syn["programmes"][c]["D"]["2036"]
    for grp, cle in (("statut", "statut"), ("famille", "famille"), ("âge", "age")):
        for k, v in D[cle].items():
            rows.append({"Programme": NOMS[c], "Groupe": grp, "Catégorie": k, "Effet 2036 (%)": v["pct"],
                         "Perdants (%)": 100 * v["perdants"]})
md(pd.DataFrame(rows).pivot_table(index=["Groupe", "Catégorie"], columns="Programme", values="Effet 2036 (%)").reset_index(), "t04_groupes", "{:.1f}")

# ------------------------------------------------------------------ F7 V3-02 : ce qui change
old = json.loads((V3 / "v2" / "v302_synthese_p5.json").read_text()) if (V3 / "v2" / "v302_synthese_p5.json").exists() else None
if old:
    rows = []
    for c in NOMS:
        for t in ("2031", "2036"):
            o, n = old["programmes"][c]["D"][t], syn["programmes"][c]["D"][t]
            rows.append({"Programme": NOMS[c], "Année": t, "Moyen avant": o["global"]["pct"], "Moyen V3-02": n["global"]["pct"],
                         "Gén. 1955-64 avant": o["generation"]["1955-1964"]["pct"], "Gén. 1955-64 V3-02": n["generation"]["1955-1964"]["pct"],
                         "Gén. 1965-74 avant": o["generation"]["1965-1974"]["pct"], "Gén. 1965-74 V3-02": n["generation"]["1965-1974"]["pct"],
                         "Retraités avant": o["statut"]["retraité"]["pct"], "Retraités V3-02": n["statut"]["retraité"]["pct"]})
    md(pd.DataFrame(rows), "t05_v302_changements", "{:.2f}")

# ------------------------------------------------------------------ F8 carrières : validation
pers = ref["personnes"][2036]
r = pers[(pers.etat == "R") & (pers.annee_liquidation >= 2025) & (pers.age < 75) & (pers.poids > 0)]
fig, ax = plt.subplots(1, 3, figsize=(11, 2.9))
for s, col in (("H", "#1f4e9c"), ("F", "#c0392b")):
    x = r[r.sexe == s]
    ax[0].hist(x.trim, bins=np.arange(80, 220, 5), weights=x.poids / x.poids.sum() * 100, alpha=0.55, color=col, label={"H": "hommes", "F": "femmes"}[s])
ax[0].axvline(172, color="k", ls="--", lw=0.8); ax[0].set_title("Durée validée à la liquidation (trimestres)"); ax[0].legend(frameon=False, fontsize=7)
liq = pd.DataFrame([{"annee": j["annee"], **(j.get("liquidants") or {})} for j in ref["journal_m33"]]).set_index("annee")
ax[1].plot(liq.index, 100 * liq.part_decote, "-o", ms=3, color="#c0392b", label="avec décote")
ax[1].plot(liq.index, 100 * liq.part_surcote, "-o", ms=3, color="#2e8b57", label="avec surcote")
ax[1].axhline(11, color="#c0392b", ls=":", lw=0.8); ax[1].axhline(15, color="#2e8b57", ls=":", lw=0.8)
ax[1].set_title("Part des nouveaux retraités (%)\n(pointillés : DREES, génération 1953)"); ax[1].legend(frameon=False, fontsize=7)
ax[2].plot(liq.index, liq.age_moyen_H, "-o", ms=3, color="#1f4e9c", label="hommes"); ax[2].plot(liq.index, liq.age_moyen_F, "-o", ms=3, color="#c0392b", label="femmes")
ax[2].axhline(62 + 4 / 12, color="#1f4e9c", ls=":", lw=0.8); ax[2].axhline(63 + 1 / 12, color="#c0392b", ls=":", lw=0.8)
ax[2].set_title("Âge moyen de liquidation\n(pointillés : DREES 2023)"); ax[2].legend(frameon=False, fontsize=7)
sauver(fig, "f08_carrieres")
lq = liq.reset_index().rename(columns={"annee": "Année", "age_moyen_H": "Âge H", "age_moyen_F": "Âge F", "part_decote": "Part décote (%)",
    "part_surcote": "Part surcote (%)", "pension_F_sur_H": "Pension F / H", "trim_moyen": "Trimestres (moy.)", "nombre_pondere": "Liquidants (milliers)"})
lq["Part décote (%)"] *= 100; lq["Part surcote (%)"] *= 100; lq["Liquidants (milliers)"] /= 1000; lq["Année"] = lq["Année"].astype(str)
md(lq, "t15_liquidants", "{:.1f}")

# ------------------------------------------------------------------ F9 dette : indicateurs et décomposition
dd = pickle.load(open(V4 / "v403_dette.pkl", "rb"))
fig, ax = plt.subplots(1, 3, figsize=(11, 3.0))
I = {"reference": dd["reference"], **{c: dd["programmes"][c]["indicateurs"] for c in NOMS}}
for k, (col, tit) in enumerate((("dette_pib", "Dette publique (% du PIB)"), ("interets_recettes", "Intérêts (% des recettes publiques)"),
                                ("I2_effort_menage", "Effort de stabilisation (€ 2024 par ménage)"))):
    for c, d in I.items():
        ax[k].plot(d.index, d[col], color=COUL[c], lw=1.8 if c != "reference" else 2.4, ls="-" if c != "reference" else "--",
                   label=NOMS.get(c, "référence"))
    ax[k].set_title(tit)
ax[0].legend(frameon=False, fontsize=7)
sauver(fig, "f09_dette_indicateurs")
fig, ax = plt.subplots(figsize=(7.5, 3.0))
comp = ["dd_solde_primaire", "dd_interets", "dd_denominateur", "dd_residu"]
labc = {"dd_solde_primaire": "solde primaire", "dd_interets": "intérêts", "dd_denominateur": "croissance nominale (dénominateur)", "dd_residu": "résidu"}
colc = {"dd_solde_primaire": "#555", "dd_interets": "#c0392b", "dd_denominateur": "#2e8b57", "dd_residu": "#bbb"}
for i, c in enumerate(NOMS):
    e = dd["programmes"][c]["ecart"].loc[2027:2036, comp].sum()
    pos = neg = 0.0
    for k in comp:
        v = float(e[k])
        ax.bar(i, v, bottom=pos if v >= 0 else neg, color=colc[k], label=labc[k] if i == 0 else None)
        if v >= 0: pos += v
        else: neg += v
    ax.plot(i, float(e.sum()), "kD", ms=5)
ax.set_xticks(range(3)); ax.set_xticklabels(NOMS.values()); ax.axhline(0, color="k", lw=0.6)
ax.set_title("Écart de dette cumulé 2027-2036 (points de PIB) et ses contributions (◆ total)")
ax.legend(frameon=False, fontsize=7, loc="lower left")
sauver(fig, "f10_dette_decomposition")
rows = []
for c in NOMS:
    e = dd["programmes"][c]["ecart"]
    for t in (2031, 2036):
        rows.append({"Programme": NOMS[c], "Année": str(t), "Dette (Md€)": e.loc[t, "dette_Md"], "Dette (pt PIB)": e.loc[t, "dette_pib"],
                     "Δ annuelle (Md€)": e.loc[t, "variation_dette_Md"], "Solde (pt)": e.loc[t, "solde_pib"],
                     "Solde primaire (pt)": e.loc[t, "solde_primaire_pib"], "Intérêts (pt PIB)": e.loc[t, "interets_pib"],
                     "Intérêts (pt recettes)": e.loc[t, "interets_recettes"], "I1 coût réel (€/mén.)": e.loc[t, "I1_cout_reel_menage"],
                     "I2 effort (€/mén.)": e.loc[t, "I2_effort_menage"]})
md(pd.DataFrame(rows), "t06_dette", "{:.1f}")
rr = dd["reference"].loc[[2026, 2028, 2031, 2034, 2036]].reset_index()
rr = rr.rename(columns={rr.columns[0]: "Année"})
rr = rr[["Année", "dette_Md", "dette_pib", "solde_primaire_pib", "interets_pib", "interets_recettes", "taux_apparent", "croissance_nominale",
         "I1_cout_reel_menage", "I2_effort_menage", "I2_dette_heritee", "I2_deficit_primaire"]]
rr.columns = ["Année", "Dette (Md€)", "Dette (% PIB)", "Solde primaire (% PIB)", "Intérêts (% PIB)", "Intérêts (% recettes)",
              "Taux apparent (%)", "Croissance nominale (%)", "I1 (€/mén.)", "I2 (€/mén.)", "dont dette héritée", "dont déficit primaire"]
rr["Année"] = rr["Année"].astype(str)
md(rr, "t07_dette_reference", "{:.1f}")
rows = []
for c in NOMS:
    cf = dd["programmes"][c]["canal_financement"]
    for t in (2031, 2036):
        for k, v in cf[t].items():
            rows.append({"Programme": NOMS[c], "Année": str(t), "Financement": k, "PIB (%)": v["PIB"], "RDB réel (%)": v["rdb_reel"],
                         "Emploi (milliers)": v["emploi_k"], "Dette (pt PIB)": v["dette_pt"]})
md(pd.DataFrame(rows), "t08_financement", "{:.1f}")

# ------------------------------------------------------------------ F11 sensibilités (tornade, 2036)
S = pd.read_csv(V4 / "v402_sensibilites.csv")
# v405 : sensibilités à la productivité corrigées (le choc était effacé dans le monde « programme »)
if (V4 / "v405_productivite.csv").exists():
    C5 = pd.read_csv(V4 / "v405_productivite.csv")
    C5 = C5[(C5.type == "programme") & (C5.variante != "central")].rename(columns={"nom": "programme"})
    C5["variante"] = C5.variante + " pt/an"
    S = pd.concat([S[~S.variante.isin(C5.variante.unique())], C5[[c for c in S.columns if c in C5.columns]]], ignore_index=True)
S36 = S[S.annee == 2036]
fig, ax = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True)
vars_ = [v for v in S36.variante.unique() if v != "central"]
for k, c in enumerate(NOMS):
    x = S36[S36.programme == c].set_index("variante")
    cen = float(x.loc["central", "dette_pt"])
    vals = [float(x.loc[v, "dette_pt"]) - cen for v in vars_]
    ax[k].barh(range(len(vars_)), vals, color=COUL[c]); ax[k].axvline(0, color="k", lw=0.6)
    ax[k].set_title(f"{NOMS[c]} : dette 2036 (central {cen:+.1f} pt)".replace(".", ","))
ax[0].set_yticks(range(len(vars_))); ax[0].set_yticklabels(vars_, fontsize=7)
for a_ in ax: a_.set_xlabel("écart à la valeur centrale (points de PIB)")
sauver(fig, "f11_sensibilites_dette")
piv = S36.pivot_table(index="variante", columns="programme", values=["PIB_pct", "rdb_reel_pct", "dette_pt"])
piv.columns = [f"{ {'PIB_pct': 'PIB', 'rdb_reel_pct': 'RDB réel', 'dette_pt': 'Dette'}[a]} {NOMS[b_]}" for a, b_ in piv.columns]
md(piv.reset_index().rename(columns={"variante": "Hypothèse"}), "t09_sensibilites", "{:.1f}")

# ------------------------------------------------------------------ F12 blocs de mesures
B = pd.read_csv(V4 / "v404_blocs.csv")
md(B[B.annee == 2036][["programme", "bloc", "depenses_Md", "recettes_Md", "PIB_pct", "emploi_k", "salaire_reel_pct", "prix_pct",
                        "rdb_reel_pct", "conso_pct", "fbcf_pct", "dette_pt"]].replace({"programme": NOMS})
   .rename(columns={"programme": "Programme", "bloc": "Bloc de mesures", "depenses_Md": "Dépenses (Md€)", "recettes_Md": "Recettes (Md€)",
                    "PIB_pct": "PIB (%)", "emploi_k": "Emploi (k)", "salaire_reel_pct": "Salaire réel (%)", "prix_pct": "Prix (%)",
                    "rdb_reel_pct": "RDB réel (%)", "conso_pct": "Conso. (%)", "fbcf_pct": "Invest. (%)", "dette_pt": "Dette (pt)"}),
   "t10_blocs_2036", "{:.1f}")
md(B[B.annee == 2027][["programme", "bloc", "depenses_Md", "recettes_Md", "PIB_pct", "emploi_k", "prix_pct", "rdb_reel_pct", "dette_pt"]]
   .replace({"programme": NOMS}).rename(columns={"programme": "Programme", "bloc": "Bloc de mesures", "depenses_Md": "Dépenses (Md€)",
                                                 "recettes_Md": "Recettes (Md€)", "PIB_pct": "PIB (%)", "emploi_k": "Emploi (k)", "prix_pct": "Prix (%)",
                                                 "rdb_reel_pct": "RDB réel (%)", "dette_pt": "Dette (pt)"}), "t11_blocs_2027", "{:.1f}")
fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
for k, c in enumerate(NOMS):
    x = B[(B.programme == c) & (B.annee == 2036) & (B.bloc != "Programme complet")]
    ax[k].barh(range(len(x)), x.PIB_pct, color=COUL[c], alpha=0.8, label="PIB (%)")
    ax[k].barh(np.arange(len(x)) + 0.4, x.rdb_reel_pct, height=0.35, color="#555", label="RDB réel (%)")
    ax[k].set_yticks(np.arange(len(x)) + 0.2); ax[k].set_yticklabels([s[:34] for s in x.bloc], fontsize=7); ax[k].axvline(0, color="k", lw=0.6)
    ax[k].set_title(NOMS[c])
ax[0].legend(frameon=False, fontsize=7)
sauver(fig, "f12_blocs")

# ------------------------------------------------------------------ F13 mesures isolées (criblage)
M = pd.read_csv(V6 / "v601_mesures.csv")
m36 = M[M.annee == 2036].copy()
fig, ax = plt.subplots(figsize=(8, 4.6))
cfam = {"dépense": "#6a3d9a", "transferts": "#2e8b57", "fiscalité ménages": "#17becf", "coût du travail": "#e6a700",
        "entreprises": "#8c564b", "salaires": "#d62728", "financement": "#555"}
for _, r_ in m36.iterrows():
    ax.scatter(r_.dette_pt, r_.nv_median_H, color=cfam.get(r_.famille, "#999"), s=25)
    ax.annotate(r_.mesure, (r_.dette_pt, r_.nv_median_H), fontsize=6, xytext=(3, 2), textcoords="offset points")
for k_, c_ in cfam.items():
    ax.scatter([], [], color=c_, label=k_)
ax.axhline(0, color="k", lw=0.6); ax.axvline(0, color="k", lw=0.6)
ax.set_xlabel("écart de dette en 2036 (points de PIB)"); ax.set_ylabel("niveau de vie médian réel, 2036 (%, lecture hybride)")
ax.legend(frameon=False, fontsize=7, loc="upper left"); ax.set_title("Mesures isolées : gain de niveau de vie médian et coût en dette à 10 ans")
sauver(fig, "f13_mesures_isolees")
md(m36[["libelle", "famille", "PIB_pct", "emploi_k", "dette_pt", "rdb_reel_pct", "nv_median_H", "gagnants_H", "D1_H", "D10_H"]]
   .rename(columns={"libelle": "Mesure", "famille": "Famille", "PIB_pct": "PIB (%)", "emploi_k": "Emploi (k)", "dette_pt": "Dette (pt)",
                    "rdb_reel_pct": "RDB réel (%)", "nv_median_H": "NdV médian (%)", "gagnants_H": "Gagnants (part)", "D1_H": "D1 (%)", "D10_H": "D10 (%)"}),
   "t12_mesures_isolees", "{:.2f}")

# ------------------------------------------------------------------ F14 combinaisons
cb = {n: pickle.load(open(V6 / f"v602_{n}.pkl", "rb")) for n in ("C1", "C2", "C3", "C3b") if (V6 / f"v602_{n}.pkl").exists()}
if cb:
    rows = []
    for n, o in cb.items():
        a = o["macro_D"]
        for t in (2031, 2036):
            D = o["comparaison"][t]
            rows.append({"Combinaison": n, "Année": str(t), "Moyen (%)": D["global"]["pct"],
                         "Médian (%)": 100 * (D["mediane_programme"] / D["mediane_reference"] - 1),
                         "D1 (%)": D["decile_2024"]["1"]["pct"], "D10 (%)": D["decile_2024"]["10"]["pct"],
                         "Gagnants (%)": 100 * D["global"]["gagnants"], "Perdants (%)": 100 * D["global"]["perdants"],
                         "Gén. 1955-64 (%)": D["generation"].get("1955-1964", {}).get("pct"),
                         "Gén. 1985-94 (%)": D["generation"].get("1985-1994", {}).get("pct"),
                         "Emploi (k)": float(a.emploi[t] - b.emploi[t]), "PIB (%)": float(100 * np.log(a.pib[t] / b.pib[t])),
                         "Dette (pt)": float(a.dette_pib[t] - b.dette_pib[t])})
    md(pd.DataFrame(rows), "t13_combinaisons", "{:.1f}")
    rb = pd.read_csv(V6 / "v602_robustesse.csv")
    if (V4 / "v405_productivite.csv").exists():
        C5 = pd.read_csv(V4 / "v405_productivite.csv")
        C5 = C5[(C5.type == "combinaison") & (C5.variante != "central")].rename(columns={"nom": "combinaison"})
        if len(C5):
            rb = pd.concat([rb[~rb.variante.str.startswith("productivité")], C5[[c for c in rb.columns if c in C5.columns]]], ignore_index=True)
        else:
            rb = rb[~rb.variante.str.startswith("productivité")]
    md(rb[rb.annee == 2036].pivot_table(index="variante", columns="combinaison", values=["dette_pt", "rdb_reel_pct"]).round(2)
       .pipe(lambda d: d.set_axis([f"{ {'dette_pt': 'Dette', 'rdb_reel_pct': 'RDB réel'}[a]} {b_}" for a, b_ in d.columns], axis=1)).reset_index()
       .rename(columns={"variante": "Hypothèse"}), "t14_combinaisons_robustesse", "{:.1f}")
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.2))
    for c in NOMS:
        D = syn["programmes"][c]["D"]["2036"]
        ax[0].scatter(prog[c]["macro_D"].dette_pib[2036] - b.dette_pib[2036], 100 * (D["mediane_programme"] / D["mediane_reference"] - 1), color=COUL[c], s=50, marker="s")
        ax[0].annotate(NOMS[c], (prog[c]["macro_D"].dette_pib[2036] - b.dette_pib[2036], 100 * (D["mediane_programme"] / D["mediane_reference"] - 1)), fontsize=7, xytext=(4, 2), textcoords="offset points")
    for n, o in cb.items():
        D = o["comparaison"][2036]
        xx, yy = o["macro_D"].dette_pib[2036] - b.dette_pib[2036], 100 * (D["mediane_programme"] / D["mediane_reference"] - 1)
        ax[0].scatter(xx, yy, color=COUL[n], s=60); ax[0].annotate(n, (xx, yy), fontsize=8, xytext=(4, 2), textcoords="offset points")
        d = o["comparaison"][2036]["decile_2024"]
        ax[1].plot(range(1, 11), [d[str(i)]["pct"] for i in range(1, 11)], "-o", ms=3, color=COUL[n], label=n)
    ax[0].axhline(0, color="k", lw=0.6); ax[0].axvline(0, color="k", lw=0.6)
    ax[0].set_xlabel("écart de dette 2036 (pt de PIB)"); ax[0].set_ylabel("niveau de vie médian réel 2036 (%)"); ax[0].set_title("Programmes (■) et combinaisons (●)")
    ax[1].axhline(0, color="k", lw=0.6); ax[1].set_xticks(range(1, 11)); ax[1].set_xlabel("décile de 2024"); ax[1].set_title("Combinaisons : effet par décile, 2036 (%)")
    ax[1].legend(frameon=False, fontsize=7)
    sauver(fig, "f14_combinaisons")
print("figures et tableaux écrits")
