"""D3 — scénarios φ (part de l'emploi public qui modifie le chômage d'équilibre) et double traduction de Philippe (H11).
Philippe « alt » : les 50 Md€ d'aides supprimées ne sont pas des allègements de cotisations (H11 neutre : canal vide)."""
import sys, pathlib, pickle, copy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m27_corpus as C27
OUTD = pathlib.Path(__file__).parent / "resultats"
f = OUTD / "traduction_philippe_alt.pkl"
if f.exists():
    alt = pickle.load(open(f, "rb"))
else:
    import v301_dynamique as V
    C27.MESURES["H11"].canal = ()
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    alt = V.traduire_capture("philippe", env5, env5h); pickle.dump(alt, open(f, "wb"))
progs = programmes()
progs = {k: progs[k] for k in ("melenchon", "le_pen", "philippe", "conso_publique_+1ptPIB", "population_active_-1%")}
progs["philippe_alt"] = P.programme(alt[0])
rows = []
for conf in ("pC5", "pD3_25", "pD3_50", "pD2", "pD1_ecart"):
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    for pn, pg in progs.items():
        if conf == "pD1_ecart" and pn not in ("philippe", "philippe_alt"):
            continue
        a = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in (2036, 2046):
            x = indicateurs(a, b, t)
            rows.append({"conf": conf, "variante": pn, "annee": t, "PIB_%": x["PIB_%"], "chomage_pt": x["chomage_pt"], "dette_pt": x["dette_pt"],
                         "Zdev": x["Zdev_%PIB"], "emploi_public_k": float(a.emploi_non_marchand[t] - b.emploi_non_marchand[t]),
                         "emploi_marchand_k": float((a.emploi[t] - a.emploi_non_marchand[t]) - (b.emploi[t] - b.emploi_non_marchand[t]))})
    print(conf, "fait", flush=True)
df = pd.DataFrame(rows); df.to_csv(OUTD / "d3_scenarios.csv", index=False)
(OUTD / "d3_scenarios.md").write_text(df.set_index(["annee", "variante", "conf"]).sort_index().round(2).to_markdown())
