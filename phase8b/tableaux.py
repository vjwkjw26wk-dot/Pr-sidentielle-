"""Tableaux et figure de l'audit B (investissement hors APU de LFI) pour rapport_v11."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(R / "rapport_v11")); import generer as GN
d = pd.read_csv(R / "phase8b/resultats/hors_apu_synthese.csv").set_index(["scénario", "horizon"])
s = d.loc["sans investissement hors budget"]
sc = [x for x in d.index.get_level_values(0).unique() if not x.startswith("sans")]
rows, contrib = [], []
for x in sc:
    for h in (5, 10, 20):
        r = d.loc[(x, h)]
        rows.append({"Scénario": x, "Horizon": f"{h} ans", "Investissement additionnel (Md€ 2025/an)": GN.fr(r["investissement additionnel (Md€ 2025)"], 0, False),
                     "PIB (%)": GN.fr(r["PIB (%)"]), "Emploi (milliers)": GN.fr(r["emploi (milliers)"], 0),
                     "Solde (pt PIB)": GN.fr(r["solde (pt PIB)"]), "Dette (pt PIB)": GN.fr(r["dette (pt PIB)"])})
        contrib.append({"Scénario": x, "Horizon": f"{h} ans", "PIB (%)": GN.fr(r["PIB (%)"] - s.loc[h, "PIB (%)"], 2),
                        "Emploi (milliers)": GN.fr(r["emploi (milliers)"] - s.loc[h, "emploi (milliers)"], 0),
                        "Investissement des SNF (%)": GN.fr(r["investissement des SNF (%)"] - s.loc[h, "investissement des SNF (%)"], 2),
                        "Solde (pt PIB)": GN.fr(r["solde (pt PIB)"] - s.loc[h, "solde (pt PIB)"], 2),
                        "Dette (pt PIB)": GN.fr(r["dette (pt PIB)"] - s.loc[h, "dette (pt PIB)"], 1)})
T = GN.TAB
(T / "horsapu_programme.md").write_text(pd.DataFrame(rows).to_markdown(index=False) + "\n")
(T / "horsapu_contribution.md").write_text(pd.DataFrame(contrib).to_markdown(index=False) + "\n")
fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True)
y = np.arange(len(sc))
for ax, (ind, lab) in zip(axs, (("PIB (%)", "PIB, contribution à 10 ans, %"), ("dette (pt PIB)", "Dette, contribution, pt de PIB"))):
    if ind == "PIB (%)":
        v = [d.loc[(x, 10), ind] - s.loc[10, ind] for x in sc]
        ax.barh(y, v, 0.6, color="#257de0")
    else:
        for k, (h, col) in enumerate(((10, "#84b9f3"), (20, "#1757ac"))):
            v = [d.loc[(x, h), ind] - s.loc[h, ind] for x in sc]
            ax.barh(y + (k - 0.5) * 0.36, v, 0.34, color=col, label=f"{h} ans")
        ax.legend(loc="upper right")
    ax.axvline(0, color="#888888", lw=0.8); ax.grid(axis="x", color="#e3e3e3", lw=0.6); ax.set_title(lab, fontsize=8.5)
axs[0].set_yticks(y, sc, fontsize=7.5); axs[0].invert_yaxis()
GN.sauver(fig, "audit_b_horsapu", pd.DataFrame(contrib))
print("ok")
