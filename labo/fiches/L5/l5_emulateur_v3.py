"""Lot 5, émulateur v3 (13 déc. 2026, soir) — configuration centrale pG2 (R2), six dimensions d'incertitude.

Dimensions, valeurs et poids (tous documentés ; [D] donnée, [E] estimé, [H] hypothèse) :
- ρ, vitesse de rappel de Z (0,10 / 0,20 / 0,35) : poids marginaux 0,10 / 0,35 / 0,55 déduits des neuf demi-vies
  historiques de D5 (aucune au-delà de 7 ans) avec plancher de 0,10 [E/H] ;
- β, pente de la courbe de salaire : 0,018 (Mésange 2017, central) / 0,044 (équation estimée v1.2) : 0,5 / 0,5 [H] ;
  DÉPENDANCE : une courbe plus pentue (salaires plus réactifs au chômage) va avec un rappel plus rapide : ρ | β=0,044 :
  0,05 / 0,30 / 0,65 ; ρ | β=0,018 : 0,15 / 0,40 / 0,45 (marges conservées) [H] ;
- allocation de Z : consommation seule (central) / 60-40 consommation-investissement sans capital : 0,5 / 0,5 [H] ;
- φ, part de l'emploi public dans le retour à l'équilibre : 0,25 (central) / 0 : 0,5 / 0,5 [E/H, D4] ;
- productivité du capital public, de la R&D et de l'éducation (M44) : élasticités ×0,5 / ×1 / ×1,5 :
  0,25 / 0,5 / 0,25 [H, plage de la littérature] ;
- compétitivité-prix (m40) : élasticités des exportations et des importations basses (−0,56 / −0,16), centrales
  (−0,73 / −0,35, Mésange) ou hautes (−1,27 / −0,94 : FR-BDF, importations hors énergie × 0,85) : 0,25 / 0,5 / 0,25 [L/H, PARAMS_DOC de m40] ; la variante
  de demande adressée (pG2_com) était inopérante (clé de cache, L5-03) et n'est plus utilisée.
Méthode : effet central + effets principaux (variantes une à une) + interactions mesurées par simulations jointes
(ρ×allocation : grille exacte ; ρ 0,35 × β 0,044) ; les autres interactions sont supposées nulles (non additivité
mesurée ≤ 2,5 points en v2). Tirage exhaustif de la grille (2×3×2×2×3×3 = 216 états pondérés).
Les probabilités dépendent de ces conventions : ce sont des probabilités conditionnelles aux hypothèses, arrondies à
5 % ; les quantiles sont arrondis au point."""
import itertools, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parents[1] / "D4" / "resultats"
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
V = pd.concat([pd.read_csv(D / "eP_variantes.csv"), pd.read_csv(D / "eQ_variantes.csv"), pd.read_csv(D / "eR_variantes.csv"), pd.read_csv(D / "eS_variantes.csv")])
V = V[V.regime == "R2"].drop_duplicates(["conf", "variante", "annee"], keep="last")
PROGS = ["melenchon", "le_pen", "philippe"]
INDS = [c for c in ("dette_pt", "PIB_%", "emploi_k", "chomage_pt", "salaire_reel_%", "solde_ext_pt") if c in V.columns]
rows = []
for an in (2036, 2046):
    W = V[V.annee == an]
    val = lambda c, ind: W[W.conf == c].set_index("variante")[ind].reindex(PROGS)  # noqa: E731
    for ind in INDS:
        c0 = val("pG2", ind)
        grille_rz = {(r, z): val({("c", "c"): "pG2", ("r10", "c"): "pG2_r10", ("r35", "c"): "pG2_r35", ("c", "f"): "pG2_zf",
                                  ("r10", "f"): "pG2_r10_zf", ("r35", "f"): "pG2_r35_zf"}[(r, z)], ind) for r in ("r10", "c", "r35") for z in ("c", "f")}
        e_b, e_phi = val("pG2_b", ind) - c0, val("pG2_phi0", ind) - c0
        i_r35b = val("pG2_r35_b", ind) - val("pG2_r35", ind) - e_b
        e_k = {"bas": val("pG2_kbas", ind) - c0, "c": 0 * c0, "haut": val("pG2_khaut", ind) - c0}
        e_com = {"bas": val("pG2_comb2", ind) - c0, "c": 0 * c0, "haut": val("pG2_comh2", ind) - c0}
        PR = {"0.018": {"r10": 0.15, "c": 0.40, "r35": 0.45}, "0.044": {"r10": 0.05, "c": 0.30, "r35": 0.65}}
        tir, w = [], []
        for beta, r, z, phi, k, com in itertools.product(("0.018", "0.044"), ("r10", "c", "r35"), ("c", "f"), ("0.25", "0"),
                                                         ("bas", "c", "haut"), ("bas", "c", "haut")):
            x = grille_rz[(r, z)].copy()
            if beta == "0.044":
                x = x + e_b + (i_r35b if r == "r35" else 0)
            if phi == "0":
                x = x + e_phi
            x = x + e_k[k] + e_com[com]
            tir.append(x)
            w.append(0.5 * PR[beta][r] * 0.5 * 0.5 * {"bas": 0.25, "c": 0.5, "haut": 0.25}[k] * {"bas": 0.25, "c": 0.5, "haut": 0.25}[com])
        T = pd.DataFrame(tir); w = np.array(w) / sum(w)
        def q(s, p):
            o = np.argsort(s.values); cw = np.cumsum(w[o]); return float(s.values[o][np.searchsorted(cw, p)])
        for p in PROGS:
            s = T[p]
            ar = (lambda x: round(x / 10) * 10) if ind == "emploi_k" else ((lambda x: round(x)) if ind == "dette_pt" else (lambda x: round(2 * x) / 2))
            rows.append({"annee": an, "indicateur": ind, "programme": p, "central": round(float(c0[p]), 1),
                         "p10": ar(q(s, 0.1)), "p50": ar(q(s, 0.5)), "p90": ar(q(s, 0.9)),
                         "P(>0)": round(20 * float(w[(s > 0).values].sum())) / 20,
                         "interaction_r35xbeta": round(float(i_r35b[p]), 1)})
        if ind == "dette_pt":
            ordre = T[PROGS].apply(lambda r: ">".join(r.sort_values(ascending=False).index), axis=1)
            for o_, pw in pd.Series(w).groupby(ordre.values).sum().sort_values(ascending=False).items():
                rows.append({"annee": an, "indicateur": "ordre_dette", "programme": o_, "P(>0)": round(20 * pw) / 20})
R = pd.DataFrame(rows); R.to_csv(OUT / "l5_emulateur_v3.csv", index=False)
pd.set_option("display.width", 200)
print(R[R.annee == 2046].to_string())
