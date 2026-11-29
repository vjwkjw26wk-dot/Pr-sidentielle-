"""V2-01 — rôle de Z : peut-on fermer le modèle par des contraintes d'offre explicites ?
Chocs : population active −1 % (dès 2028) et cotisations employeurs −16 Md€. Configuration p5, R2 figé.
Fermetures comparées (paramètres modifiés pour la référence ET la variante du même cas) :
  Z      : p5 central (supplément Z en écart à la référence, ρ = 0,10)
  0      : sans Z, canaux estimés seulement
  0+com  : sans Z, élasticités-prix du commerce relevées (exportations −1,0 ; importations 0,6 à long terme) [sensibilité]
  0+cap  : sans Z, canaux de capacité : TUC sur les prix industriels (v0.9), effet des tensions sur les importations
           (μ = 1), pente des prix sur l'écart de production ×2 [sensibilité]
  0+tout : les deux, plus la règle de la BCE et la prime souveraine
Sortie : resultats/v201_fermetures.csv"""
import copy, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m30_population_active as M30, m8_modele as M8

env0 = G.Environnement.charger("p5", "part_constante")
eh = G.Environnement.charger("p5_beta044", "historique")
trc = P.traduire({"cotisations_employeurs": -16.0}, eh, "cot16_v201", microsimulation="reprise", statique=None,
                 debuts={"cotisations_employeurs": 2028})


def prog_pa(mod, ex):
    M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in ex.population_active.index})


def cas(nom):
    env = copy.copy(env0); env.R = copy.deepcopy(env0.R); env.spec = dict(env0.spec)
    ex = env.R["exogenes"]
    com = nom in ("0+com", "0+tout", "0+tout_sansTUC"); cap = nom in ("0+cap", "0+tout", "0+tout_sansTUC")
    if nom != "Z":
        ex.fermeture_ecart = 0.0
    if cap:
        if nom != "0+tout_sansTUC":
            env.spec["tension_prix"] = "v09"
        ex.mu_import = 1.0
        ex.kappa_prix = 2 * M8.KAPPA_PRIX
    if com:
        pe = env0.mod.eq["exportations"].res.params.copy(); pe["dlprel"] = -1.0
        pm = env0.mod.eq["importations"].res.params.copy(); pm["lprel_1"] = -0.6 * -pm["lm_1"]
        ex.parametres_alternatifs = {"debut": 2026, "params": {"exportations": pe, "importations": pm}}
    return env, com, nom in ("0+tout", "0+tout_sansTUC")


rows = []
NOMS = sys.argv[1:] or ["Z", "0", "0+com", "0+cap", "0+tout", "0+tout_sansTUC"]
for nom in NOMS:
    env, com, bce = cas(nom)
    reg = G.regime("R2", monetaire="bce") if bce else G.regime("R2")
    ref = G.simuler(env, reg); b = ref["trajectoire"]
    for pn, prog in (("PA_-1pct", G.Programme("pa", prog_pa)), ("cot_-16Md", P.programme(trc))):
        a = G.evaluer(env, reg, prog, ref=ref)["variante"]["trajectoire"]
        for h in (1, 5, 10, 19):
            t = 2027 + h
            pib = 100 * np.log(a.pib[t] / b.pib[t])
            pa_k = 0.01 * float(env.R["exogenes"].population_active[t])
            rows.append(dict(fermeture=nom, choc=pn, h=h, pib_pct=pib,
                             pib_norm=(-pib if pn == "PA_-1pct" else pib / (16e3 / float(b.pib_nominal[2025]) * 100)),
                             emploi_k=a.emploi[t] - b.emploi[t], chomage_pt=a.chomage[t] - b.chomage[t],
                             absorption=((a.emploi[t] - b.emploi[t]) / (-pa_k * (1 - b.chomage[t] / 100)) if pn == "PA_-1pct" else np.nan),
                             prix_pct=100 * np.log(a.pc[t] / b.pc[t]), salaire_reel_pct=100 * np.log(a.salaire[t] / a.pc[t] * b.pc[t] / b.salaire[t]),
                             conso_pct=100 * np.log(a.consommation[t] / b.consommation[t]) if "consommation" in a else np.nan,
                             solde_ext_pt=(100 * ((a.exportations[t] - a.importations[t]) - (b.exportations[t] - b.importations[t])) / b.pib[t]) if "exportations" in a else np.nan,
                             Z_pt=100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t]))
    print(nom, flush=True)
d = pd.DataFrame(rows)
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
f = out / "v201_fermetures.csv"
if f.exists() and sys.argv[1:]:
    d = pd.concat([pd.read_csv(f)[lambda x: ~x.fermeture.isin(NOMS)], d])
d.to_csv(f, index=False)
pd.set_option("display.width", 250)
print(d.round(2).to_string(index=False))
