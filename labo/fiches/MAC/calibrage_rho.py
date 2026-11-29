"""Refonte v2 — calibrage de ρ (fermeture sur l'écart de chômage au chômage structurel endogène, configuration p5).
Cibles (labo/confrontation/cibles.yaml) : Mésange 2017, variante population active (PIB pour 1 % d'actifs : 0,04 / 0,23
/ 0,88 à 1 an, 5 ans, long terme) et variante cotisations employeurs (PIB pour 1 pt de PIB : 0,20 / 0,97 / 1,29 / 1,73 à
1, 5, 10 ans et long terme). Critère : somme des carrés des écarts relatifs, horizons 5 et 10-19 ans (le court terme
dépend surtout des équations de demande, pas de ρ). `--pa` : population active seulement (sans traduction)."""
import json, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m30_population_active as M30

PA_SEUL = "--pa" in sys.argv
CONF = sys.argv[sys.argv.index("--conf") + 1] if "--conf" in sys.argv else "p5"
# les traductions (écarts d'exogènes) ne dépendent pas de la pente de la courbe de salaire : p5_beta044 (même calibration
# que p4) peut servir d'environnement de traduction pour p5
TRAD = sys.argv[sys.argv.index("--trad") + 1] if "--trad" in sys.argv else CONF
env = G.Environnement.charger(CONF, "part_constante")
env_h = None if PA_SEUL else G.Environnement.charger(TRAD, "historique")
RHOS = [float(x) for x in (sys.argv[sys.argv.index("--rhos") + 1].split(",") if "--rhos" in sys.argv else ["0.10", "0.15", "0.20", "0.25"])]

def prog_pa(mod, ex):
    M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})

progs = {"PA_-1pct": G.Programme("pa", prog_pa)}
if not PA_SEUL:
    tr = P.traduire({"cotisations_employeurs": -16.0}, env_h, "cot16_p5", microsimulation="reprise", statique=None,
                    debuts={"cotisations_employeurs": 2028})
    progs["cot_-16Md"] = P.programme(tr)
rows = []
for rho in RHOS:
    # en p5, le jeu « fermeture_rho » est un rapport au 0,2 de la v1.2 appliqué à RHO_V2 : on le convertit pour que ρ soit
    # la vitesse effective de la fermeture des variantes (une première série de calculs l'avait omis : colonne rho_jeu)
    import m8_modele as M8
    G.JEUX_PARAMETRES[f"rho{rho}"] = {"fermeture_rho": rho * M8.RHO_DEFAUT / G.RHO_V2}
    reg = G.regime("R2", parametres=f"rho{rho}")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    for pn, prog in progs.items():
        a = G.evaluer(env, reg, prog, ref=ref)["variante"]["trajectoire"]
        for h in (1, 2, 3, 5, 10, 15, 19):
            t = 2027 + h
            pib = 100 * np.log(a.pib[t] / b.pib[t])
            norm = -pib if pn == "PA_-1pct" else pib / (16e3 / float(b.pib_nominal[2025]) * 100)
            rows.append(dict(rho=rho, choc=pn, h=h, pib_pct=pib, pib_normalise=norm, emploi_k=a.emploi[t] - b.emploi[t],
                             chomage_pt=a.chomage[t] - b.chomage[t], prix_pct=100 * np.log(a.pc[t] / b.pc[t]),
                             Z_pt=100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t]))
    print("rho", rho, flush=True)
d = pd.DataFrame(rows)
CIBLES = {"PA_-1pct": {1: 0.04, 5: 0.23, 19: 0.88}, "cot_-16Md": {1: 0.20, 5: 0.97, 10: 1.29, 19: 1.73}}
POIDS = {1: 0.5, 5: 1.0, 10: 1.0, 19: 1.0}
crit = {}
for rho, g in d.groupby("rho"):
    e = 0.0
    for c, cib in CIBLES.items():
        gg = g[g.choc == c].set_index("h")
        if gg.empty:
            continue
        e += sum(POIDS[h] * ((float(gg.pib_normalise[h]) - v) / v) ** 2 for h, v in cib.items())
    crit[rho] = e
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
d.to_csv(out / (f"calibrage_rho_{CONF}" + ("_pa" if PA_SEUL else "") + ".csv"), index=False)
print(d.round(3).to_string(index=False)); print("critère", crit)
