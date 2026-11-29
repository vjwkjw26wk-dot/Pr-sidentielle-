"""V2-02 — décomposition de l'effet de l'âge légal à 65 ans (montée progressive dès 2028) sur les finances publiques.
Écarts à la référence du même environnement (R2 figé, taux exogènes), en points de PIB nominal de la variante et en Md€.
Configurations : p4 (v1.2), p5 (refonte v2, maintien dans l'emploi des seniors) et p5abs (p5 sans maintien : les
actifs supplémentaires sont absorbés par le marché du travail, comportement de la première version de p5). Option --gel-autres : variante de convention où les « autres dépenses »
(subventions, investissement public, autres transferts) suivent le PIB nominal de la RÉFÉRENCE et non celui du scénario."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P

COMP_R = ["cotisations", "tva_etc", "fp_impots_menages", "is_", "fp_autres_recettes"]
COMP_D = ["fp_pensions_ajust", "fp_prestations_base", "fp_are", "fp_remunerations_publiques", "fp_conso_publique_hors_remun",
          "fp_autres_depenses", "interets"]
rows = []
for conf in sys.argv[1:] or ["p4", "p5"]:
    env = G.Environnement.charger("p5" if conf == "p5abs" else conf, "part_constante")
    if conf == "p5abs":                                   # variante : seniors absorbés par le marché du travail
        import copy
        env.R = copy.deepcopy(env.R); env.R["exogenes"].retention_seniors = False
    eh = G.Environnement.charger("p4" if conf == "p4" else "p5_beta044", "historique")
    tr = P.traduire({"age_legal": 65}, eh, "age65", microsimulation="reprise", statique=None, debuts={"age_legal": 2028})
    reg = G.regime("R2"); ref = G.simuler(env, reg); b = ref["trajectoire"]
    a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
    for t in (2030, 2032, 2037, 2046):
        d = {c: float(a[c][t] - b[c][t]) for c in COMP_R + COMP_D + ["recettes", "depenses", "solde", "dette", "pib_nominal"]}
        pn = float(a.pib_nominal[t])
        r = dict(conf=conf, annee=t, pib_vol_pct=100 * np.log(a.pib[t] / b.pib[t]), prix_pct=100 * np.log(a.pc[t] / b.pc[t]),
                 emploi_k=a.emploi[t] - b.emploi[t], chomage_pt=a.chomage[t] - b.chomage[t],
                 solde_pt=a.solde_pib[t] - b.solde_pib[t], dette_pt=a.dette_pib[t] - b.dette_pib[t],
                 dette_Md=d["dette"] / 1e3, pibn_Md=d["pib_nominal"] / 1e3)
        for c in COMP_R + COMP_D + ["recettes", "depenses", "solde"]:
            r[c + "_Md"] = d[c] / 1e3
        # effet « dénominateur » : variation du ratio recettes (dépenses)/PIB due au seul PIB nominal
        r["recettes_ratio_pt"] = 100 * (a.recettes[t] / a.pib_nominal[t] - b.recettes[t] / b.pib_nominal[t])
        r["depenses_ratio_pt"] = 100 * (a.depenses[t] / a.pib_nominal[t] - b.depenses[t] / b.pib_nominal[t])
        r["dette_effet_denominateur_pt"] = 100 * float(b.dette[t]) * (1 / float(a.pib_nominal[t]) - 1 / float(b.pib_nominal[t]))
        rows.append(r)
d = pd.DataFrame(rows)
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
d.to_csv(out / "v202_decomposition.csv", index=False)
pd.set_option("display.width", 250)
print(d.set_index(["conf", "annee"]).T.round(2).to_string())
