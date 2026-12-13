"""L6-02 — audit de la hausse de l'IR des hauts revenus : rôle du module financier M42 (consommation : patrimoine, taux)
et de la correction de propension (M14). Configuration pG1, R0."""
import sys, pathlib, pickle, copy
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m46_evaluation as E46, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
TR = pickle.load(open(OUT / "l601_traductions.pkl", "rb"))
env = G.Environnement.charger("pG1", "part_constante"); reg = G.regime_central("R0", "centrale")
print("mécanismes :", M8.SPEC["mecanismes"])
rows = []
def run(nom, k, sans=(), conso0=False):
    sauv = M8.SPEC["mecanismes"]
    M8.SPEC["mecanismes"] = tuple(m for m in sauv if m not in sans)
    try:
        b = G.simuler(env, reg)["trajectoire"]
        tr = copy.deepcopy(TR[k]["trad"])
        if conso0 and tr["mesure_menages"]:
            tr["mesure_menages"]["conso"] = 0.0
        a = G.simuler(env, reg, P.programme(tr), ref_traj=b)["trajectoire"]
    finally:
        M8.SPEC["mecanismes"] = sauv
    ev = E46.evaluer(a, b); v = ev["va"][("central", 2046)]
    for t in (2028, 2030, 2036):
        rows.append({"test": nom, "mesure": k[:3], "annee": t, "d_rdb_M": a.rdb[t] - b.rdb[t], "d_c_%": 100 * np.log(a.c[t] / b.c[t]),
                     "d_epargne_M": a.epargne_menages[t] - b.epargne_menages[t], "d_PIB_%": 100 * np.log(a.pib[t] / b.pib[t]),
                     "d_impots_M": a.fp_impots_menages[t] - b.fp_impots_menages[t],
                     "cout_VA_Md": v["cout_net_VA_M€"] / 1e3, "cap_VA_Md": v["cap_VA_M€"] / 1e3})
for k in ("M13_IR_tranche_sup_+5pts", "M19_ISF_0,5%"):
    run("central", k)
    for m in M8.SPEC["mecanismes"]:
        run(f"sans_{m}", k, sans=(m,))
    run("sans_correction_pmc", k, conso0=True)
D = pd.DataFrame(rows); D.to_csv(OUT / "l606_audit_ir.csv", index=False)
pd.set_option("display.width", 220)
print(D[D.annee == 2030].round(2).to_string())
