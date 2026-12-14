"""Phase G — matériaux du rapport (tableaux de données des diapositives et annexes), à partir des résultats g01-g08.
Aucune simulation. Sorties : labo/fiches/G/rapport_materiaux/*.csv. Les éventails sont des plages de sensibilité entre
variantes, PAS des intervalles de confiance."""
import pathlib, json, ast, pickle
import numpy as np, pandas as pd
D = pathlib.Path(__file__).parent / "resultats"; O = pathlib.Path(__file__).parent / "rapport_materiaux"; O.mkdir(exist_ok=True)
NOMS = {"melenchon": "Mélenchon", "le_pen": "Le Pen", "philippe": "Philippe"}
R = pd.read_csv(D / "g03_robustesse.csv"); T = pd.read_csv(D / "g03_tableau_comparatif.csv")
# statut final : la dette 2036 est robuste en signe mais conditionnelle au niveau de la référence pour son ampleur (contrôle 2)
def statut(r):
    s = r.statut
    if r.indicateur == "Dette (pt PIB)" and s == "robuste":
        return "robuste en signe ; ampleur conditionnelle (référence)"
    return s
R["statut_final"] = R.apply(statut, axis=1)
IND5 = ["PIB réel (%)", "Emploi (milliers)", "Chômage (pt)", "Prix à la consommation (%)", "Salaire réel (%)", "Pouvoir d'achat RDB (%)",
        "Consommation (%)", "Investissement FBCF (%)", "Recettes (pt PIB)", "Dépenses (pt PIB)", "Solde (pt PIB)", "Dette (pt PIB)"]
tb = R[R.annee.isin([2031, 2036]) & R.indicateur.isin(IND5)][["programme", "annee", "indicateur", "central_A1", "min", "max", "statut_final"]]
tb.programme = tb.programme.map(NOMS); tb.to_csv(O / "s05_tableau_de_bord_2031_2036.csv", index=False, float_format="%.2f")
ev = R[(R.annee == 2046) & R.indicateur.isin(IND5)][["programme", "indicateur", "central_A1", "min", "max", "statut_final"]]
ev.programme = ev.programme.map(NOMS); ev.to_csv(O / "s13_eventail_2046.csv", index=False, float_format="%.2f")
# séries annuelles A1 + enveloppe (min/max des variantes de lecture A) pour PIB, emploi, prix, dette
VAR = ["A1", "V_ustar_bas", "V_ustar_haut", "V_ustar_ancien", "V_rho010", "V_rho035", "V_g066", "V_g025", "V_sansZ", "V_prime0", "V_refR0"]
S = []
for v in VAR:
    d = pd.read_csv(D / f"g01_{v}_annuel.csv"); e = d[d.type == "ecart"]
    for c in ("pib_reel_ecart_%", "emploi_k_ecart_k", "dette_%pib_ecart_pt", "solde_%pib_ecart_pt", "salaire_reel_ecart_%", "pouvoir_achat_rdb_ecart_%"):
        for p in NOMS:
            x = e[e.programme == p].set_index("annee")[c]
            S += [{"variante": v, "programme": NOMS[p], "indicateur": c, "annee": t, "valeur": float(x[t])} for t in x.index]
S = pd.DataFrame(S)
env = S.groupby(["programme", "indicateur", "annee"]).valeur.agg(["min", "max"]).join(S[S.variante == "A1"].set_index(["programme", "indicateur", "annee"]).valeur.rename("A1"))
env.reset_index().to_csv(O / "s06_s13_series_annuelles_enveloppes.csv", index=False, float_format="%.3f")
# lecture B : effort supplémentaire requis (pt PIB)
B = pickle.load(open(D / "g01_V_B.pkl", "rb")); A = pickle.load(open(D / "g01_A1.pkl", "rb"))
lb = [{"programme": NOMS[p], "annee": t, "effort_objectif_pt_PIB": float(B[p].impose_effort_objectif[t]), "solde_B_%PIB": float(B[p].solde_pib[t]),
       "solde_A_%PIB": float(A[p].solde_pib[t])} for p in NOMS for t in range(2027, 2033)]
pd.DataFrame(lb).to_csv(O / "s15_lecture_B_effort.csv", index=False, float_format="%.2f")
# canaux 2036
C = pd.concat(pd.read_csv(f) for f in D.glob("g04_canaux_*.csv")); C = C[C.annee.isin([2031, 2036])]; C.programme = C.programme.map(NOMS)
C.to_csv(O / "s14_canaux_2031_2036.csv", index=False, float_format="%.2f")
# pont v40
P = pd.concat(pd.read_csv(f) for f in D.glob("g06_pont_*.csv")); P.programme = P.programme.map(NOMS)
P[P.annee.isin([2036, 2046])].sort_values(["programme", "annee", "etape"]).to_csv(O / "s18_pont_v40_A1.csv", index=False, float_format="%.2f")
# déciles : Le Pen (niveaux), Philippe (D1), Mélenchon (profil relatif D1 − D10 seulement)
Dd = pd.read_csv(next(D.glob("g07_deciles_*.csv")))
a1 = Dd[(Dd.variante == "A1") & Dd.annee.isin([2031, 2036])]
lp = a1[a1.programme == "le_pen"][["annee", "decile", "niveau_de_vie_%"]].assign(programme="Le Pen", publication="niveaux")
ph = a1[(a1.programme == "philippe") & (a1.decile == 1)][["annee", "decile", "niveau_de_vie_%"]].assign(programme="Philippe", publication="D1 seulement")
pv = Dd[Dd.annee.isin([2031, 2036]) & Dd.decile.isin([1, 10])].pivot_table(index=["variante", "programme", "annee"], columns="decile", values="niveau_de_vie_%")
pv["D1_moins_D10"] = pv[1] - pv[10]; prof = pv.D1_moins_D10.groupby(["programme", "annee"]).agg(["min", "max"]).join(pv.xs("A1").D1_moins_D10.rename("A1"))
pd.concat([lp, ph]).to_csv(O / "s09b_deciles_publiables.csv", index=False, float_format="%.2f")
prof.reset_index().assign(programme=lambda x: x.programme.map(NOMS)).to_csv(O / "s09b_profil_D1_moins_D10.csv", index=False, float_format="%.2f")
# couverture et omissions
cv = pd.read_csv(D / "g02_couverture.csv"); pd.crosstab(cv.candidat.map(NOMS), cv.classe).to_csv(O / "s04_couverture.csv")
pd.read_csv(D / "g08_omissions.csv").to_csv(O / "s04_omissions_quantifiees.csv", index=False, float_format="%.2f")
# référence (niveaux) et tests de portée
ref = []
for v in ("A1", "V_prime0", "V_refR0"):
    d = pd.read_csv(D / f"g01_{v}_annuel.csv"); r = d[(d.type == "niveau") & (d.programme == "reference")]
    ref.append(r[["annee", "croissance_reelle_%", "inflation_conso_%", "chomage_%", "u_star_%", "solde_%pib", "dette_%pib", "interets_%pib", "Z_%pib"]].assign(reference=v))
pd.concat(ref).to_csv(O / "s03_references.csv", index=False, float_format="%.2f")
print(sorted(p.name for p in O.glob("*.csv")))
