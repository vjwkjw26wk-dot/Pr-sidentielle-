"""Borne « absorption complète » (équilibre de long terme, capital ajusté, rendements constants) pour chaque scénario :
Δln PIB = Δln(emploi efficace) avec Δemploi = emplois m29 (chômage d'équilibre des nouveaux arrivants inclus) ;
Δln PIB/hab = Δln PIB − Δln population. Sert à isoler la part des résultats M8 due à l'absorption incomplète des
chocs d'offre de travail (lacune MAC-03 ; Mésange : chômage revenant à l'équilibre à long terme)."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd, m23_regimes as G, m29_migrations as M
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import scenarios as S
env = G.Environnement.charger("p4", "part_constante")
b = G.simuler(env, G.regime("R2"))["trajectoire"]
pop = M._population_reference()
d = pd.read_csv(pathlib.Path(__file__).parent / "resultats" / "scenarios.csv")
lt = []
for _, x in d.iterrows():
    sc = S.SCENARIOS[x.scenario]; r = M.resultats(sc, range(2026, 2048)); t = int(x.annee)
    eff_ref = float(b.emploi[t])
    de = float(r.emplois[t]) * float(r.efficacite[t])
    if sc.integration:   # gains d'emploi du stock (hors cohortes) : efficacité 0,8 [H]
        ig = sc.integration; n = M.ENTREES_2024 * sum(M.PARTS_MOTIF[m] for m in ig["motifs"]) * (t - ig["debut"] + 1) * 0.8
        de += n * 0.75 * ig["gain_emploi"] * 0.8
    p = 100 * np.log(1 + de / eff_ref)
    # solde : M8 compte (emploi M8 − emplois m29) emplois « en trop » (ou en moins) par rapport à l'absorption complète ;
    # chacun vaut ≈ 37 000 € de solde public (allocation chômage évitée + prélèvements sur la rémunération moyenne) [H]
    exces = float(x.emploi_k) - float(r.emplois[t]) - (de - float(r.emplois[t]) * float(r.efficacite[t])) / 0.8 * (1 if sc.integration else 0)
    corr = 100 * exces * 1e3 * 37_000 * float(b.pib_nominal[t] / b.pib_nominal[2024]) / 1e6 / float(b.pib_nominal[t])
    lt.append((p, p - 100 * np.log(1 + x.population_k / pop[t]), float(x.solde_pt) - corr))
d["pib_absorption_complete_pct"], d["pib_hab_absorption_complete_pct"], d["solde_absorption_complete_pt"] = zip(*lt)
d.to_csv(pathlib.Path(__file__).parent / "resultats" / "scenarios.csv", index=False)
print(d[["scenario", "annee", "pib_pct", "pib_absorption_complete_pct", "pib_hab_pct", "pib_hab_absorption_complete_pct", "solde_pt", "solde_absorption_complete_pt"]].assign(scenario=d.scenario.str[:34]).round(2).to_string(index=False))
