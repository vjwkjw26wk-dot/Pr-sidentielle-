"""V4-03 — Dette publique et niveau de vie : indicateurs, décomposition de la dynamique de dette et canaux de
transmission (programmes Mélenchon, Le Pen, Philippe ; configuration p5, régime R2 figé).

Grille reprise de la note « Poids de la dette publique sur les ménages » (29/11/2026) :
  I1 coût réel de la dette par ménage = (intérêts − inflation × dette de début d'année) / ménages ;
  I2 effort de stabilisation par ménage = (s̄ − s_p) × PIB / ménages, s̄ = (r − g)/(1 + g) × d_{t−1}, décomposé en
     composante « dette héritée » (s̄) et « déficit primaire » (−s_p) ;
  I3 couverture patrimoniale = investissement public supplémentaire / dette supplémentaire (écart à la référence).
Décomposition (identité, par monde puis en écart) : Δd_t = −s_p,t + i_t d_{t−1}/(1+g_t) − g_t d_{t−1}/(1+g_t) + résidu.
Canal du financement (contrefactuel) : même programme sous une règle budgétaire ACTIVE (R2 symétrique : l'écart de
dette déclenche un ajustement moitié dépenses, moitié recettes), comparé au régime figé. L'écart isole ce que le
financement de la dette supplémentaire coûterait aux ménages (macro ; distribution par la lecture hybride M16).
Sortie : labo/fiches/V4/resultats/v403_dette.pkl et .csv
"""
import pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(R / "labo" / "fiches" / "V3")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)
RES3 = R / "labo" / "fiches" / "V3" / "resultats"
CAND = ("melenchon", "le_pen", "philippe")
ANS = list(range(2026, 2037))


def indicateurs(tr, menages):
    """Indicateurs annuels d'une trajectoire (M€ courants → euros constants de 2024 par ménage)."""
    d = tr.dette / tr.pib_nominal                              # ratio
    g = tr.pib_nominal / tr.pib_nominal.shift(1) - 1
    i = tr.interets / tr.dette.shift(1)                        # taux apparent
    pi = tr.pc / tr.pc.shift(1) - 1
    sp = tr.solde_primaire_pib / 100
    sbar = (i - g) / (1 + g) * d.shift(1)
    defl = tr.pc / tr.pc[2024]
    m = pd.Series(menages).reindex(tr.index).interpolate().bfill().ffill()
    out = pd.DataFrame({
        "dette_Md": tr.dette / 1e3, "dette_pib": 100 * d, "variation_dette_Md": tr.dette.diff() / 1e3,
        "solde_pib": tr.solde_pib, "solde_primaire_pib": tr.solde_primaire_pib, "interets_pib": 100 * tr.interets / tr.pib_nominal,
        "interets_recettes": 100 * tr.interets / tr.recettes, "taux_apparent": 100 * i, "croissance_nominale": 100 * g,
        "I1_cout_reel_menage": (tr.interets - pi * tr.dette.shift(1)) * 1e6 / defl / m,
        "I2_effort_menage": (sbar - sp) * tr.pib_nominal * 1e6 / defl / m,
        "I2_dette_heritee": sbar * tr.pib_nominal * 1e6 / defl / m,
        "I2_deficit_primaire": -sp * tr.pib_nominal * 1e6 / defl / m,
        # décomposition de Δd (points de PIB)
        "dd_total": 100 * d.diff(), "dd_solde_primaire": -100 * sp,
        "dd_interets": 100 * i * d.shift(1) / (1 + g), "dd_denominateur": -100 * g * d.shift(1) / (1 + g)})
    out["dd_residu"] = out.dd_total - out.dd_solde_primaire - out.dd_interets - out.dd_denominateur
    return out.loc[ANS]


def main():
    env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    ref_res = pickle.load(open(RES3 / "v301_reference_p5.pkl", "rb"))
    menages = {t: float(M.poids.sum()) for t, M in ref_res["menages"].items()}
    trads = pickle.load(open(R / "labo/fiches/V4/resultats/traductions_p5.pkl", "rb"))
    out = {"reference": None, "programmes": {}}
    reg_f = G.regime("R2")
    ref_f = G.simuler(env, reg_f)
    b = ref_f["trajectoire"]
    out["reference"] = indicateurs(b, menages)
    lignes = []
    for c in CAND:
        s = pickle.load(open(RES3 / f"v301_{c}_p5.pkl", "rb"))
        a = s["macro_D"]                                       # régime figé, boucle de consommation (campagne V3)
        ind = indicateurs(a, menages)
        # contrefactuels de financement : le programme garde le solde public de la référence (objectif budgétaire =
        # solde de référence dès 2027), l'écart étant comblé par (i) dépenses (consommation publique et prestations,
        # moitié-moitié) ou (ii) impôts des ménages
        ef = G.evaluer(env, reg_f, P.programme(trads[c][0]), ref=ref_f)
        af = ef["variante"]["trajectoire"]
        cib = {t: float(b.solde_pib[t]) for t in range(2027, 2048)}
        canal = {}
        lg = lambda x, y: float(100 * np.log(x / y))  # noqa: E731
        traj = {"figé": af}
        for nom_f, parts in (("financé par les dépenses", {"conso_publique": 0.5, "prestations": 0.5}),
                             ("financé par les impôts des ménages", {"impots_menages": 1.0})):
            obj = G.ObjectifBudgetaire(cibles=cib, parts=parts, debut=2027, nom=nom_f)
            eo = G.evaluer(env, reg_f, P.programme(trads[c][0]), ref=ref_f, objectif=obj)
            traj[nom_f] = eo["variante"]["trajectoire"]
        for t in (2031, 2036):
            canal[t] = {k: {"PIB": lg(a_.pib[t], b.pib[t]), "rdb_reel": lg(a_.rdb[t] / a_.pc[t], b.rdb[t] / b.pc[t]),
                            "dette_pt": float(a_.dette_pib[t] - b.dette_pib[t]), "emploi_k": float(a_.emploi[t] - b.emploi[t]),
                            "effort_objectif_pt": float(a_.impose_effort_objectif[t] - b.impose_effort_objectif[t])}
                        for k, a_ in traj.items()}
        aa = traj["financé par les dépenses"]; ba = b
        out["programmes"][c] = {"indicateurs": ind, "ecart": ind - out["reference"], "canal_financement": canal,
                                "macro_actif": aa, "ref_actif": ba}
        e = ind - out["reference"]
        for t in (2031, 2036):
            lignes.append({"programme": c, "annee": t, **{k: float(e.loc[t, k]) for k in e.columns},
                           **{f"{k2}_{k1}": v2 for k1, d1 in canal[t].items() for k2, v2 in d1.items()}})
        print(c, "fait", flush=True)
    pickle.dump(out, open(OUT / "v403_dette.pkl", "wb"))
    pd.DataFrame(lignes).to_csv(OUT / "v403_dette.csv", index=False)
    print(pd.DataFrame(lignes).round(2).T.to_string())


if __name__ == "__main__":
    main()
