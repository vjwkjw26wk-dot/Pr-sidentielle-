"""Refonte v2 — robustesse des réponses de la configuration p5 : chocs cotisations (−16 Md€) et population active (−1 %)
sous les régimes de M23 (BCE et prime souveraine, fermeture lente / rapide, sans règle budgétaire) et avec la pente v1.2
de la courbe de salaire (p5_beta044). Sortie : resultats/robustesse_p5.csv."""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m30_population_active as M30

env_h = G.Environnement.charger("p5_beta044", "historique")      # traduction (écarts d'exogènes, indépendants de β)
tr = P.traduire({"cotisations_employeurs": -16.0}, env_h, "cot16_rob", microsimulation="reprise", statique=None,
                debuts={"cotisations_employeurs": 2028})


def prog_pa(mod, ex):
    M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})


CAS = {"p5 central (R2)": ("p5", dict(code="R2")), "p5, BCE et prime": ("p5", dict(code="R2", monetaire="bce")),
       "p5, fermeture lente": ("p5", dict(code="R2", parametres="fermeture_lente")),
       "p5, fermeture rapide": ("p5", dict(code="R2", parametres="fermeture_rapide")),
       "p5, sans règle (R0)": ("p5", dict(code="R0")), "p5_beta044 (pente v1.2)": ("p5_beta044", dict(code="R2"))}
rows = []
envs = {}
for nom, (conf, kw) in CAS.items():
    env = envs.setdefault(conf, G.Environnement.charger(conf, "part_constante"))
    reg = G.regime(**kw)
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    for pn, prog in (("cotisations_-16Md", P.programme(tr)), ("population_active_-1pct", G.Programme("pa", prog_pa))):
        a = G.evaluer(env, reg, prog, ref=ref)["variante"]["trajectoire"]
        for h in (1, 5, 10, 19):
            t = 2027 + h
            rows.append(dict(cas=nom, choc=pn, horizon=h, pib_pct=100 * np.log(a.pib[t] / b.pib[t]), emploi_k=a.emploi[t] - b.emploi[t],
                             chomage_pt=a.chomage[t] - b.chomage[t], dette_pt=a.dette_pib[t] - b.dette_pib[t],
                             Z_pt=100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t]))
    print(nom, flush=True)
d = pd.DataFrame(rows)
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
d.to_csv(out / "robustesse_p5.csv", index=False)
print(d[d.horizon.isin([5, 19])].round(2).to_string(index=False))
