"""V2-04 — calibrage différencié de l'âge légal (p5, p5x) et sensibilité. Écarts à la référence du même environnement
(R2 figé ; p5x : règle de la BCE). Chocs : 65 ans (+1 an par rapport à 64 ans, +3 mois par génération dès 2028) et
62 ans (abaissement, même calendrier). Variantes : paramètres de M31.RETRAITE modifiés un à un.
Comparaison : COR 2026, doc 2, tableau 4 (+1 an d'AOD, montée en charge IMMÉDIATE — notre choc est progressif : seuls
les horizons ≥ 10 ans sont comparables) : emploi LT 210-230 milliers, PIB LT +0,7 à +0,93 %, solde primaire LT +0,2 à
+0,42 pt. Sortie : resultats/v204_calibration_retraite.csv"""
import copy, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m31_marche_travail as M31

VARIANTES = {
    "central": {},
    "k_0.53": {"k_relevement": 0.53}, "k_0.73": {"k_relevement": 0.73}, "k_0.89_v12": {"k_relevement": 0.89},
    "transmission_0.6": {"transmission": 0.6},
    "sans_VA": {"va_seniors": None},
    "subst_0.08": {"substitution_hors_are": 0.08}, "subst_0.17": {"substitution_hors_are": 0.17},
    "r_0": {"remplacement_abaissement": 0.0}, "r_0.5": {"remplacement_abaissement": 0.5},
    "kbas_0.6": {"k_abaissement": 0.6},
}
CAS = [("p5", "65", v) for v in ("central", "k_0.53", "k_0.73", "k_0.89_v12", "transmission_0.6", "sans_VA", "subst_0.08", "subst_0.17")] \
    + [("p5", "62", v) for v in ("central", "r_0", "r_0.5", "kbas_0.6", "sans_VA")] \
    + [("p5x", "65", "central"), ("p5x", "62", "central"), ("p5abs", "65", "central"), ("p4", "65", "central"), ("p4", "62", "central")]
if len(sys.argv) > 1:
    CAS = [c for c in CAS if c[0] in sys.argv[1:]]

envs, refs, eh = {}, {}, {}
rows = []
for conf, age, v in CAS:
    M31.RETRAITE.clear(); M31.RETRAITE.update(M31.RETRAITE_DEFAUT); M31.RETRAITE.update(VARIANTES[v])
    if conf not in envs:
        envs[conf] = G.Environnement.charger(conf, "part_constante")
        reg = G.regime("R2", monetaire="bce") if conf.startswith("p5x") else G.regime("R2")
        refs[conf] = (reg, G.simuler(envs[conf], reg))
    env = envs[conf]
    env.R["exogenes"].va_seniors = (M31.RETRAITE["va_seniors"] if conf not in ("p4", "p5abs") else None)
    hk = "p4" if conf == "p4" else "p5_beta044"
    if hk not in eh:
        eh[hk] = G.Environnement.charger(hk, "historique")
    env.activer()
    tr = P.traduire({"age_legal": int(age)}, eh[hk], f"age{age}_{v}", microsimulation="reprise", statique=None,
                    debuts={"age_legal": 2028})
    env.activer()
    reg, ref = refs[conf]; b = ref["trajectoire"]
    a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
    for t in (2030, 2033, 2038, 2046):
        rows.append(dict(conf=conf, age=age, variante=v, annee=t, h=t - 2027,
                         pib_pct=100 * np.log(a.pib[t] / b.pib[t]), emploi_k=a.emploi[t] - b.emploi[t],
                         actifs_k=float(a.population_active[t] - b.population_active[t]) if "population_active" in a else np.nan,
                         chomage_pt=a.chomage[t] - b.chomage[t], solde_pt=a.solde_pib[t] - b.solde_pib[t],
                         solde_primaire_pt=a.solde_primaire_pib[t] - b.solde_primaire_pib[t] if "solde_primaire_pib" in a else np.nan,
                         dette_pt=a.dette_pib[t] - b.dette_pib[t],
                         pensions_Md=float(a.fp_pensions_ajust[t] - b.fp_pensions_ajust[t]) / 1e3 if "fp_pensions_ajust" in a else np.nan,
                         are_Md=float(a.fp_are[t] - b.fp_are[t]) / 1e3 if "fp_are" in a else np.nan,
                         cotis_Md=float(a.cotisations[t] - b.cotisations[t]) / 1e3 if "cotisations" in a else np.nan))
    print(conf, age, v, "fait", flush=True)
    d = pd.DataFrame(rows)
    out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
    d.to_csv(out / ("v204_calibration_retraite" + ("_" + "_".join(sys.argv[1:]) if len(sys.argv) > 1 else "") + ".csv"), index=False)
M31.RETRAITE.clear(); M31.RETRAITE.update(M31.RETRAITE_DEFAUT)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(d[d.h.isin([6, 11, 19])].round(2).to_string())
