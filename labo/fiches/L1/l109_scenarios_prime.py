"""L1-09 (10 déc. 2026) — stabilité des résultats et des comparaisons de programmes selon le scénario de prime souveraine
(arbitrage de Jean : centrale 1 pb/pt, haute 2,7 pb/pt, sans prime ; contrôles : spécification mixte, historique 3,1).
Configuration p10. Référence R0 (sans règle) et R2 ; programmes (traductions v4.0) sous R2, effort de la référence
imposé, écarts à la référence du même scénario. Sorties : resultats/l109_scenarios_prime.csv et .md"""
import pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1")]
import pandas as pd
import m23_regimes as G, m25_programmes as P
from v802_sensibilites import traductions, CAND
from l104_programmes_dette import indic

OUT = pathlib.Path(__file__).parent / "resultats"
SCEN = ["aucune", "centrale", "haute", "centrale_solde_hc", "historique"]
T0 = time.time()


def main():
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    trads = traductions(env5, env5h)
    env = G.Environnement.charger("p10", "part_constante")
    ref_rows, rows = [], []
    for sc in SCEN:
        for code in ("R0", "R2"):
            r = G.simuler(env, G.regime_central(code, sc))
            b = r["trajectoire"]
            ref_rows.append({"scenario": sc, "regime": code, **{f"dette_{t}": float(b.dette_pib[t]) for t in (2031, 2036, 2046)},
                             **{f"oat_{t}": float(b.get("mon_oat", pd.Series(dtype=float)).get(t, float("nan"))) for t in (2036, 2046)},
                             **{f"taux_apparent_{t}": float(b.taux_apparent[t]) for t in (2036, 2046)},
                             **{f"interets_pib_{t}": float(100 * b.interets[t] / b.pib_nominal[t]) for t in (2036, 2046)},
                             "effort_2046": float(r["effort"].get(2046, 0.0))})
            if code != "R2":
                continue
            for c in CAND:
                a = G.simuler(env, G.regime_central("R2", sc), P.programme(trads[c][0]), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
                for t in (2031, 2036, 2046):
                    rows.append({"scenario": sc, "programme": c, "annee": t, **indic(a, b, t)})
        print(f"[{time.time() - T0:5.0f} s] {sc}", flush=True)
    ref, df = pd.DataFrame(ref_rows), pd.DataFrame(rows)
    ref.to_csv(OUT / "l109_reference.csv", index=False); df.to_csv(OUT / "l109_programmes.csv", index=False)
    L = ["# L1-09 — Scénarios de prime souveraine (p10)", "", "## Référence", "",
         "| Scénario | Règle | Dette 2031 | 2036 | 2046 | OAT 2036 | 2046 | Taux apparent 2036 | 2046 | Intérêts % PIB 2036 | 2046 | Effort 2046 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, x in ref.iterrows():
        L.append(f"| {x.scenario} | {x.regime} | {x.dette_2031:.1f} | {x.dette_2036:.1f} | {x.dette_2046:.1f} | {x.oat_2036:.2f} | {x.oat_2046:.2f} | "
                 f"{x.taux_apparent_2036:.2f} | {x.taux_apparent_2046:.2f} | {x.interets_pib_2036:.2f} | {x.interets_pib_2046:.2f} | {x.effort_2046:.1f} |")
    for t in (2036, 2046):
        L += ["", f"## Programmes, R2 (effort de la référence imposé), {t}", "",
              "| Programme | Scénario | PIB % | Emploi (k) | RDB réel % | Dette pt | OAT pt | Intérêts pt PIB |", "|---|---|---|---|---|---|---|---|"]
        for _, x in df[df.annee == t].sort_values(["programme", "scenario"]).iterrows():
            L.append(f"| {x.programme} | {x.scenario} | {x.PIB_pct:+.2f} | {x.emploi_k:+.0f} | {x.rdb_reel_pct:+.2f} | {x.dette_pt:+.1f} | {x.oat_pt:+.2f} | {x.interets_pt:+.2f} |")
        L += ["", "Classements (dette, du plus favorable au moins favorable) :", ""]
        for sc in SCEN:
            d = df[(df.annee == t) & (df.scenario == sc)].sort_values("dette_pt")
            L.append(f"- {sc} : " + " < ".join(f"{p} ({v:+.1f})" for p, v in zip(d.programme, d.dette_pt)))
    (OUT / "l109_scenarios_prime.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
