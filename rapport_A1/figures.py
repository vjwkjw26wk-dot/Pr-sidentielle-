"""Rapport A1 — figures (données : labo/fiches/G/resultats et rapport_materiaux). Aucune simulation."""
import pathlib, glob, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in glob.glob("/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-*.ttf"):
    fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Fira Sans", "font.size": 8.5, "axes.titlesize": 9.5, "axes.titleweight": "semibold",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#555555", "axes.linewidth": 0.6,
                     "xtick.color": "#333333", "ytick.color": "#333333", "axes.labelcolor": "#333333", "legend.frameon": False,
                     "figure.dpi": 150, "savefig.bbox": "tight", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5,
                     "axes.axisbelow": True})
R = pathlib.Path(__file__).resolve().parents[1]; G = R / "labo/fiches/G/resultats"; M = R / "labo/fiches/G/rapport_materiaux"
F = pathlib.Path(__file__).parent / "figures"
COUL = {"melenchon": "#D55E00", "le_pen": "#0072B2", "philippe": "#009E73", "Mélenchon": "#D55E00", "Le Pen": "#0072B2", "Philippe": "#009E73"}
NOM = {"melenchon": "Mélenchon", "le_pen": "Le Pen", "philippe": "Philippe"}
P3 = ("melenchon", "le_pen", "philippe")
def sauver(fig, nom, src):
    fig.text(0.0, -0.02, f"Source : {src}", fontsize=6.5, color="#666666", ha="left", va="top", transform=fig.transFigure)
    fig.savefig(F / f"{nom}.pdf"); plt.close(fig)
def fr(ax):
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−")))
# F1 référence
d = pd.read_csv(M / "s03_references.csv"); r = d[d.reference == "A1"].set_index("annee")
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.3))
for k, (c, tit, u) in enumerate([("dette_%pib", "Dette publique", "% du PIB"), ("solde_%pib", "Solde public", "% du PIB"), ("chomage_%", "Chômage et chômage structurel", "% de la population active")]):
    ax[k].plot(r.index, r[c], color="#444444", lw=1.6)
    if c == "chomage_%":
        ax[k].plot(r.index, r["u_star_%"], color="#999999", lw=1.2, ls="--", label="structurel (u*)"); ax[k].legend(fontsize=7)
    ax[k].set_title(tit, loc="left"); ax[k].set_ylabel(u, fontsize=7); fr(ax[k]); ax[k].set_xticks([2026, 2031, 2036, 2041, 2046])
fig.tight_layout(); sauver(fig, "f01_reference", "simulation A1, référence à règle budgétaire R2 figée (g01_A1_annuel.csv). Trajectoire de dérive, pas une prévision.")
# F2 couverture
c = pd.read_csv(M / "s04_couverture.csv", index_col=0)
c = c.reindex(["Mélenchon", "Le Pen", "Philippe"])[["modelisee", "simplifiee", "partielle", "non_modelisee"]]
fig, ax = plt.subplots(figsize=(6.2, 1.9)); left = np.zeros(3)
cols = {"modelisee": "#3b3b3b", "simplifiee": "#8c8c8c", "partielle": "#c8c8c8", "non_modelisee": "#ffffff"}
lab = {"modelisee": "modélisée", "simplifiee": "simplifiée [H]", "partielle": "partielle", "non_modelisee": "non modélisée (dont objectifs)"}
for k in c.columns:
    ax.barh(c.index, c[k], left=left, color=cols[k], edgecolor="#3b3b3b", lw=0.6, label=lab[k])
    for i, (v, l) in enumerate(zip(c[k], left)):
        if v: ax.text(l + v / 2, i, str(int(v)), ha="center", va="center", fontsize=7.5, color="white" if k == "modelisee" else "black")
    left += c[k].values
ax.invert_yaxis(); ax.set_xlabel("nombre de mesures du corpus"); ax.legend(ncol=4, fontsize=6.8, loc="upper center", bbox_to_anchor=(0.5, -0.45)); ax.grid(False)
sauver(fig, "f02_couverture", "corpus m27 (66 mesures), classification g02_couverture.csv.")
# séries + enveloppes
S = pd.read_csv(M / "s06_s13_series_annuelles_enveloppes.csv")
def eventail(ind, nom, titre, unite, fin=2046, tit_sup=None):
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.4), sharey=True)
    for k, p in enumerate(P3):
        x = S[(S.programme == NOM[p]) & (S.indicateur == ind) & (S.annee <= fin) & (S.annee >= 2026)]
        ax[k].fill_between(x.annee, x["min"], x["max"], color=COUL[p], alpha=0.18, lw=0, label="plage entre variantes")
        ax[k].plot(x.annee, x.A1, color=COUL[p], lw=1.8, label="A1"); ax[k].axhline(0, color="#333333", lw=0.6)
        ax[k].set_title(NOM[p], loc="left", color=COUL[p]); fr(ax[k])
        ax[k].set_xticks([2027, 2031, 2036] + ([2046] if fin == 2046 else []))
        for t in (2031, 2036):
            ax[k].axvline(t, color="#bbbbbb", lw=0.5, ls=":")
    ax[0].set_ylabel(unite, fontsize=7); ax[2].legend(fontsize=6.5, loc="best")
    fig.suptitle(titre, x=0.0, ha="left", fontsize=9.5, fontweight="semibold"); fig.tight_layout()
    sauver(fig, nom, "simulations A1 et 10 variantes de lecture A (g01). La plage entre variantes n'est pas un intervalle de confiance.")
eventail("pib_reel_ecart_%", "f03_pib", "Écart de PIB réel à la référence", "%", fin=2036)
eventail("emploi_k_ecart_k", "f04_emploi", "Écart d'emploi à la référence", "milliers", fin=2036)
eventail("dette_%pib_ecart_pt", "f06_dette_eventail", "Écart de dette publique à la référence, 2027-2046", "points de PIB", fin=2046)
eventail("pouvoir_achat_rdb_ecart_%", "f09a_rdb", "Écart de revenu disponible réel des ménages (macroéconomique)", "%", fin=2036)
# F5 canaux emploi et dette 2036
C = pd.read_csv(M / "s14_canaux_2031_2036.csv"); C = C[C.annee == 2036]
GR = [("depenses_publiques", "Dépenses\npubliques"), ("prestations_dont_pensions", "Prestations,\ndont pensions"), ("prelevements", "Prélèvements"),
      ("salaires_cout_travail_ustar", "Salaires, coût\net durée du travail"), ("population_active_et_emploi_seniors", "Population active,\nemploi des seniors")]
for ind, nom, titre, unite in (("emploi_k", "f05_canaux_emploi", "Emploi en 2036 : contributions des groupes de mesures", "milliers"),
                               ("dette_pt", "f07_canaux_dette", "Dette en 2036 : contributions des groupes de mesures", "points de PIB")):
    fig, ax = plt.subplots(figsize=(7.2, 2.6)); w = 0.25
    for k, p in enumerate(("Mélenchon", "Le Pen", "Philippe")):
        y = C[C.programme == p].set_index("groupe")[ind]
        vals = [y.get(g, 0.0) for g, _ in GR] + [y["TOTAL"] - sum(y.get(g, 0.0) for g, _ in GR), y["TOTAL"]]
        xs = np.arange(len(vals)) + (k - 1) * w
        ax.bar(xs, vals, w, color=COUL[p], label=p, alpha=[1, 1, 1, 1, 1, 0.45, 1][0] if False else 1)
    ax.set_xticks(np.arange(len(GR) + 2)); ax.set_xticklabels([l for _, l in GR] + ["Interaction", "Total"], fontsize=6.8)
    ax.axhline(0, color="#333333", lw=0.6); ax.set_ylabel(unite, fontsize=7); fr(ax); ax.legend(fontsize=7, ncol=3)
    ax.axvspan(len(GR) - 0.5, len(GR) + 1.5, color="#f2f2f2", zorder=0)
    ax.set_title(titre, loc="left")
    sauver(fig, nom, "groupes de canaux simulés séparément sous A1 (g04). Décomposition non additive : l'interaction est le reste.")
# F7b décomposition dette euros / dénominateur
Dd = pd.read_csv(M / "f_dette_decomposition.csv")
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.5), sharey=True)
COMP = [("euros_hors_interets", "flux (solde primaire, autres)", "#7f7f7f", None), ("interets_cumules", "intérêts cumulés", "#3b3b3b", None),
        ("denominateur", "effet de dénominateur", "white", "////"), ("total", "écart total", None, None)]
for k, t in enumerate((2036, 2046)):
    x = Dd[Dd.annee == t].set_index("programme").loc[list(P3)]; w = 0.2
    for j, (cc, lab, col, h) in enumerate(COMP):
        xs = np.arange(3) + (j - 1.5) * w
        if cc == "total":
            ax[k].bar(xs, x[cc], w, color=[COUL[p] for p in P3], label=lab if k == 1 else None)
        else:
            ax[k].bar(xs, x[cc], w, color=col, edgecolor="#3b3b3b", hatch=h, lw=0.5, label=lab if k == 1 else None)
    ax[k].set_xticks(range(3)); ax[k].set_xticklabels([NOM[p] for p in P3]); ax[k].axhline(0, color="#333333", lw=0.6)
    ax[k].set_title(str(t), loc="left"); fr(ax[k])
ax[0].set_ylabel("points de PIB", fontsize=7); ax[1].legend(fontsize=6.3, loc="upper left")
fig.suptitle("Décomposition de l'écart de dette : flux, intérêts et dénominateur", x=0.0, ha="left", fontsize=9.5, fontweight="semibold"); fig.tight_layout()
sauver(fig, "f08_dette_decomposition", "A1 (g13). Dénominateur = dette du scénario × (1/PIB nominal du scénario − 1/PIB nominal de référence). Barre colorée : total.")
# F8 lecture B
B = pd.read_csv(M / "f_lecture_B.csv"); B = B[B.annee <= 2032]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.3))
for p in P3:
    x = B[B.programme == p]
    ax[0].plot(x.annee, x.effort_objectif, color=COUL[p], lw=1.8, label=NOM[p])
    ax[1].plot(x.annee, x.solde_A, color=COUL[p], lw=1.2, ls="--"); ax[1].plot(x.annee, x.solde_B, color=COUL[p], lw=1.8)
ax[1].scatter([2030], [-3.0], marker="x", color=COUL["le_pen"], s=30, zorder=5); ax[1].scatter([2032], [-2.5], marker="x", color=COUL["philippe"], s=30, zorder=5)
ax[0].set_title("Effort supplémentaire requis (points de PIB)", loc="left"); ax[1].set_title("Solde public : lecture A (tirets), lecture B (plein), cible (×)", loc="left", fontsize=8.5)
ax[0].legend(fontsize=7); [fr(a) for a in ax]; ax[1].set_ylabel("% du PIB", fontsize=7)
fig.tight_layout(); sauver(fig, "f10_lecture_B", "lecture B sous A1 (g01_V_B, g13). Effort cumulé au-delà des mesures ; pas une trajectoire réalisable.")
# F9 déciles Le Pen, Philippe ; profil Mélenchon
Dc = pd.read_csv(next(G.glob("g07_deciles_*.csv")))
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.4), gridspec_kw={"width_ratios": [2.2, 2.2, 1.2]})
for k, p in enumerate(("le_pen", "philippe")):
    x = Dc[(Dc.variante == "A1") & (Dc.programme == p) & (Dc.annee == 2036)]
    rng = Dc[(Dc.programme == p) & (Dc.annee == 2036)].groupby("decile")["niveau_de_vie_%"].agg(["min", "max"])
    ax[k].bar(x.decile, x["niveau_de_vie_%"], color=COUL[p], alpha=0.85)
    ax[k].errorbar(rng.index, (rng["min"] + rng["max"]) / 2, yerr=(rng["max"] - rng["min"]) / 2, fmt="none", ecolor="#333333", lw=0.7, capsize=1.5)
    ax[k].set_xticks(range(1, 11)); ax[k].axhline(0, color="#333333", lw=0.6); ax[k].set_title(f"{NOM[p]} (2036)", loc="left", color=COUL[p]); fr(ax[k])
    ax[k].set_xlabel("décile de niveau de vie", fontsize=7)
ax[0].set_ylabel("% du niveau de vie", fontsize=7)
pr = pd.read_csv(M / "s09b_profil_D1_moins_D10.csv"); pr = pr[pr.annee == 2036].set_index("programme").loc[["Mélenchon", "Le Pen", "Philippe"]]
ax[2].bar(range(3), pr.A1, color=[COUL[p] for p in pr.index]); ax[2].errorbar(range(3), (pr["min"] + pr["max"]) / 2, yerr=(pr["max"] - pr["min"]) / 2, fmt="none", ecolor="#333333", lw=0.7, capsize=1.5)
ax[2].set_xticks(range(3)); ax[2].set_xticklabels(pr.index, fontsize=7); ax[2].axhline(0, color="#333333", lw=0.6)
ax[2].set_title("Écart D1 − D10 (pts)", loc="left"); fr(ax[2])
fig.tight_layout(); sauver(fig, "f11_deciles", "statique (microsimulation) + dynamique (M16) sur trajectoires A1 (g07). Traits : plage entre 6 variantes. Niveaux par décile de Mélenchon non publiés (écart micro/macro).")
# F10 groupes d'âge et CSP : Le Pen (niveaux) ; Philippe et Mélenchon en profil (statut NC/C) -> on ne montre que Le Pen
Gp = pd.read_csv(next(G.glob("g07b_groupes_*.csv")))
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.4))
for k, dim in enumerate(("age", "csp")):
    x = Gp[(Gp.programme == "le_pen") & (Gp.annee == 2036) & (Gp.dimension == dim)]
    rng = Gp[(Gp.programme == "le_pen") & (Gp.annee == 2036) & (Gp.dimension == dim)].groupby("groupe")["total_%"].agg(["min", "max"])
    a1 = x[x.variante == "A1"].set_index("groupe")["total_%"]
    ordre = ["moins de 30 ans", "30-44 ans", "45-59 ans", "60-74 ans", "75 ans et plus"] if dim == "age" else \
        ["Ouvriers", "Employés", "Professions intermédiaires", "Cadres", "Artisans, commerçants, chefs d'entreprise", "Agriculteurs", "Retraités et inactifs"]
    a1 = a1.reindex(ordre); rng = rng.reindex(ordre)
    ax[k].barh(range(len(ordre)), a1.values, color=COUL["le_pen"]); ax[k].errorbar((rng["min"] + rng["max"]) / 2, range(len(ordre)), xerr=(rng["max"] - rng["min"]) / 2, fmt="none", ecolor="#333333", lw=0.7, capsize=1.5)
    ax[k].set_yticks(range(len(ordre))); ax[k].set_yticklabels([o.replace("Artisans, commerçants, chefs d'entreprise", "Indépendants, chefs d'ent.") for o in ordre], fontsize=7)
    ax[k].invert_yaxis(); ax[k].axvline(0, color="#333333", lw=0.6); ax[k].set_xlabel("% du niveau de vie, 2036", fontsize=7)
    ax[k].xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−")))
    ax[k].set_title("Par âge de la personne de référence" if dim == "age" else "Par catégorie sociale", loc="left")
fig.suptitle("Programme Le Pen : niveau de vie par groupe", x=0.0, ha="left", fontsize=9.5, fontweight="semibold", color=COUL["le_pen"]); fig.tight_layout()
sauver(fig, "f12_groupes_lepen", "g07b (statique + M16, A1 ; traits : plage entre 4 variantes).")
# F11 mesures élémentaires
E = pd.concat(pd.read_csv(f) for f in G.glob("g10_mesures_A1_*.csv")); E = E[(E.annee == 2036) & (E.mesure != "M02_sante_+10Md")]
LAB = {"M01_education_+10Md": "Éducation/santé +10 Md€", "M03_invest_public_+10Md": "Invest. public +10 Md€", "M04_aide_RD_+3Md": "Aide R&D +3 Md€",
       "M05_formation_+2Md": "Formation +2 Md€", "M06_emploi_public_+100k": "Emploi public +100 k", "M07_point_indice_+3%": "Point d'indice +3 %",
       "M08_cotis_employeurs_-10Md": "Cotisations empl. −10 Md€", "M09_impots_production_-10Md": "Impôts production −10 Md€", "M10_IS_-3pts": "IS −3 pts",
       "M11_TVA_-1pt": "TVA −1 pt", "M12_CSG_activite_-1pt": "CSG activité −1 pt", "M13_IR_tranche_sup_+5pts": "IR tranche sup. +5 pts",
       "M14_RSA_+10%": "RSA +10 %", "M15_prime_activite_+10%": "Prime d'activité +10 %", "M16_transferts_+0,3ptPIB": "Transferts +0,3 pt PIB",
       "M17_SMIC_+5%": "SMIC +5 %", "M18_age_legal_65": "Âge légal 65 ans", "M19_ISF_0,5%": "ISF 0,5 %", "M20_successions_+30%": "Successions +30 %",
       "M21_37_heures": "37 heures", "M22_chomage_-10%": "Allocations chômage −10 %", "M23_fonctionnement_-10Md": "Fonctionnement −10 Md€"}
fig, ax = plt.subplots(figsize=(7.2, 4.6))
sc = ax.scatter(E.cout_net_VA_Md, E.cap_VA_Md, s=12 + np.abs(E.emploi_k) / 2.2, c=np.where(E.emploi_k >= 0, "#4d4d4d", "#bdbdbd"), edgecolor="black", lw=0.4, alpha=0.9)
OFF = {"M12_CSG_activite_-1pt": (-48, 4), "M08_cotis_employeurs_-10Md": (4, 3), "M21_37_heures": (-40, 2), "M07_point_indice_+3%": (-50, -7),
       "M01_education_+10Md": (4, -2), "M16_transferts_+0,3ptPIB": (4, 2), "M06_emploi_public_+100k": (-60, 4), "M15_prime_activite_+10%": (4, 3),
       "M05_formation_+2Md": (-8, -10), "M14_RSA_+10%": (4, -7), "M17_SMIC_+5%": (4, 2), "M11_TVA_-1pt": (-10, 5), "M10_IS_-3pts": (4, 2),
       "M03_invest_public_+10Md": (-18, -10), "M09_impots_production_-10Md": (-25, 6), "M04_aide_RD_+3Md": (4, -7), "M18_age_legal_65": (4, -9),
       "M20_successions_+30%": (-10, 6), "M19_ISF_0,5%": (4, -6), "M22_chomage_-10%": (4, -6), "M23_fonctionnement_-10Md": (4, -3), "M13_IR_tranche_sup_+5pts": (4, 4)}
for _, r in E.iterrows():
    ax.annotate(LAB.get(r.mesure, r.mesure), (r.cout_net_VA_Md, r.cap_VA_Md), fontsize=5.8, xytext=OFF.get(r.mesure, (3, 2)), textcoords="offset points")
ax.axhline(0, color="#333333", lw=0.6); ax.axvline(0, color="#333333", lw=0.6)
xx = np.linspace(0, E.cout_net_VA_Md.max(), 10); ax.plot(xx, xx, color="#999999", lw=0.7, ls="--"); ax.text(xx[-1], xx[-1], " 1 € de revenu\n par € de coût", fontsize=6, color="#777777", va="top")
ax.set_xlabel("coût net pour les finances publiques, valeur actualisée 2028-2036 (Md€ de 2025)", fontsize=7.5)
ax.set_ylabel("revenu réel des ménages + services, VA 2028-2036 (Md€)", fontsize=7.5); fr(ax)
ax.set_title("Mesures élémentaires standardisées : coût net et gain pour les ménages (A1, 2036)", loc="left")
sauver(fig, "f13_mesures", "g10 (23 mesures du lot 6 rejouées sous A1). Taille : emploi 2036 (gris foncé : positif). Coût net après effets de retour du modèle.")
# F12 combinaisons vs programmes : RDB réel et dette 2036 ; emploi
Cb = pd.concat(pd.read_csv(f) for f in G.glob("g11_combinaisons_*.csv")); Cb = Cb[Cb.annee == 2036]
Tc = pd.read_csv(G / "g03_tableau_comparatif.csv"); Tc = Tc[(Tc.annee == 2036) & (Tc.variante != "V_B")]
fig, ax = plt.subplots(figsize=(6.4, 3.0))
for p in P3:
    x = Tc[Tc.programme == p]; a1 = x[x.variante == "A1"].iloc[0]
    ax.errorbar(a1["Dette (pt PIB)"], a1["Pouvoir d'achat RDB (%)"], xerr=[[a1["Dette (pt PIB)"] - x["Dette (pt PIB)"].min()], [x["Dette (pt PIB)"].max() - a1["Dette (pt PIB)"]]],
                yerr=[[a1["Pouvoir d'achat RDB (%)"] - x["Pouvoir d'achat RDB (%)"].min()], [x["Pouvoir d'achat RDB (%)"].max() - a1["Pouvoir d'achat RDB (%)"]]],
                fmt="o", color=COUL[p], ms=6, lw=0.8, capsize=2, label=NOM[p])
CN = {"C1_travail_modeste": "C1", "C2_travail_modeste_age65": "C2", "C3_redistribution": "C3"}
for k, v in CN.items():
    x = Cb[Cb.combinaison == k]; a1 = x[x.variante == "A1"].iloc[0]
    ax.errorbar(a1.dette_pt, a1["rdb_reel_%"], xerr=[[a1.dette_pt - x.dette_pt.min()], [x.dette_pt.max() - a1.dette_pt]], fmt="s", color="#333333", ms=5, mfc="white", lw=0.8, capsize=2)
    ax.annotate(v, (a1.dette_pt, a1["rdb_reel_%"]), xytext=(5, 3), textcoords="offset points", fontsize=7.5)
ax.axhline(0, color="#333333", lw=0.6); ax.axvline(0, color="#333333", lw=0.6); fr(ax)
ax.set_xlabel("écart de dette en 2036 (points de PIB)", fontsize=7.5); ax.set_ylabel("revenu disponible réel 2036 (%)", fontsize=7.5)
ax.legend(fontsize=7, loc="lower right"); ax.set_title("Programmes et combinaisons alternatives : revenu des ménages et dette (2036)", loc="left")
sauver(fig, "f14_combinaisons", "g03, g11 (A1 ; barres : plage entre variantes). C1-C3 : combinaisons simulées conjointement.")
# F13 pont v40
P = pd.read_csv(M / "s18_pont_v40_A1.csv"); P = P[P.annee == 2036]
ET = ["S0_p5_historique", "S0b_pG2", "S1_pAC1", "S2_residu_explicite", "S3_gamma_rho", "S4_A1"]
LE = ["v40 (p5)", "socle v2", "C1 dépenses", "Z non imputé", "γ, ρ", "u* révisé = A1"]
fig, ax = plt.subplots(figsize=(7.2, 2.4))
for k, p in enumerate(("Mélenchon", "Le Pen", "Philippe")):
    y = P[P.programme == p].set_index("etape").reindex(ET).dette_pt
    ax.plot(range(len(ET)), y.values, marker="o", color=COUL[p], lw=1.6, label=p)
ax.set_xticks(range(len(ET))); ax.set_xticklabels(LE, fontsize=7.2); ax.axhline(0, color="#333333", lw=0.6); fr(ax)
ax.set_ylabel("écart de dette 2036 (pts de PIB)", fontsize=7); ax.legend(fontsize=7, ncol=3); ax.set_title("Du rapport v40 à A1 : écart de dette en 2036 à chaque étape cumulée", loc="left")
sauver(fig, "f15_pont_v40", "g06 (étapes cumulatives, mêmes traductions de mesures).")
# F14 matrice de robustesse
Rb = pd.read_csv(G / "g03_robustesse.csv")
IND = ["PIB réel (%)", "Emploi (milliers)", "Chômage (pt)", "Prix à la consommation (%)", "Salaire réel (%)", "Pouvoir d'achat RDB (%)", "Investissement FBCF (%)", "Solde (pt PIB)", "Dette (pt PIB)"]
def code(s):
    return 2 if s.startswith("robuste") else (1 if s.startswith("conditionnel") else 0)
cols_ = [(p, t) for p in P3 for t in (2031, 2036, 2046)]
Mx = np.array([[code(Rb[(Rb.programme == p) & (Rb.annee == t) & (Rb.indicateur == i)].statut.iloc[0]) for (p, t) in cols_] for i in IND])
fig, ax = plt.subplots(figsize=(7.2, 3.0))
cmap = matplotlib.colors.ListedColormap(["#f0f0f0", "#bdbdbd", "#525252"])
ax.imshow(Mx, cmap=cmap, aspect="auto", vmin=0, vmax=2)
for i in range(len(IND)):
    for j in range(len(cols_)):
        ax.text(j, i, ["NC", "C", "R"][Mx[i, j]], ha="center", va="center", fontsize=7, color="white" if Mx[i, j] == 2 else "black")
ax.set_xticks(range(len(cols_))); ax.set_xticklabels([str(t) for _, t in cols_], fontsize=7)
for k, p in enumerate(P3):
    ax.text(3 * k + 1, -0.75, NOM[p], ha="center", va="bottom", fontsize=8, color=COUL[p], fontweight="semibold")
ax.set_yticks(range(len(IND))); ax.set_yticklabels(IND, fontsize=7); ax.grid(False)
for x in (2.5, 5.5): ax.axvline(x, color="white", lw=3)
ax.set_title("Statut des résultats : R robuste, C conditionnel, NC non concluant (11 variantes)", loc="left", pad=20)
sauver(fig, "f16_robustesse", "g03_robustesse.csv. Pour la dette, « robuste » porte sur le signe ; l'ampleur dépend du niveau de la référence.")
# F15 PIB potentiel / productivité / population active 2036
X = pd.read_csv(G / "g12_complements.csv"); X = X[(X.variante == "A1") & (X.annee == 2036)].set_index("programme")
fig, ax = plt.subplots(figsize=(7.2, 2.3)); ind = [("PIB_potentiel_%", "PIB potentiel (%)"), ("productivite_apparente_%", "Productivité apparente (%)"),
                                                  ("PIB_par_habitant_%", "PIB par habitant (%)"), ("capital_marchand_%", "Capital marchand (%)")]
w = 0.25
for k, p in enumerate(P3):
    ax.bar(np.arange(len(ind)) + (k - 1) * w, [X.loc[p, c] for c, _ in ind], w, color=COUL[p], label=NOM[p])
ax.set_xticks(range(len(ind))); ax.set_xticklabels([l for _, l in ind], fontsize=7.5); ax.axhline(0, color="#333333", lw=0.6); fr(ax); ax.legend(fontsize=7, ncol=3)
ax.set_title("Capacités productives en 2036 (écarts à la référence)", loc="left")
sauver(fig, "f17_offre", "g12 (A1). PIB par habitant : population Insee (projection centrale) ; écart de population de Le Pen : module migrations M29.")
print("figures :", sorted(p.name for p in F.glob("*.pdf")))
