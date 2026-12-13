"""Lot 6 — tableau des MVPF, effets par décile, combinaisons (métamodèle additif) et frontières de Pareto.
Convention L6-04 : pour les mesures qui augmentent le travail fourni (âge légal, durée du travail), le gain de revenu
d'activité supplémentaire est compensé par la perte de temps libre (théorème de l'enveloppe, Hendren-Sprung-Keyser) :
CAP corrigé = CAP − variation actualisée de la masse salariale nette réelle (taux net 0,77 du brut [H])."""
import sys, pathlib, pickle, itertools
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m46_evaluation as E46
OUT = pathlib.Path(__file__).parent / "resultats"
conf = sys.argv[1] if len(sys.argv) > 1 else "pG1"
R = pickle.load(open(OUT / f"l601_resultats_{conf}.pkl", "rb")); b = R.pop("_reference")
TRAVAIL = {"M18_age_legal_65", "M21_37_heures"}
C0 = E46.CONVENTIONS; r = C0["taux"]
lignes, dec = [], {}
for k, v in R.items():
    a, va, ef = v["traj"], v["eval"]["va"], v["eval"]["effets"]
    x = va[("central", 2046)]
    corr = 0.0
    if k in TRAVAIL:
        mb = 0.77 * ((a.salaire * a.emploi / a.pc) - (b.salaire * b.emploi / b.pc)) * float(b.pc[2025])
        corr = E46.valeur_actuelle(mb, r, C0["debut"], 2046)
    cap = x["cap_VA_M€"] - corr
    m = E46.mvpf(cap, x["cout_net_VA_M€"])
    D = v["deciles"]; d36 = D[D.annee == 2036].set_index("decile")
    pct = 100 * d36.total / d36.niveau_de_vie_base
    dec[k] = pct
    lignes.append({"mesure": k, "cout_net_VA_Md": x["cout_net_VA_M€"] / 1e3, "cap_revenus_VA_Md": x["cap_revenus_VA_M€"] / 1e3,
                   "cap_services_VA_Md": x["cap_services_VA_M€"] / 1e3, "correction_loisir_Md": -corr / 1e3,
                   "cap_VA_Md": cap / 1e3, "mvpf": m["mvpf"], "lecture": m["type"],
                   "mvpf_hors_services": E46.mvpf(cap - x["cap_services_VA_M€"], x["cout_net_VA_M€"])["mvpf"],
                   "mvpf_2036": E46.mvpf(va[("central", 2036)]["cap_VA_M€"] - (corr if k not in TRAVAIL else
                                         E46.valeur_actuelle(mb, r, C0["debut"], 2036)), va[("central", 2036)]["cout_net_VA_M€"])["mvpf"],
                   "mvpf_taux_2%": E46.mvpf(va[("0.020", 2046)]["cap_VA_M€"] - corr, va[("0.020", 2046)]["cout_net_VA_M€"])["mvpf"],
                   "mvpf_taux_4,5%": E46.mvpf(va[("0.045", 2046)]["cap_VA_M€"] - corr, va[("0.045", 2046)]["cout_net_VA_M€"])["mvpf"],
                   **{f"{q}_{h}": ef[h][q] for h in (2030, 2046) for q in ("PIB_%", "emploi_k", "salaire_reel_%", "productivite_%", "dette_pt")},
                   "D1_%_2036": pct[1], "D5_%_2036": pct[5], "D10_%_2036": pct[10], "ecart_D1_D10_pt": pct[1] - pct[10]})
T = pd.DataFrame(lignes).set_index("mesure")
T.to_csv(OUT / f"l602_mvpf_{conf}.csv")
pd.DataFrame(dec).T.to_csv(OUT / f"l602_deciles_2036_{conf}.csv")
pd.set_option("display.width", 220)
print(T[["cout_net_VA_Md", "cap_VA_Md", "mvpf", "mvpf_hors_services", "mvpf_taux_4,5%", "emploi_k_2046", "dette_pt_2046", "ecart_D1_D10_pt"]].round(2).to_string())

# ---- combinaisons (métamodèle additif ; M02 identique à M01 dans le modèle : exclue)
K = [k for k in T.index if not k.startswith("M02")]
obj = {"cap_VA_Md": T.cap_VA_Md, "egalite_D1_D10_pt": T.ecart_D1_D10_pt, "emploi_k_2036": pd.Series({k: R[k]["eval"]["effets"][2036]["emploi_k"] for k in R}),
       "productivite_%_2046": T["productivite_%_2046"], "moins_dette_pt_2046": -T["dette_pt_2046"]}
V = np.array([[obj[o][k] for o in obj] for k in K], dtype=np.float32)
Y = np.zeros((1, len(obj)), dtype=np.float32)
for v in V:
    Y = np.concatenate([Y, Y + v])            # bit i ↔ mesure K[i]
n = len(Y)
print(f"\n{n} combinaisons de {len(K)} mesures")
fronts = {}
for o in [x for x in obj if x != "moins_dette_pt_2046"]:
    j = list(obj).index(o)
    f = E46.front_2d(Y[:, -1], Y[:, j]); fronts[o] = f
sel = np.unique(np.concatenate(list(fronts.values()) + [np.random.default_rng(0).choice(n, 100_000, replace=False)]))
nd = sel[E46.non_domines(Y[sel].astype(float))]
nom = lambda i: "+".join(K[b_][:3] for b_ in range(len(K)) if (i >> b_) & 1) or "aucune"  # noqa: E731
rows = []
for o, f in fronts.items():
    for i in f:
        rows.append({"front": f"{o} / dette", "combinaison": nom(i), **dict(zip(obj, Y[i].round(2)))})
pd.DataFrame(rows).to_csv(OUT / f"l602_fronts_{conf}.csv", index=False)
pd.DataFrame([{"combinaison": nom(i), **dict(zip(obj, Y[i].round(2)))} for i in nd]).to_csv(OUT / f"l602_pareto5_{conf}.csv", index=False)
print("front 5 objectifs (échantillon + fronts 2D) :", len(nd), "points")
# ε-contrainte : meilleur niveau de vie / égalité / emploi pour une dette 2046 au plus égale à la référence (−0) et à −5 pts
cible = []
for seuil in (5.0, 0.0, -5.0):
    for o in ("cap_VA_Md", "egalite_D1_D10_pt", "emploi_k_2036"):
        i = E46.epsilon_contrainte(Y[:, list(obj).index(o)], -Y[:, -1], seuil)
        cible.append({"dette_max_pt": seuil, "objectif": o, "combinaison": nom(i), **dict(zip(obj, Y[i].round(2)))})
CB = pd.DataFrame(cible); CB.to_csv(OUT / f"l602_cibles_{conf}.csv", index=False)
print(CB.to_string())
# fréquence de chaque mesure sur le front 5D (mesures dominantes / rarement retenues)
freq = {K[b_]: float(np.mean([(i >> b_) & 1 for i in nd])) for b_ in range(len(K))}
pd.Series(freq).sort_values().to_csv(OUT / f"l602_frequence_front_{conf}.csv")
print(pd.Series(freq).sort_values().round(2).to_string())
