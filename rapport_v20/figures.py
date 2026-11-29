"""Figures du rapport v2.0 (laboratoire, chantier immigration). Usage : python3 rapport_v20/figures.py"""
import pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parents[1]; F = pathlib.Path(__file__).parent / "figures"
IMM = R / "labo" / "fiches" / "IMM"
C1, C2, C3, GR = "#257de0", "#f47230", "#00b894", "#9c9c9c"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "axes.edgecolor": "#888", "font.family": "DejaVu Sans"})

def sauver(fig, nom):
    fig.tight_layout(); fig.savefig(F / f"{nom}.pdf"); fig.savefig(F / f"{nom}.png", dpi=160); plt.close(fig)

# 1. validation RP 2022
v = pd.read_markdown if False else None
txt = (IMM / "validation_rp2022.md").read_text().split("\n")
rows = [l.strip("|").split("|") for l in txt if l.startswith("|") and not l.startswith("|:") and "ages" not in l]
d = pd.DataFrame([[c.strip() for c in r] for r in rows], columns=["ages", "sexe", "duree", "m29", "RP2022", "ecart"])
d = d[d.ages == "25-54"]; d[["m29", "RP2022"]] = d[["m29", "RP2022"]].astype(float)
ordre = ["<5", "5-9", "10-19", "20-29"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
for ax, s, titre in zip(axs, ("H", "F"), ("Hommes 25-54 ans", "Femmes 25-54 ans")):
    x = d[d.sexe == s].set_index("duree").loc[ordre]; i = np.arange(4)
    ax.bar(i - 0.18, x.RP2022 * 100, 0.34, color=C1, label="Recensement 2022")
    ax.bar(i + 0.18, x.m29 * 100, 0.34, color=C2, label="Module m29 (calé)")
    ax.set_xticks(i, [f"{o} ans" for o in ordre]); ax.set_title(titre); ax.set_ylim(0, 90)
axs[0].set_ylabel("taux d'emploi (%)"); axs[0].legend(frameon=False, loc="upper left")
fig.suptitle("Taux d'emploi des immigrés selon la durée de séjour", fontsize=10)
sauver(fig, "f1_validation_rp")

# 2. scénarios démographiques : PIB et PIB par habitant, avec borne d'absorption complète
s = pd.read_csv(IMM / "resultats" / "scenarios.csv")
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9))
for ax, (col, colb, titre) in zip(axs, (("pib_pct", "pib_absorption_complete_pct", "PIB (écart en %)"),
                                        ("pib_hab_pct", "pib_hab_absorption_complete_pct", "PIB par habitant (écart en %)"))):
    for sc, coul, lab in (("D1", C1, "solde +70 000"), ("D2", C2, "solde +230 000")):
        x = s[s.scenario.str.startswith(sc)]
        ax.plot(x.annee, x[col], color=coul, lw=2, marker="o", ms=4, label=f"{lab} (modèle bouclé)")
        ax.plot(x.annee, x[colb], color=coul, lw=1.5, ls="--", marker="s", ms=4, label=f"{lab} (absorption complète)")
    ax.axhline(0, color=GR, lw=0.8); ax.set_title(titre); ax.set_xticks([2031, 2036, 2046])
axs[0].legend(frameon=False, fontsize=7, loc="lower left")
fig.suptitle("Solde migratoire différent de la référence (+150 000/an) à partir de 2028", fontsize=10)
sauver(fig, "f2_demographie")

# 3. leviers à 20 ans
x = s[(s.annee == 2046) & s.scenario.str.match(r"^(E|S|C|RN)")].copy()
x["lab"] = x.scenario.str.replace(r" \(.*\)", "", regex=True).str.slice(0, 46)
x = x.iloc[::-1]
fig, axs = plt.subplots(1, 3, figsize=(7.4, 4.2), sharey=True)
for ax, col, t in zip(axs, ("pib_pct", "pib_hab_pct", "solde_pt"), ("PIB (%)", "PIB par habitant (%)", "Solde public (pt de PIB)")):
    ax.barh(x.lab, x[col], color=[C1 if v >= 0 else C2 for v in x[col]], height=0.6)
    ax.axvline(0, color=GR, lw=0.8); ax.set_title(t, fontsize=9); ax.grid(axis="y", visible=False)
axs[0].tick_params(axis="y", labelsize=7)
fig.suptitle("Effets à 20 ans (2046) des leviers de politique migratoire (modèle bouclé, régime principal)", fontsize=10)
sauver(fig, "f3_leviers")

# 4. absorption d'un choc de population active
a = pd.read_csv(IMM / "resultats" / "test_absorption.csv")
a = a[(a.regime == "principal") & a.choc.str.startswith("palier")]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7))
pa = 500 / 30_500 * 100
h = a.annee - 2028
axs[0].plot(h, -a.pib_pct / pa, color=C1, lw=2, marker="o", ms=4, label="modèle (M8)")
mes = {1: 0.04, 2: 0.07, 3: 0.10, 5: 0.23, 10: 0.61, 18: 0.88}
axs[0].plot(list(mes), list(mes.values()), color=C2, lw=2, marker="s", ms=4, label="Mésange 2017 (LT en 18)")
axs[0].set_title("PIB pour 1 % d'actifs en plus (%)"); axs[0].set_xlabel("années après le choc"); axs[0].legend(frameon=False)
axs[1].plot(h, -a.chomage_pt / pa, color=C1, lw=2, marker="o", ms=4, label="modèle (M8)")
mc = {1: 0.81, 2: 0.66, 3: 0.52, 5: 0.32, 10: 0.12, 18: 0.03}
axs[1].plot(list(mc), list(mc.values()), color=C2, lw=2, marker="s", ms=4, label="Mésange 2017")
axs[1].set_title("Chômage pour 1 % d'actifs en plus (pt)"); axs[1].set_xlabel("années après le choc")
sauver(fig, "f4_absorption")
print("figures écrites")
