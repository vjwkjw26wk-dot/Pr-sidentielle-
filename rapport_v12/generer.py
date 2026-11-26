"""Génère les figures (PDF + PNG), les données des figures (CSV) et les tableaux du rapport v1.2 à partir des
résultats de la campagne phase9 (phase9/resultats/<candidat>.pkl), de la campagne 1.1 (phase8, pour la version 1.0
reproduite) et de la campagne 1.0 (phase7/resultats).
Aucune valeur n'est saisie à la main. Usage : python3 rapport_v12/generer.py
"""
import json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

E = R / "rapport_v12"; FIG = E / "figures"; DON = E / "donnees"; TAB = E / "tableaux"
for d in (FIG, DON, TAB):
    d.mkdir(exist_ok=True)
RES8, RES7 = R / "phase9" / "resultats", R / "phase7" / "resultats"
CANDS = ["melenchon", "le_pen", "philippe"]
NOMS = {"melenchon": "Mélenchon (LFI)", "le_pen": "Le Pen (RN)", "philippe": "Philippe (Horizons)"}
COURT = {"melenchon": "LFI", "le_pen": "RN", "philippe": "Horizons"}
# palette catégorielle validée (ordre fixe, sans couleur partisane), voir dataviz/references/palette.md
COUL = {"melenchon": "#257de0", "le_pen": "#f47230", "philippe": "#00b894"}
STYLE = {"melenchon": "-", "le_pen": "--", "philippe": "-."}
H = {5: 2031, 10: 2036, 20: 2046}
ANS = list(range(2027, 2047))
TXT, TXT2, GRILLE = "#222222", "#666666", "#e3e3e3"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#888888",
                     "axes.linewidth": 0.6, "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlecolor": TXT, "axes.titlelocation": "left",
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "legend.fontsize": 8.5, "figure.dpi": 150, "savefig.bbox": "tight", "lines.linewidth": 2})

D = {c: pickle.load(open(RES8 / f"{c}.pkl", "rb")) for c in CANDS if (RES8 / f"{c}.pkl").exists()}
D7 = {c: pickle.load(open(RES7 / f"{c}.pkl", "rb")) for c in CANDS}
for _c in CANDS:   # version 1.0 reproduite (campagne phase8) pour les comparaisons 1.0 → 1.1 → 1.2
    _d8 = pickle.load(open(R / "phase8" / "resultats" / f"{_c}.pkl", "rb"))["resultats"]
    for _k in ("A_v10", "B_v10"):
        D[_c]["resultats"][_k] = _d8[_k]

# Simulations qui définissent la fourchette (enveloppe) : mêmes variantes pour les trois candidats
VARIANTES = ["A:oat_382", "A:oat_conv400", "A:traduction_defavorable", "A:traduction_favorable",
             "A:regime:R2, fermeture lente", "A:regime:R2, fermeture rapide", "A:regime:R2, ancrage faible",
             "A:regime:R2, ancrage fort", "A:regime:R2 + BCE et prime"]
LIB_VAR = {"A:oat_382": "OAT 3,82 %", "A:oat_conv400": "OAT → 4 % en 2036",
           "A:traduction_defavorable": "traduction défavorable", "A:traduction_favorable": "traduction favorable",
           "A:regime:R2, fermeture lente": "retour au potentiel lent", "A:regime:R2, fermeture rapide": "retour au potentiel rapide",
           "A:regime:R2, ancrage faible": "anticipations peu ancrées", "A:regime:R2, ancrage fort": "anticipations très ancrées",
           "A:regime:R2 + BCE et prime": "BCE réactive et prime de risque"}


def fr(x, d=1, signe=True):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    s = f"{x:+,.{d}f}" if signe else f"{x:,.{d}f}"
    return s.replace(",", " ").replace("-", "−").replace(".", ",")


def tab_md(df, d=1, signe=True):
    cols = list(df.columns)
    out = ["| " + (df.index.name or "") + " | " + " | ".join(map(str, cols)) + " |", "|" + "---|" * (len(cols) + 1)]
    for i, r in df.iterrows():
        out.append("| " + str(i) + " | " + " | ".join(fr(v, d, signe) if isinstance(v, (int, float, np.floating)) else str(v)
                                                       for v in r.values) + " |")
    return "\n".join(out)


def serie(c, sim, ind):
    return D[c]["resultats"][sim][ind].reindex(ANS)


def bande(c, ind, variantes=VARIANTES):
    m = pd.concat([serie(c, v, ind) for v in variantes + ["A"] if v in D[c]["resultats"]], axis=1)
    return m.min(axis=1), m.max(axis=1)


def horizons(ax, texte=True):
    for h, a in H.items():
        ax.axvline(a, color="#bbbbbb", lw=0.7, ls=":", zorder=0)
        if texte:
            ax.text(a, 1.0, f"{h} ans", transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7.5, color=TXT2)


def zero(ax):
    ax.axhline(0, color="#888888", lw=0.8, zorder=1)
    ax.grid(axis="y", color=GRILLE, lw=0.6)
    ax.set_xlim(2026.5, 2046.5)
    ax.set_xticks([2027, 2031, 2036, 2041, 2046])


def sauver(fig, nom, donnees=None):
    fig.savefig(FIG / f"{nom}.pdf"); fig.savefig(FIG / f"{nom}.png", dpi=170)
    plt.close(fig)
    if donnees is not None:
        donnees.to_csv(DON / f"{nom}.csv")


def fig_trajectoires(ind, nom, unite, sim="A", titre_y=None, niveaux=None):
    """Trois candidats, scénario central (trait) et fourchette (bande), écarts annuels 2027-2046."""
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    rows = {}
    for c in CANDS:
        s = serie(c, sim, ind)
        lo, hi = bande(c, ind)
        ax.fill_between(ANS, lo, hi, color=COUL[c], alpha=0.13, lw=0)
        ax.plot(ANS, s, color=COUL[c], ls=STYLE[c], label=NOMS[c])
        for h, a in H.items():
            ax.plot(a, s[a], "o", color=COUL[c], ms=4.5, mec="white", mew=1)
        ax.annotate(COURT[c], (2046.3, s[2046]), color=TXT, fontsize=8, va="center")
        rows.update({(c, "central"): s, (c, "bas"): lo, (c, "haut"): hi})
    zero(ax); horizons(ax)
    ax.set_ylabel(unite)
    ax.legend(loc="upper left", ncol=3, bbox_to_anchor=(0, -0.1))
    sauver(fig, nom, pd.DataFrame(rows))


# --------------------------------------------------------------------------------------- résultats, lecture A
def figures_resultats():
    fig_trajectoires("PIB (%)", "r_pib", "écart à la référence, % du PIB réel")
    fig_trajectoires("dette (pt PIB)", "r_dette_ecart", "écart à la référence, points de PIB")
    fig_trajectoires("solde (pt PIB)", "r_solde_ecart", "écart à la référence, points de PIB")
    fig_trajectoires("emploi (milliers)", "r_emploi", "écart à la référence, milliers d'emplois")
    fig_trajectoires("chômage (pt)", "r_chomage", "écart à la référence, points de taux de chômage")
    fig_trajectoires("pouvoir d'achat (%)", "r_pouvoir_achat", "écart à la référence, % du revenu disponible réel")
    fig_trajectoires("investissement (%)", "r_investissement", "écart à la référence, % de l'investissement total")
    fig_trajectoires("PIB potentiel (%)", "r_potentiel", "écart à la référence, % du PIB potentiel")
    fig_trajectoires("prix (%)", "r_prix", "écart à la référence, % du niveau des prix à la consommation")
    # niveaux : dette et solde en % du PIB, avec la référence
    for ind, nom, unite, col in (("niveau dette (% PIB)", "r_dette_niveau", "% du PIB", "dette_pib"),
                                 ("niveau solde (% PIB)", "r_solde_niveau", "% du PIB", "solde_pib")):
        fig, ax = plt.subplots(figsize=(7.2, 3.6))
        ref = D[CANDS[0]]["trajectoires"]["reference:oat_489"][col].reindex(ANS)
        ax.plot(ANS, ref, color="#555555", lw=1.6, label="référence (politique inchangée)")
        rows = {("reference", "central"): ref}
        for c in CANDS:
            s = serie(c, "A", ind)
            # fourchette en niveau : référence de chaque variante + écart de la variante
            ax.plot(ANS, s, color=COUL[c], ls=STYLE[c], label=NOMS[c])
            ax.annotate(COURT[c], (2046.3, s[2046]), color=TXT, fontsize=8, va="center")
            rows[(c, "central")] = s
        for k, lab, st in (("reference:oat_382", "référence, OAT 3,82 %", (0, (1, 1))), ("reference:oat_conv400", "référence, OAT → 4 %", (0, (4, 2)))):
            r2 = D[CANDS[0]]["trajectoires"][k][col].reindex(ANS)
            ax.plot(ANS, r2, color="#999999", lw=1.1, ls=st, label=lab)
            rows[(k, "central")] = r2
        ax.grid(axis="y", color=GRILLE, lw=0.6); ax.set_xlim(2026.5, 2046.5); ax.set_xticks([2027, 2031, 2036, 2041, 2046]); horizons(ax)
        if col == "solde_pib":
            ax.axhline(-3, color="#bbbbbb", lw=0.8, ls="--"); ax.text(2027, -2.8, "−3 %", fontsize=7.5, color=TXT2)
        ax.set_ylabel(unite); ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, -0.1))
        sauver(fig, nom, pd.DataFrame(rows))


def figure_marche_travail():
    """Emploi, population active et chômage : décomposition (milliers et points)."""
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.8), sharey=False)
    rows = {}
    for ax, c in zip(axs, CANDS):
        r = D[c]["resultats"]["A"].reindex(ANS)
        ax.plot(ANS, r["population active (milliers)"], color="#555555", lw=1.4, ls="--", label="population active")
        ax.plot(ANS, r["emploi (milliers)"], color=COUL[c], lw=2, label="emploi")
        ax.fill_between(ANS, r["emploi (milliers)"], r["population active (milliers)"], color=COUL[c], alpha=0.12, lw=0,
                        label="écart = chômeurs en plus (+) ou en moins (−)")
        zero(ax); horizons(ax, False); ax.set_title(NOMS[c], fontsize=9)
        ax.tick_params(labelsize=7.5)
        rows.update({(c, "population active"): r["population active (milliers)"], (c, "emploi"): r["emploi (milliers)"],
                     (c, "chômage (pt)"): r["chômage (pt)"]})
    axs[0].set_ylabel("écart à la référence, milliers")
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.12), ncol=3)
    sauver(fig, "r_marche_travail", pd.DataFrame(rows))


def figure_contributions_croissance():
    """Contributions des composantes de la demande à l'écart de PIB (points de PIB), à 5, 10 et 20 ans."""
    rows = []
    for c in CANDS:
        a = D[c]["trajectoires"]["A"]; b = D[c]["trajectoires"]["reference:oat_489"]
        for h, t in H.items():
            y0 = b.pib[t]
            # volumes chaînés : décomposition approchée (écarts rapportés au PIB de référence), résidu = dépense publique et stocks
            dc, di, dx, dm = [(a[k][t] - b[k][t]) / y0 * 100 for k in ("c", "fbcf", "x", "m")]
            dy = (a.pib[t] - b.pib[t]) / y0 * 100
            rows.append({"candidat": c, "horizon": h, "consommation des ménages": dc, "investissement": di,
                         "exportations": dx, "importations (−)": -dm, "dépense publique, retour au potentiel et résidu": dy - dc - di - dx + dm,
                         "PIB": dy})
    df = pd.DataFrame(rows)
    comp = ["consommation des ménages", "investissement", "dépense publique, retour au potentiel et résidu", "exportations", "importations (−)"]
    cc = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 3.0), sharey=True)
    for ax, c in zip(axs, CANDS):
        d = df[df.candidat == c].set_index("horizon")
        x = np.arange(3)
        pos, neg = np.zeros(3), np.zeros(3)
        for k, col in zip(comp, cc):
            v = d[k].values
            base = np.where(v >= 0, pos, neg)
            ax.bar(x, v, 0.55, bottom=base, color=col, label=k, edgecolor="white", lw=0.8)
            pos += np.where(v >= 0, v, 0); neg += np.where(v < 0, v, 0)
        ax.plot(x, d["PIB"].values, "D", color="black", ms=5, label="écart de PIB (total)")
        ax.set_xticks(x, ["5 ans", "10 ans", "20 ans"]); ax.set_title(NOMS[c], fontsize=9)
        ax.axhline(0, color="#888888", lw=0.8); ax.grid(axis="y", color=GRILLE, lw=0.6)
    axs[0].set_ylabel("contribution à l'écart de PIB, points")
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    sauver(fig, "r_contributions_demande", df.set_index(["candidat", "horizon"]))
    # offre : emploi et productivité par tête
    rows = []
    for c in CANDS:
        r = D[c]["resultats"]["A"]
        a = D[c]["trajectoires"]["A"]; b = D[c]["trajectoires"]["reference:oat_489"]
        for h, t in H.items():
            de = 100 * np.log(a.emploi[t] / b.emploi[t])
            rows.append({"candidat": c, "horizon": h, "emploi": de, "productivité par tête": r["PIB (%)"][t] - de,
                         "PIB": r["PIB (%)"][t]})
    sauver_tab = pd.DataFrame(rows).set_index(["candidat", "horizon"])
    sauver_tab.to_csv(DON / "r_contributions_offre.csv")
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.8), sharey=True)
    for ax, c in zip(axs, CANDS):
        d = sauver_tab.loc[c]
        x = np.arange(3)
        for i, (k, col) in enumerate((("emploi", "#257de0"), ("productivité par tête", "#f2a600"))):
            ax.bar(x + (i - 0.5) * 0.32, d[k].values, 0.3, color=col, label=k)
        ax.plot(x, d["PIB"].values, "D", color="black", ms=5, label="PIB")
        ax.set_xticks(x, ["5 ans", "10 ans", "20 ans"]); ax.set_title(NOMS[c], fontsize=9)
        ax.axhline(0, color="#888888", lw=0.8); ax.grid(axis="y", color=GRILLE, lw=0.6)
    axs[0].set_ylabel("écart, % (log)"); axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    sauver(fig, "r_contributions_offre")
    return df


def decomposition_dette(tr):
    """Δd = −sp + (i/(1+g))·d₋₁ − (g_réel/(1+g))·d₋₁ − (π(1+g_r)/(1+g))·d₋₁ + résidu, en points de PIB, par année."""
    d = tr.dette_pib; y = tr.pib_nominal; yr = tr.pib
    g = y / y.shift(1) - 1; gr = yr / yr.shift(1) - 1; pi = (1 + g) / (1 + gr) - 1
    i = tr.interets / (tr.dette_pib.shift(1) / 100 * y.shift(1))
    sp = tr.solde_primaire_pib
    out = pd.DataFrame({"solde primaire": -sp, "intérêts": 100 * i / (1 + g) * d.shift(1) / 100,
                        "croissance réelle": -gr / (1 + g) * d.shift(1), "inflation": -pi * (1 + gr) / (1 + g) * d.shift(1)})
    out["variation de la dette"] = d - d.shift(1)
    out["ajustements"] = out["variation de la dette"] - out[["solde primaire", "intérêts", "croissance réelle", "inflation"]].sum(axis=1)
    return out


def figures_dette():
    comp = ["solde primaire", "intérêts", "croissance réelle", "inflation", "ajustements"]
    cc = ["#257de0", "#f47230", "#00b894", "#f2a600", "#999999"]
    # 1. référence : contributions annuelles
    ref = D[CANDS[0]]["trajectoires"]["reference:oat_489"]
    dd = decomposition_dette(ref).loc[ANS]
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    pos, neg = np.zeros(len(ANS)), np.zeros(len(ANS))
    for k, col in zip(comp, cc):
        v = dd[k].values
        ax.bar(ANS, v, 0.75, bottom=np.where(v >= 0, pos, neg), color=col, label=k, edgecolor="white", lw=0.5)
        pos += np.where(v >= 0, v, 0); neg += np.where(v < 0, v, 0)
    ax.plot(ANS, dd["variation de la dette"], "D", color="black", ms=3.5, label="variation de la dette")
    zero(ax); horizons(ax); ax.set_ylabel("points de PIB par an")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    sauver(fig, "ref_dette_decomposition", dd)
    # 2. écart de dette de chaque programme, cumulé, décomposé
    rows = {}
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 3.0), sharey=False)
    for ax, c in zip(axs, CANDS):
        a = decomposition_dette(D[c]["trajectoires"]["A"]).loc[ANS]; b = decomposition_dette(D[c]["trajectoires"]["reference:oat_489"]).loc[ANS]
        cum = (a - b).cumsum()
        for k in comp + ["variation de la dette"]:
            rows[(c, k)] = cum[k]
        x = np.arange(3); idx = [H[5], H[10], H[20]]
        pos, neg = np.zeros(3), np.zeros(3)
        for k, col in zip(comp, cc):
            v = cum.loc[idx, k].values
            ax.bar(x, v, 0.55, bottom=np.where(v >= 0, pos, neg), color=col, label=k, edgecolor="white", lw=0.6)
            pos += np.where(v >= 0, v, 0); neg += np.where(v < 0, v, 0)
        ax.plot(x, cum.loc[idx, "variation de la dette"].values, "D", color="black", ms=5, label="écart de dette")
        ax.set_xticks(x, ["5 ans", "10 ans", "20 ans"]); ax.set_title(NOMS[c], fontsize=9)
        ax.axhline(0, color="#888888", lw=0.8); ax.grid(axis="y", color=GRILLE, lw=0.6); ax.tick_params(labelsize=7.5)
    axs[0].set_ylabel("contribution cumulée à l'écart de dette, pt de PIB")
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    sauver(fig, "r_dette_decomposition", pd.DataFrame(rows))
    return dd, pd.DataFrame(rows)


def figure_cascade(c, horizon=5, ind="solde (pt PIB)", nom=None):
    """Cascade des effets sur le solde public : mesures isolées (centrales) puis interactions, total = programme."""
    import m27_corpus as C
    t = H[horizon]
    res = D[c]["resultats"]
    m = {k.split(":")[1]: v[ind][t] for k, v in res.items() if k.startswith("mesure:")}
    tot = res["A"][ind][t]
    lib = {x.id: x.intitule for x in C.M}
    s = pd.Series(m).sort_values()
    # mesures petites regroupées
    seuil = 0.04
    grand = s[s.abs() >= seuil]; petit = s[s.abs() < seuil]
    items = list(grand.items()) + ([("autres", petit.sum())] if len(petit) else []) + [("interactions", tot - s.sum())]
    fig, ax = plt.subplots(figsize=(7.2, 0.3 * len(items) + 1.2))
    cs = np.cumsum([0] + [v for _, v in items]); span = max(cs.max(), tot, 0) - min(cs.min(), tot, 0)
    cum = 0.0
    rows = []
    for k, (i, v) in enumerate(items):
        col = "#2e6b3a" if v >= 0 else "#b85c00"
        if i == "interactions":
            col = "#999999"
        ax.barh(k, v, left=cum, color=col, height=0.62)
        li = lib.get(i, i)
        li = li if len(li) <= 46 else li[:44].rstrip() + "…"
        lab = "Autres mesures (petits effets)" if i == "autres" else ("Interactions entre mesures" if i == "interactions" else f"{i} — {li}")
        ax.text(-0.02, k, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7.5, color=TXT)
        ax.text(max(cum, cum + v) + 0.02 * span, k, fr(v, 2), ha="left", va="center", fontsize=7, color=TXT2)
        rows.append({"mesure": i, "libellé": lab, "effet": v, "cumul": cum + v})
        cum += v
    ax.barh(len(items), tot, color="#1f4e79", height=0.62)
    ax.text(-0.02, len(items), "Programme (lecture A)", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8, weight="bold")
    ax.text(max(0, tot) + 0.02 * span, len(items), fr(tot, 2), ha="left", va="center", fontsize=7.5, weight="bold")
    lo_, hi_ = min(cs.min(), tot, 0), max(cs.max(), tot, 0)
    ax.set_xlim(lo_ - 0.05 * span, hi_ + 0.15 * span)
    ax.axvline(0, color="#888888", lw=0.8); ax.set_yticks([]); ax.invert_yaxis()
    ax.grid(axis="x", color=GRILLE, lw=0.6); ax.spines["left"].set_visible(False)
    ax.set_xlabel(f"effet sur le solde public à {horizon} ans, points de PIB (+ : amélioration)")
    sauver(fig, nom or f"r_cascade_{c}", pd.DataFrame(rows))


def figure_incertitude():
    """Point central et variantes, par candidat, pour PIB et dette à 10 ans."""
    fig, axs = plt.subplots(1, 3, figsize=(7.4, 3.6), sharey=True)
    variantes = ["A"] + VARIANTES
    rows = []
    for ax, (ind, lab) in zip(axs, (("PIB (%)", "PIB, % (10 ans)"), ("chômage (pt)", "chômage, pt (10 ans)"),
                                     ("dette (pt PIB)", "dette, pt de PIB (10 ans)"))):
        for j, c in enumerate(CANDS):
            for k, v in enumerate(variantes):
                if v not in D[c]["resultats"]:
                    continue
                x = D[c]["resultats"][v][ind][H[10]]
                y = j + (k - len(variantes) / 2) * 0.06
                ax.plot(x, y, "o" if v == "A" else "|", color=COUL[c], ms=8 if v == "A" else 9,
                        mec="white" if v == "A" else COUL[c], mew=1 if v == "A" else 1.4, zorder=3 if v == "A" else 2)
                rows.append({"indicateur": ind, "candidat": c, "variante": v, "valeur": x})
        ax.axvline(0, color="#888888", lw=0.8); ax.grid(axis="x", color=GRILLE, lw=0.6); ax.set_title(lab, fontsize=9)
    axs[0].set_yticks(range(3), [NOMS[c] for c in CANDS])
    axs[0].invert_yaxis()
    sauver(fig, "r_incertitude_10ans", pd.DataFrame(rows))


def figure_distribution():
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    rows = {}
    w = 0.26
    for j, c in enumerate(CANDS):
        dist = D[c]["traductions"]["central"].get("distribution") or D7[c]["traductions"]["A"]["distribution"]
        d = pd.DataFrame(dist).set_index("decile")
        ax.bar(d.index + (j - 1) * w, d["variation_pct"], w, color=COUL[c], label=NOMS[c])
        rows[c] = d["variation_pct"]
    ax.axhline(0, color="#888888", lw=0.8); ax.grid(axis="y", color=GRILLE, lw=0.6)
    ax.set_xticks(range(1, 11), [f"D{i}" for i in range(1, 11)])
    ax.set_xlabel("décile de niveau de vie (D1 : 10 % les plus modestes)")
    ax.set_ylabel("variation du niveau de vie, %")
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.16), ncol=3)
    sauver(fig, "r_distribution_deciles", pd.DataFrame(rows))


def figure_avant_apres():
    """Versions 1.0, 1.1 et 1.2 (même environnement, même régime), lecture A, 5/10/20 ans."""
    inds = [("PIB (%)", "PIB, %"), ("chômage (pt)", "chômage, pt"), ("solde (pt PIB)", "solde, pt PIB"), ("dette (pt PIB)", "dette, pt PIB")]
    fig, axs = plt.subplots(1, 4, figsize=(7.6, 3.1))
    rows = []
    for ax, (ind, lab) in zip(axs, inds):
        for j, c in enumerate(CANDS):
            for k, h in enumerate((5, 10, 20)):
                v0 = D[c]["resultats"]["A_v10"][ind][H[h]]; vm = D[c]["resultats"]["A_v11"][ind][H[h]]
                v1 = D[c]["resultats"]["A"][ind][H[h]]
                y = j * 4 + k
                ax.plot([min(v0, vm, v1), max(v0, vm, v1)], [y, y], color="#bbbbbb", lw=1.2, zorder=1)
                ax.plot(v0, y, "o", mfc="white", mec=COUL[c], ms=5, mew=1.3, zorder=2)
                ax.plot(vm, y, "D", mfc="white", mec=COUL[c], ms=4, mew=1.0, zorder=2)
                ax.plot(v1, y, "o", color=COUL[c], ms=5, zorder=3)
                rows.append({"indicateur": ind, "candidat": c, "horizon": h, "v1.0": v0, "v1.1": vm, "v1.2": v1, "écart 1.1→1.2": v1 - vm})
        ax.axvline(0, color="#888888", lw=0.8); ax.grid(axis="x", color=GRILLE, lw=0.6); ax.set_title(lab, fontsize=8.5)
        ax.set_yticks([j * 4 + k for j in range(3) for k in range(3)],
                      [f"{COURT[c]} {h} ans" for c in CANDS for h in (5, 10, 20)] if ax is axs[0] else [""] * 9, fontsize=7)
        ax.invert_yaxis(); ax.tick_params(axis="x", labelsize=7)
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], marker="o", ls="", mfc="white", mec="#555555", mew=1.3),
                Line2D([], [], marker="D", ls="", mfc="white", mec="#555555", mew=1.0), Line2D([], [], marker="o", ls="", color="#555555")],
               ["version 1.0", "version 1.1", "version 1.2"], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06))
    sauver(fig, "audit_avant_apres", pd.DataFrame(rows))
    return pd.DataFrame(rows)


def figure_lecture_b():
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0))
    rows = {}
    for c in CANDS:
        e = serie(c, "B", "effort objectif (pt PIB)"); p = serie(c, "B", "PIB (%)")
        axs[0].plot(ANS, e, color=COUL[c], ls=STYLE[c], label=NOMS[c]); axs[1].plot(ANS, p, color=COUL[c], ls=STYLE[c])
        e2 = serie(c, "B:oat_conv400", "effort objectif (pt PIB)")
        axs[0].plot(ANS, e2, color=COUL[c], lw=1, ls=":")
        rows.update({(c, "effort"): e, (c, "PIB"): p, (c, "effort OAT→4 %"): e2})
    axs[0].set_title("Effort supplémentaire, pt de PIB (pointillés : OAT → 4 %)", fontsize=8.5)
    axs[1].set_title("PIB, écart à la référence, %", fontsize=8.5)
    for ax in axs:
        zero(ax); horizons(ax, False); ax.tick_params(labelsize=7.5)
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=3)
    sauver(fig, "r_lecture_b", pd.DataFrame(rows))


def figure_composition_b():
    ins = {"conso_publique": "consommation publique", "prestations": "prestations", "impots_menages": "impôts des ménages",
           "impots_produits": "TVA (impôts sur les produits)"}
    rows = []
    for c in CANDS:
        for k, lab in ins.items():
            r = D[c]["resultats"][f"B:composition:{k}"]
            rows.append({"candidat": c, "instrument": lab, "PIB 10 ans": r["PIB (%)"][H[10]], "effort 10 ans": r["effort objectif (pt PIB)"][H[10]],
                         "chômage 10 ans": r["chômage (pt)"][H[10]], "dette 10 ans": r["dette (pt PIB)"][H[10]]})
    df = pd.DataFrame(rows)
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9), sharey=True)
    y = np.arange(4); w = 0.26
    for j, c in enumerate(CANDS):
        d = df[df.candidat == c]
        axs[0].barh(y + (j - 1) * w, d["effort 10 ans"], w, color=COUL[c], label=NOMS[c])
        axs[1].barh(y + (j - 1) * w, d["PIB 10 ans"], w, color=COUL[c])
    axs[0].set_yticks(y, list(ins.values())); axs[0].invert_yaxis()
    axs[0].set_title("effort nécessaire à 10 ans, pt PIB", fontsize=8.5); axs[1].set_title("PIB à 10 ans, % ", fontsize=8.5)
    for ax in axs:
        ax.axvline(0, color="#888888", lw=0.8); ax.grid(axis="x", color=GRILLE, lw=0.6)
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.12), ncol=3)
    sauver(fig, "r_lecture_b_composition", df.set_index(["candidat", "instrument"]))
    t = df.copy(); t["candidat"] = t.candidat.map(COURT)
    for k in ("PIB 10 ans", "effort 10 ans", "chômage 10 ans", "dette 10 ans"):
        t[k] = t[k].map(lambda x: fr(x, 1))
    t.columns = ["Candidat", "Instrument unique", "PIB (%)", "Effort (pt PIB)", "Chômage (pt)", "Dette (pt PIB)"]
    (TAB / "composition_b.md").write_text(t.to_markdown(index=False) + "\n")
    return df


def figure_reference():
    ref = {k: D[CANDS[0]]["trajectoires"][f"reference:{k}"] for k in ("oat_489", "oat_conv400", "oat_382")}
    lab = {"oat_489": "OAT 4,89 % maintenue (central)", "oat_conv400": "OAT → 4 % en 2036", "oat_382": "OAT 3,82 %"}
    st = {"oat_489": "-", "oat_conv400": "--", "oat_382": ":"}
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.0))
    ans = list(range(2022, 2047))
    rows = {}
    for k, tr in ref.items():
        g = 100 * (tr.pib / tr.pib.shift(1) - 1)
        for ax, s, t in ((axs[0, 0], g, "Croissance du PIB réel, %"), (axs[0, 1], tr.chomage, "Taux de chômage, %"),
                         (axs[1, 0], tr.solde_pib, "Solde public, % du PIB"), (axs[1, 1], tr.dette_pib, "Dette publique, % du PIB")):
            ax.plot(ans, s.reindex(ans), color="#1f4e79", ls=st[k], lw=1.6, label=lab[k]); ax.set_title(t, fontsize=8.5)
            rows[(k, t)] = s.reindex(ans)
    for ax in axs.flat:
        ax.axvspan(2021.5, 2025.5, color="#eeeeee", lw=0); ax.grid(axis="y", color=GRILLE, lw=0.6); ax.tick_params(labelsize=7.5)
        ax.set_xlim(2021.5, 2046.5); ax.set_xticks([2022, 2026, 2031, 2036, 2041, 2046])
    axs[0, 0].text(2022, 0.02, "observé", transform=axs[0, 0].get_xaxis_transform(), fontsize=7, color=TXT2)
    axs[1, 0].legend(loc="upper left", bbox_to_anchor=(0, -0.12), ncol=3)
    fig.tight_layout()
    sauver(fig, "ref_trajectoire", pd.DataFrame(rows))


def figure_mesures_lfi_horsapu():
    """LFI : effet de l'investissement hors APU selon l'additionnalité et la requalification (PIB et dette)."""
    c = "melenchon"
    if c not in D:
        return
    sims = [("A_v10", "v1.0 (100 %, immédiat)"), ("A:hors_apu_haute", "100 %, immédiat (v1.1 haute)"), ("A", "50 %, 3 ans (central)"),
            ("A:hors_apu_basse", "25 %, 5 ans (basse)"), ("A:sans_hors_apu", "sans l'investissement hors budget"),
            ("A:requalification_50", "central, 50 % des emprunteurs dans les APU"), ("A:requalification_100", "central, 100 % des emprunteurs dans les APU")]
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.0))
    gris = ["#0e3d7e", "#2370cd", "#257de0", "#84b9f3", "#999999", "#f47230", "#b85c00"]
    rows = {}
    for (s, lab), col in zip(sims, gris):
        if s not in D[c]["resultats"]:
            continue
        r = D[c]["resultats"][s].reindex(ANS)
        axs[0].plot(ANS, r["PIB (%)"], color=col, lw=1.6, label=lab); axs[1].plot(ANS, r["dette (pt PIB)"], color=col, lw=1.6)
        rows[(s, "PIB")] = r["PIB (%)"]; rows[(s, "dette")] = r["dette (pt PIB)"]
    axs[0].set_title("PIB, écart à la référence, %", fontsize=8.5); axs[1].set_title("Dette, écart, pt de PIB", fontsize=8.5)
    for ax in axs:
        zero(ax); horizons(ax, False); ax.tick_params(labelsize=7.5)
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2, fontsize=7.5)
    sauver(fig, "audit_lfi_hors_apu", pd.DataFrame(rows))


# --------------------------------------------------------------------------------------- tableaux
INDS = [("PIB (%)", "PIB réel, %", 1), ("PIB potentiel (%)", "PIB potentiel, %", 1), ("emploi (milliers)", "Emploi, milliers", 0),
        ("population active (milliers)", "Population active, milliers", 0), ("chômage (pt)", "Chômage, pt", 1),
        ("prix (%)", "Prix à la consommation, %", 1), ("pouvoir d'achat (%)", "Pouvoir d'achat, %", 1),
        ("investissement (%)", "Investissement, %", 1), ("solde (pt PIB)", "Solde public, pt PIB", 1),
        ("dette (pt PIB)", "Dette, pt PIB", 1), ("niveau dette (% PIB)", "Dette, niveau, % PIB", 0)]


def classer(c, ind, h):
    t = H[h]
    v = [D[c]["resultats"][s][ind][t] for s in ["A"] + VARIANTES if s in D[c]["resultats"]]
    cen = D[c]["resultats"]["A"][ind][t]
    lo, hi = min(v), max(v)
    seuil = {"emploi (milliers)": 20, "population active (milliers)": 20}.get(ind, 0.1)
    if abs(cen) < seuil and abs(lo) < seuil * 3 and abs(hi) < seuil * 3:
        return "≈ 0"
    if lo < 0 < hi:
        return "signe incertain"
    if (hi - lo) <= abs(cen):
        return "robuste"
    return "sensible"


def tableau_synthese(sim="A"):
    out = []
    for ind, lab, d in INDS:
        row = {"indicateur": lab}
        for c in CANDS:
            for h in (5, 10, 20):
                if ind == "niveau dette (% PIB)":
                    v = D[c]["resultats"][sim][ind][H[h]]
                    row[f"{COURT[c]} {h}"] = fr(v, 0, False)
                    continue
                v = D[c]["resultats"][sim][ind][H[h]]
                lo, hi = bande(c, ind)
                row[f"{COURT[c]} {h}"] = f"{fr(v, d)} [{fr(lo[H[h]], d)} ; {fr(hi[H[h]], d)}]" if sim == "A" else fr(v, d)
        out.append(row)
    return pd.DataFrame(out)


def ecrire_tableaux():
    T = {}
    # synthèse par candidat (central et fourchette)
    for c in CANDS:
        rows = []
        for ind, lab, d in INDS[:-1]:
            r = {"Indicateur": lab}
            for h in (5, 10, 20):
                v = D[c]["resultats"]["A"][ind][H[h]]; lo, hi = bande(c, ind)
                r[f"{h} ans"] = f"{fr(v, d)}  [{fr(lo[H[h]], d)} ; {fr(hi[H[h]], d)}]"
                r[f"robustesse {h} ans"] = classer(c, ind, h)
            rows.append(r)
        T[f"synthese_{c}"] = pd.DataFrame(rows)
    # comparatif central, trois candidats
    rows = []
    for ind, lab, d in INDS:
        r = {"Indicateur": lab}
        for h in (5, 10, 20):
            for c in CANDS:
                v = D[c]["resultats"]["A"][ind][H[h]]
                r[f"{COURT[c]} {h} a"] = fr(v, d, ind != "niveau dette (% PIB)")
        rows.append(r)
    T["comparatif_A"] = pd.DataFrame(rows)
    # lecture B
    rows = []
    for ind, lab, d in INDS + [("effort objectif (pt PIB)", "Effort supplémentaire, pt PIB", 1), ("niveau solde (% PIB)", "Solde, niveau, % PIB", 1)]:
        r = {"Indicateur": lab}
        for h in (5, 10, 20):
            for c in CANDS:
                v = D[c]["resultats"]["B"][ind][H[h]]
                r[f"{COURT[c]} {h} a"] = fr(v, d, "niveau" not in ind)
        rows.append(r)
    T["comparatif_B"] = pd.DataFrame(rows)
    # avant / après
    rows = []
    for c in CANDS:
        for ind, lab, d in [INDS[0], INDS[4], INDS[8], INDS[9]]:
            r = {"Candidat": COURT[c], "Indicateur": lab}
            for h in (5, 10, 20):
                v0 = D[c]["resultats"]["A_v10"][ind][H[h]]; vm = D[c]["resultats"]["A_v11"][ind][H[h]]; v1 = D[c]["resultats"]["A"][ind][H[h]]
                r[f"{h} a v1.0"] = fr(v0, d); r[f"{h} a v1.1"] = fr(vm, d); r[f"{h} a v1.2"] = fr(v1, d)
            rows.append(r)
    T["avant_apres_A"] = pd.DataFrame(rows)
    rows = []
    for c in CANDS:
        for ind, lab, d in [INDS[0], INDS[4], INDS[9], ("effort objectif (pt PIB)", "Effort, pt PIB", 1)]:
            r = {"Candidat": COURT[c], "Indicateur": lab}
            for h in (5, 10, 20):
                r[f"{h} a v1.0"] = fr(D[c]["resultats"]["B_v10"][ind][H[h]], d); r[f"{h} a v1.1"] = fr(D[c]["resultats"]["B_v11"][ind][H[h]], d)
                r[f"{h} a v1.2"] = fr(D[c]["resultats"]["B"][ind][H[h]], d)
            rows.append(r)
    T["avant_apres_B"] = pd.DataFrame(rows)
    # variantes détaillées à 10 ans
    rows = []
    for c in CANDS:
        for v in ["A"] + VARIANTES + [k for k in D[c]["resultats"] if k.startswith("A:requal") or k.startswith("A:hors_apu") or k == "A:sans_hors_apu" or k == "A:regime:sans règle budgétaire (R0)"]:
            if v not in D[c]["resultats"]:
                continue
            r = D[c]["resultats"][v]
            rows.append({"Candidat": COURT[c], "Simulation": "central" if v == "A" else LIB_VAR.get(v, v.replace("A:", "")),
                         "PIB 10 a": fr(r["PIB (%)"][H[10]]), "Chômage 10 a": fr(r["chômage (pt)"][H[10]]),
                         "Solde 10 a": fr(r["solde (pt PIB)"][H[10]]), "Dette 10 a": fr(r["dette (pt PIB)"][H[10]]),
                         "PIB 20 a": fr(r["PIB (%)"][H[20]]), "Dette 20 a": fr(r["dette (pt PIB)"][H[20]])})
    T["variantes"] = pd.DataFrame(rows)
    # mesures isolées
    import m27_corpus as C
    lib = {x.id: x.intitule for x in C.M}
    rows = []
    for c in CANDS:
        for k, r in D[c]["resultats"].items():
            if not k.startswith("mesure:") or k.count(":") > 1:
                continue
            mid = k.split(":")[1]
            rows.append({"Mesure": mid, "Intitulé": lib.get(mid, "")[:70], "PIB 5 a": fr(r["PIB (%)"][H[5]], 2),
                         "Chômage 5 a": fr(r["chômage (pt)"][H[5]], 2), "Solde 5 a": fr(r["solde (pt PIB)"][H[5]], 2),
                         "Dette 10 a": fr(r["dette (pt PIB)"][H[10]], 1), "Dette 20 a": fr(r["dette (pt PIB)"][H[20]], 1)})
    T["mesures"] = pd.DataFrame(rows)
    for k, df in T.items():
        df.to_csv(TAB / f"{k}.csv", index=False)
        (TAB / f"{k}.md").write_text(df.to_markdown(index=False) + "\n")
    return T


def valeurs():
    """Valeurs citées dans le texte (JSON), pour vérification."""
    v = {}
    for c in CANDS:
        for sim in ["A", "A_v10", "B", "B_v10"] + VARIANTES:
            if sim not in D[c]["resultats"]:
                continue
            for ind in D[c]["resultats"][sim].columns:
                for h, t in H.items():
                    v[f"{c}|{sim}|{ind}|{h}"] = float(D[c]["resultats"][sim][ind][t])
    ref = D[CANDS[0]]["trajectoires"]
    for k in ("oat_489", "oat_conv400", "oat_382"):
        for t in (2026, 2027, 2031, 2036, 2046):
            for col in ("dette_pib", "solde_pib", "solde_primaire_pib", "chomage"):
                v[f"reference|{k}|{col}|{t}"] = float(ref[f"reference:{k}"][col][t])
    (DON / "valeurs.json").write_text(json.dumps(v, indent=0, ensure_ascii=False))
    return v


# --------------------------------------------------------------------------------------- tableaux complémentaires
def tableaux_complementaires():
    import m27_corpus as C
    out = {}
    # rétrosimulations P4
    b = pd.read_csv(R / "phase43" / "b3_backtests.csv")
    b.columns = ["debut", "fin", "config"] + list(b.columns[3:])
    b = b[b.config.str.startswith("P4")]
    rows = []
    for _, r in b.iterrows():
        rows.append({"Période": f"{int(r.debut)} → {int(r.fin)}", "PIB (%)": fr(r.pib, 2), "Prix (%)": fr(r.pc, 2),
                     "Emploi (%)": fr(r.emploi, 2), "Chômage (pt)": fr(r.chomage, 2), "Dette (pt PIB)": fr(r.dette, 1),
                     "Erreur type croissance (pt)": fr(r.rmse_pib_g, 2, False), "Erreur type inflation (pt)": fr(r.rmse_pc_g, 2, False)})
    out["backtest"] = pd.DataFrame(rows)
    # variantes européennes (campagne 1.0) : écart à la variante conforme
    rows = []
    for c in CANDS:
        rr = D7[c]["resultats"]
        for v in ("contentieux", "tension"):
            for h in (5, 10):
                a, b0 = rr[f"europe:{v}"], rr["europe:conforme"]
                rows.append({"Candidat": COURT[c], "Variante": v, "Horizon": f"{h} ans",
                             "PIB (%)": fr(a["PIB (%)"][H[h]] - b0["PIB (%)"][H[h]], 2),
                             "Solde (pt PIB)": fr(a["solde (pt PIB)"][H[h]] - b0["solde (pt PIB)"][H[h]], 2),
                             "Dette (pt PIB)": fr(a["dette (pt PIB)"][H[h]] - b0["dette (pt PIB)"][H[h]], 1)})
    out["europe"] = pd.DataFrame(rows)
    # mesures principales (montant ≥ 3 Md€ ou réformes structurelles), par candidat
    rows = []
    for m in C.M:
        if not m.canal:
            continue
        mt = "—" if m.montant is None else fr(m.montant, 1)
        canal = "; ".join(k if not isinstance(v, (dict,)) else k for k, v in m.canal)
        rows.append({"Candidat": COURT[m.candidat], "Id": m.id, "Mesure": m.intitule[:75], "Md€/an (+ : gain pour le solde)": mt,
                     "Canal du modèle": canal.replace("_", " "), "Début": str(m.debut)})
    out["mesures_principales"] = pd.DataFrame(rows)
    # corpus complet
    t = C.table()
    for c in CANDS:
        d = t[t.candidat == c][["id", "intitule", "montant_Md€", "chiffrage", "quantifiable", "canal", "regle"]].copy()
        d["montant_Md€"] = d["montant_Md€"].map(lambda x: "—" if x is None or (isinstance(x, float) and np.isnan(x)) else fr(x, 1))
        d["canal"] = d["canal"].str.replace("_", " ").str.slice(0, 60)
        d["regle"] = d["regle"].str.replace("_", " ").str.replace("|", "/")
        d["intitule"] = d["intitule"].str.replace("|", "/")
        d.columns = ["Id", "Mesure", "Md€", "Chiffrage", "Simulée", "Canal", "Règle de traduction et hypothèses"]
        out[f"corpus_{c}"] = d
    for k, df in out.items():
        (TAB / f"{k}.md").write_text(df.to_markdown(index=False) + "\n")
    return out


def texte_reference():
    ref = D[CANDS[0]]["trajectoires"]
    r = ref["reference:oat_489"]; rc = ref["reference:oat_conv400"]; r3 = ref["reference:oat_382"]
    dd = decomposition_dette(r)
    s = dd.loc[2027:2046].sum()
    txt = (f"Dans la référence centrale, la dette passe de {fr(r.dette_pib[2026], 0, False)} % du PIB en 2026 à "
           f"{fr(r.dette_pib[2031], 0, False)} % en 2031, {fr(r.dette_pib[2036], 0, False)} % en 2036 et "
           f"{fr(r.dette_pib[2046], 0, False)} % en 2046. Sur 2027-2046, la hausse cumulée de "
           f"{fr(s['variation de la dette'], 0, False)} points se décompose en {fr(s['solde primaire'], 0, False)} points dus aux "
           f"déficits primaires, {fr(s['intérêts'], 0, False)} points d'intérêts, {fr(s['croissance réelle'], 0)} points dus à la "
           f"croissance réelle et {fr(s['inflation'], 0)} points dus à l'inflation. Le solde primaire reste proche de "
           f"{fr(r.solde_primaire_pib[2036], 1)} % du PIB alors que la règle budgétaire a cumulé un effort ex ante de "
           f"{fr(r.impose_effort[2046], 1, False)} points de PIB en 2046 : l'essentiel de cet effort est absorbé par la "
           f"dégradation spontanée (pensions, chômage qui monte à {fr(r.chomage[2046], 1, False)} %) et par ses propres effets "
           f"récessifs (écart de production maintenu vers −1,5 %, le seuil de la clause de sauvegarde). Avec une OAT "
           f"ramenée à 4 % en 2036, la dette atteint {fr(rc.dette_pib[2046], 0, False)} % en 2046 ; avec 3,82 % dès 2029, "
           f"{fr(r3.dette_pib[2046], 0, False)} %.")
    (TAB / "texte_reference.md").write_text(txt)
    return txt


if __name__ == "__main__":
    figure_reference()
    figures_resultats()
    figure_marche_travail()
    figure_contributions_croissance()
    figures_dette()
    for c in CANDS:
        figure_cascade(c, 5)
        figure_cascade(c, 10, nom=f"r_cascade_{c}_10")
    figure_incertitude()
    figure_distribution()
    figure_avant_apres()
    figure_lecture_b()
    figure_composition_b()
    figure_mesures_lfi_horsapu()
    ecrire_tableaux()
    tableaux_complementaires()
    texte_reference()
    valeurs()
    print("figures :", len(list(FIG.glob("*.pdf"))))

