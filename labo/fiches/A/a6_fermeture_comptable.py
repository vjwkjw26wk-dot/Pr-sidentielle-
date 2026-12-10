"""Lot 2 (10 déc. 2026, audit global) — fermeture comptable (p11) contre fermeture hors comptes (p10) et par l extérieur (p12).
Choc de productivité de niveau +1 % et programmes (R2 centrale, effort de la référence imposé) : écarts à la référence
du même monde, et résidu de bouclage des capacités de financement (ménages + sociétés + APU − solde extérieur, % du PIB)
en écart à la référence : il doit être nul si la demande de la fermeture a une contrepartie."""
import pathlib, sys, json
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
from v802_sensibilites import traductions, CAND
from l104_programmes_dette import indic

OUT = pathlib.Path(__file__).parent / "resultats"
env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
trads = traductions(env5, env5h)


def residu(a):
    return 100 * (a.capacite_menages + a.capacite_s11 + a.solde - a.solde_exterieur) / a.pib_nominal


def prod(mod, ex):
    ex.productivite = pd.Series({t: (0.01 if t == 2027 else 0.0) for t in range(2023, 2048)})


rows = []
for conf in ("p10", "p11", "p12"):
    env = G.Environnement.charger(conf, "part_constante")
    reg = G.regime_central("R2", "centrale"); r = G.simuler(env, reg); b = r["trajectoire"]
    progs = {c: P.programme(trads[c][0]) for c in CAND}
    progs["productivite_+1%"] = G.Programme("prod", prod, "prod")
    for c, pg in progs.items():
        a = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in (2031, 2036, 2046):
            x = indic(a, b, t)
            x.update(conf=conf, programme=c, annee=t, chomage_pt=float(a.chomage[t] - b.chomage[t]),
                     taux_epargne_pt=float(a.taux_epargne[t] - b.taux_epargne[t]),
                     zdev_pib=float(100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]),
                     residu_bouclage_pt=float(residu(a)[t] - residu(b)[t]),
                     capital_pct=float(100 * np.log(a.capital_marchand[t] / b.capital_marchand[t])),
                     solde_ext_pt=float(100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t])))
            rows.append(x)
    print(conf, "fait", flush=True)
df = pd.DataFrame(rows); df.to_csv(OUT / "a6_fermeture_comptable.csv", index=False)
cols = ["PIB_pct", "emploi_k", "chomage_pt", "rdb_reel_pct", "taux_epargne_pt", "capital_pct", "solde_ext_pt", "dette_pt", "zdev_pib", "residu_bouclage_pt"]
L = ["# A6 — Fermeture comptable (p11) contre fermeture hors comptes (p10) et par l extérieur (p12), R2 centrale", ""]
for t in (2036, 2046):
    L += [f"## {t}", "", "| Programme | Config | " + " | ".join(cols) + " |", "|---|---|" + "---|" * len(cols)]
    for _, x in df[df.annee == t].sort_values(["programme", "conf"]).iterrows():
        L.append(f"| {x.programme} | {x.conf} | " + " | ".join(f"{x[c]:+.2f}" if abs(x[c]) < 100 else f"{x[c]:+.0f}" for c in cols) + " |")
    L.append("")
(OUT / "a6_fermeture_comptable.md").write_text("\n".join(L)); print("\n".join(L))
