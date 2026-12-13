"""L6-05 — immigration de travail (M47) : bénéfices pour l'ensemble des résidents (immigrés compris) et pour la
population résidente initiale ; MVPF dans les deux périmètres. Configuration et régime : argv (défaut pG2, R0)."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import pandas as pd
import m23_regimes as G, m46_evaluation as E46, m47_competences as M47
OUT = pathlib.Path(__file__).parent / "resultats"
conf = sys.argv[1] if len(sys.argv) > 1 else "pG2"
env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R0", "centrale")
b = G.simuler(env, reg)["trajectoire"]
rows = []
for nom, lv in {"immigration_+50k": {"immigration": 50}, "immigration_ciblee_+50k": {"immigration": 50, "immigration_ciblee": True}}.items():
    det = {}
    def ap(mod, ex, lv=lv):
        det["c"] = M47.appliquer(ex, mod, lv)
    a = G.simuler(env, reg, G.Programme(nom, ap, nom), ref_traj=b)["trajectoire"]
    ev = E46.evaluer(a, b); C = E46.CONVENTIONS
    excl = M47.cap_residents_initiaux(a, b, det["c"])
    for h in C["horizons"]:
        v = ev["va"][("central", h)]
        ex_va = E46.valeur_actuelle(excl, C["taux"], C["debut"], h)
        cap_init = v["cap_VA_M€"] - ex_va
        rows.append({"levier": nom, "horizon": h, "cout_VA_Md": v["cout_net_VA_M€"] / 1e3,
                     "cap_ensemble_VA_Md": v["cap_VA_M€"] / 1e3, "cap_residents_initiaux_VA_Md": cap_init / 1e3,
                     "revenu_et_services_entrants_VA_Md": ex_va / 1e3,
                     "mvpf_ensemble": E46.mvpf(v["cap_VA_M€"], v["cout_net_VA_M€"])["mvpf"],
                     "mvpf_residents_initiaux": E46.mvpf(cap_init, v["cout_net_VA_M€"])["mvpf"],
                     "lecture_initiaux": E46.mvpf(cap_init, v["cout_net_VA_M€"])["type"],
                     **{k: ev["effets"][h][k] for k in ("emploi_k", "PIB_%", "salaire_reel_%", "dette_pt", "chomage_pt")}})
D = pd.DataFrame(rows); D.to_csv(OUT / f"l307_immigration_cap_{conf}.csv", index=False)
print(D.round(2).to_string())
