"""A1 (audit 32) — décomposition des causes de MAC-03 (absorption des chocs d'actifs) et MAC-04 (cotisations).
Chocs : (P) population active −500 000 dès 2028 ; (C) cotisations employeurs −16 Md€ dès 2028.
Variantes (sans recalibration) :
  central ; sansZ (supplément de fermeture Z gelé sur sa trajectoire de référence : ni rappel ρ ni anticipation θ ne
  réagissent au choc ; la référence est inchangée) ; phillips×5 ; sansZ+phillips×5 ; (C seulement) u* déplacé de −Δcoin/β (β = 0,018,
  Mésange 2017), effet attendu d'une courbe WS à coin unitaire."""
import json, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P

G.JEUX_PARAMETRES["phillips_x5"] = {"phillips": 5.0}
PA_SEUL = "--pa" in sys.argv
env = G.Environnement.charger("p4", "part_constante")
env_h = None if PA_SEUL else G.Environnement.charger("p4", "historique")
BETA = 0.018

def avec_gel(prog, zref):
    def ap(mod, ex):
        prog.appliquer(mod, ex)
        ex.gel = {**(ex.gel or {}), "Z": zref}
    return G.Programme(prog.nom + "_gelZ", ap)

def prog_pa(mod, ex):
    pa = ex.population_active.copy()
    for t in pa.index:
        pa[t] += -500.0 if t >= 2028 else 0.0
    ex.population_active = pa

tr_c = None if PA_SEUL else P.traduire({"cotisations_employeurs": -16.0}, env_h, "cot16", microsimulation="reprise", statique=None, debuts={"cotisations_employeurs": 2028})
pc = None if PA_SEUL else P.programme(tr_c)
d1 = float(env.mod.men.d1[2025])
dcoin = np.log1p(-16e3 / d1)
def prog_c_ustar(mod, ex):
    pc.appliquer(mod, ex)
    ex.chomage_structurel = pd.Series({a: u + (100 * dcoin / (100 * BETA) if a >= 2028 else 0.0) for a, u in ex.chomage_structurel.items()})

VAR = {"central": (False, "central"), "sansZ": (True, "central"), "phillips_x5": (False, "phillips_x5"),
       "sansZ_phillips_x5": (True, "phillips_x5")}
rows = []
for vnom, (gelz, par) in VAR.items():
    reg = G.regime("R2", parametres=par)
    ref = G.simuler(env, reg)
    zref = ref["trajectoire"].supplement_demande_fermeture.to_dict()
    progs = {"PA_-500k": G.Programme("pa", prog_pa)}
    if not PA_SEUL:
        progs.update({"cot_-16Md": pc, "cot_-16Md_ustar_WS": G.Programme("cu", prog_c_ustar)})
    for pnom, prog in progs.items():
        if gelz:
            prog = avec_gel(prog, zref)
        e = G.evaluer(env, reg, prog, ref=ref)
        a, b = e["variante"]["trajectoire"], ref["trajectoire"]
        for h in (1, 2, 5, 10, 15, 19):
            t = 2027 + h
            rows.append(dict(variante=vnom, choc=pnom, horizon=h, pib_pct=100 * np.log(a.pib[t] / b.pib[t]),
                             emploi_k=a.emploi[t] - b.emploi[t], chomage_pt=a.chomage[t] - b.chomage[t],
                             prix_pct=100 * np.log(a.pc[t] / b.pc[t]), salaire_reel_pct=100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
                             Z_pct_pib=100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / float(b.pib_nominal[t])))
        print(vnom, pnom, flush=True)
d = pd.DataFrame(rows)
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
d.to_csv(out / ("a1_pa.csv" if PA_SEUL else "a1_decomposition.csv"), index=False)
d["absorption_PA"] = np.where(d.choc == "PA_-500k", d.emploi_k / -500 / 0.93, np.nan)
print(d.round(3).to_string(index=False))
