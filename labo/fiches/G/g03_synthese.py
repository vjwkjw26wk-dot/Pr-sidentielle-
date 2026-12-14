"""Phase G — tableau comparatif, robustesse (robuste / conditionnel / non concluant) et stabilité des classements."""
import pathlib, glob
import numpy as np, pandas as pd
D = pathlib.Path(__file__).parent / "resultats"
VAR = ["A1", "V_ustar_bas", "V_ustar_haut", "V_ustar_ancien", "V_rho010", "V_rho035", "V_g066", "V_g025", "V_sansZ", "V_prime0", "V_refR0"]
FAMILLE = {"V_ustar_bas": "u*", "V_ustar_haut": "u*", "V_ustar_ancien": "u*", "V_rho010": "rho", "V_rho035": "rho",
           "V_g066": "gamma", "V_g025": "gamma", "V_sansZ": "sansZ", "V_prime0": "reference", "V_refR0": "reference"}
IND = {"PIB réel (%)": "pib_reel_ecart_%", "PIB nominal (%)": "pib_nominal_ecart_%", "Emploi (milliers)": "emploi_k_ecart_k",
       "Chômage (pt)": "chomage_%_ecart_pt", "u* (pt)": "u_star_%_ecart_pt", "Salaire réel (%)": "salaire_reel_ecart_%",
       "Pouvoir d'achat RDB (%)": "pouvoir_achat_rdb_ecart_%", "Consommation (%)": "conso_menages_vol_ecart_%",
       "Investissement FBCF (%)": "fbcf_vol_ecart_%", "Recettes (pt PIB)": "recettes_%pib_ecart_pt",
       "Dépenses (pt PIB)": "depenses_%pib_ecart_pt", "Solde (pt PIB)": "solde_%pib_ecart_pt", "Dette (pt PIB)": "dette_%pib_ecart_pt"}
HOR = (2031, 2036, 2046)
def lire(v):
    d = pd.read_csv(D / f"g01_{v}_annuel.csv"); return d
rows = []
for v in VAR + ["V_B"]:
    d = lire(v); e = d[d.type == "ecart"]
    for p in ("melenchon", "le_pen", "philippe"):
        x = e[e.programme == p].set_index("annee")
        prix = 100 * np.log((d[(d.type == "niveau") & (d.programme == p)].set_index("annee")["inflation_conso_%"] / 100 + 1).cumprod())
        prix_b = 100 * np.log((d[(d.type == "niveau") & (d.programme == "reference")].set_index("annee")["inflation_conso_%"] / 100 + 1).cumprod())
        for t in HOR:
            r = {"variante": v, "programme": p, "annee": t, **{k: float(x.loc[t, c]) for k, c in IND.items()}}
            r["Prix à la consommation (%)"] = float((prix - prix_b).loc[t])
            r["Croissance réelle moyenne (pt/an)"] = float(x.loc[t, "pib_reel_ecart_%"]) / (t - 2026)
            rows.append(r)
T = pd.DataFrame(rows); T.to_csv(D / "g03_tableau_comparatif.csv", index=False, float_format="%.3f")
INDS = [c for c in T.columns if c not in ("variante", "programme", "annee")]
# robustesse : variantes de lecture A ; seuil de signe = 5 % de l'écart central (min 0,05)
def classer(s, central):
    seuil = max(0.05, 0.05 * abs(central))
    sg = lambda y: 0 if abs(y) < seuil else np.sign(y)
    base = sg(central)
    if base == 0:
        return "non concluant (≈ 0)"
    hors = {v: sg(s[v]) for v in s.index if v != "A1"}
    contraires = sorted({FAMILLE[v] for v, g in hors.items() if g != base})
    if not contraires:
        return "robuste"
    if contraires == ["sansZ"]:
        return "conditionnel (fermeture Z)"
    if contraires == ["reference"]:
        return "conditionnel (référence)"
    return "non concluant" if len(contraires) > 1 or "u*" in contraires or "rho" in contraires and "sansZ" in contraires else f"conditionnel ({', '.join(contraires)})"
R = []
for p in ("melenchon", "le_pen", "philippe"):
    for t in HOR:
        s = T[(T.programme == p) & (T.annee == t) & T.variante.isin(VAR)].set_index("variante")
        for k in INDS:
            R.append({"programme": p, "annee": t, "indicateur": k, "central_A1": s.loc["A1", k], "min": s[k].min(), "max": s[k].max(),
                      "lecture_B": float(T[(T.programme == p) & (T.annee == t) & (T.variante == "V_B")][k].iloc[0]),
                      "statut": classer(s[k], s.loc["A1", k])})
R = pd.DataFrame(R); R.to_csv(D / "g03_robustesse.csv", index=False, float_format="%.3f")
# classements par indicateur (du plus élevé au plus bas), stabilité entre variantes de lecture A
C = []
for t in HOR:
    for k in INDS:
        ordres = {}
        for v in VAR:
            s = T[(T.variante == v) & (T.annee == t)].set_index("programme")[k]
            ordres[v] = " > ".join(s.sort_values(ascending=False).index)
        c0 = ordres["A1"]; n = sum(o == c0 for o in ordres.values())
        C.append({"annee": t, "indicateur": k, "classement_A1": c0, "identique_dans": f"{n}/{len(VAR)}",
                  "autres": "; ".join(sorted({o for o in ordres.values() if o != c0}))})
pd.DataFrame(C).to_csv(D / "g03_classements.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
print(R[R.annee.isin([2036, 2046])].round(2).to_string(index=False))
print(pd.DataFrame(C)[lambda x: x.annee == 2046].to_string(index=False))
