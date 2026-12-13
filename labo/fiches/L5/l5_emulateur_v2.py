"""Lot 5, émulateur v2 (13 déc. 2026) : poids documentés et test d'additivité par simulations jointes.

Configuration centrale pF3 (R2, 2046). Dimensions et poids :
- vitesse de rappel de Z (ρ) : poids déduits des estimations historiques de D5 (labo/fiches/D5/RAPPORT.md). Neuf
  estimations de demi-vie d'un écart de chômage (cinq mesures du chômage structurel, quatre épisodes) : aucune au-delà
  de 7 ans (zone de ρ = 0,10, demi-vie modèle ≈ 9 ans), trois entre 3,5 et 7 ans (ρ = 0,20, ≈ 5 ans), six en deçà
  (ρ = 0,35, ≈ 2-3 ans). Poids bruts 0 / 0,33 / 0,67, plancher de 0,10 pour l'incertitude de transposition au modèle
  (le modèle ne retrace que les chocs permanents) [H] : 0,10 / 0,35 / 0,55.
- allocation de Z (consommation seule / 60-40 sans capital) : aucune donnée ; 0,5 / 0,5 [H, ignorance].
- part φ de l'emploi public dans le chômage d'équilibre : D4 (panel en différences 0,2-0,6 ; niveaux et littérature
  ≈ 0) : φ = 0 et φ = 0,25 à 0,5 / 0,5 [H, deux familles d'estimations à égalité].
Les probabilités qui en découlent dépendent de ces conventions : ce ne sont PAS des prévisions objectives.

Test d'additivité : écart entre l'effet de deux changements simultanés (simulation jointe) et la somme des effets
séparés, pour (ρ 0,35, allocation 60/40), (ρ 0,10, allocation 60/40), (ρ 0,35, φ 0).
"""
import itertools, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parents[1] / "D4" / "resultats"
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
V = pd.read_csv(D / "eM_variantes.csv")
V = V[(V.annee == 2046) & (V.regime == "R2")]
PROGS = ["melenchon", "le_pen", "philippe", "philippe_alt"]
val = lambda c, ind: V[V.conf == c].set_index("variante")[ind].reindex(PROGS)  # noqa: E731

L = ["# Émulateur v2 (pF3, R2, 2046)", ""]
# 1. additivité
add = []
for ind in ("dette_pt", "PIB_%"):
    c0 = val("pF3", ind)
    for joint, a1, a2 in (("pF3_r35_zf", "pF3_r35", "pF3_zf"), ("pF3_r10_zf", "pF3_r10", "pF3_zf"), ("pF3_r35_phi0", "pF3_r35", "pF3_phi0")):
        e_j = val(joint, ind) - c0
        e_s = (val(a1, ind) - c0) + (val(a2, ind) - c0)
        for p in PROGS:
            add.append({"indicateur": ind, "combinaison": joint, "programme": p, "effet_joint": e_j[p], "somme_effets": e_s[p],
                        "interaction": e_j[p] - e_s[p]})
A = pd.DataFrame(add)
L += ["## Test d'additivité", "", A.round(2).to_markdown(index=False), ""]
# 2. distribution (simulations exactes sur la grille ρ × allocation, φ ajouté par effet séparé, interaction mesurée)
POIDS_RHO = {"pF3_r10": 0.10, "pF3": 0.35, "pF3_r35": 0.55}
GRILLE = {("pF3_r10", "conso"): "pF3_r10", ("pF3", "conso"): "pF3", ("pF3_r35", "conso"): "pF3_r35",
          ("pF3_r10", "6040"): "pF3_r10_zf", ("pF3", "6040"): "pF3_zf", ("pF3_r35", "6040"): "pF3_r35_zf"}
res = {}
for ind in ("dette_pt", "PIB_%"):
    phi_eff = val("pF3_phi0", ind) - val("pF3", ind)
    tir, w = [], []
    for (rho, alloc), conf in GRILLE.items():
        for phi, wphi in (("0,25", 0.5), ("0", 0.5)):
            x = val(conf, ind) + (phi_eff if phi == "0" else 0.0)
            tir.append(x); w.append(POIDS_RHO[rho] * 0.5 * wphi)
    T = pd.DataFrame(tir); w = np.array(w) / sum(w)

    def q(s, p):
        o = np.argsort(s.values); c = np.cumsum(w[o]); return float(s.values[o][min(np.searchsorted(c, p), len(c) - 1)])
    res[ind] = pd.DataFrame({"central pF3": val("pF3", ind), "moyenne": (T.mul(w, axis=0)).sum(),
                             "p10": {p: q(T[p], .1) for p in PROGS}, "p90": {p: q(T[p], .9) for p in PROGS},
                             "min": T.min(), "max": T.max(), "P(>0)": {p: float(w[(T[p] > 0).values].sum()) for p in PROGS}})
    if ind == "dette_pt":
        ordre = T[["melenchon", "le_pen", "philippe"]].apply(lambda r: " > ".join(r.sort_values(ascending=False).index), axis=1)
        res["ordre (dette)"] = pd.Series(w, index=ordre.values).groupby(level=0).sum().sort_values(ascending=False).to_frame("poids")
for k, v in res.items():
    L += [f"## {k}", "", v.round(2).to_markdown(), ""]
(OUT / "l5_emulateur_v2.md").write_text("\n".join(L))
print("\n".join(L))
