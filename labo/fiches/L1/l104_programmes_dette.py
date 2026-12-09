"""L1-04 — Programmes 2027 (traductions v4.0) quand la dette coûte : comparaison des régimes de taux.

Mondes : A p5, R2 figé, taux exogènes (lecture v4.0) ; B p6, R2 figé, regime_lot1 (BCE + prime non linéaire) ;
C B + Fisher (contrôle) ; D p6, règle d'or D active (l'effort réagit au programme), regime_lot1.
Écarts à la référence du même monde, 2031 / 2036 / 2046. Traductions : v802 (traductions_p5.pkl, v4.0 reconstruite).
Sortie : resultats/l104_programmes.csv et .md
"""
import pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
from v802_sensibilites import traductions, CAND

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
T0 = time.time()
HOR = (2031, 2036, 2046)


def indic(a, b, t):
    lg = lambda x, y: float(100 * np.log(x / y))  # noqa: E731
    pc26 = float(b.pc[2026])
    return {"PIB_pct": lg(a.pib[t], b.pib[t]), "emploi_k": float(a.emploi[t] - b.emploi[t]), "prix_pct": lg(a.pc[t], b.pc[t]),
            "rdb_reel_pct": lg(a.rdb[t] / a.pc[t], b.rdb[t] / b.pc[t]), "dette_pt": float(a.dette_pib[t] - b.dette_pib[t]),
            "dette_Md2026": float((a.dette[t] / (a.pc[t] / pc26) - b.dette[t] / (b.pc[t] / pc26)) / 1e3),
            "oat_pt": float(a.get("mon_oat", pd.Series(dtype=float)).get(t, np.nan) - b.get("mon_oat", pd.Series(dtype=float)).get(t, np.nan)),
            "interets_pt": float(100 * (a.interets[t] / a.pib_nominal[t] - b.interets[t] / b.pib_nominal[t]))}


def main():
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    trads = traductions(env5, env5h)
    env6 = G.Environnement.charger("p6", "part_constante")
    rows = []
    mondes = [("A p5 taux exogènes", env5, G.regime("R2"), "figee"),
              ("B p6 lot 1", env6, G.regime_lot1("R2"), "figee"),
              ("C p6 lot 1 Fisher", env6, G.regime_lot1("R2", fisher=True), "figee")]
    for nom, env, reg, mode in mondes:
        ref = G.simuler(env, reg); b = ref["trajectoire"]
        for c in CAND:
            a = G.simuler(env, reg, P.programme(trads[c][0]), effort_impose=ref["effort"], ref_traj=b)["trajectoire"]
            for t in HOR:
                rows.append({"monde": nom, "programme": c, "annee": t, **indic(a, b, t)})
        print(f"[{time.time() - T0:5.0f} s] {nom}", flush=True)
        pd.DataFrame(rows).to_csv(OUT / "l104_programmes.csv", index=False)
    # D : règle d'or D active, regime_lot1 ; référence = même règle sans programme
    b0 = G.simuler(env6, G.regime_lot1("R0"))["trajectoire"]
    rec = {int(t): float(100 * b0.recettes[t] / b0.pib_nominal[t]) for t in b0.index}
    regd = G.regime("RD", monetaire={"type": "bce", "prime": "seuil_estime"}, d_recettes_ref=rec)
    refd = G.simuler(env6, regd); bd = refd["trajectoire"]
    for c in CAND:
        a = G.simuler(env6, regd, P.programme(trads[c][0]), ref_traj=bd)
        for t in HOR:
            rows.append({"monde": "D p6 lot 1, règle d'or D active", "programme": c, "annee": t, **indic(a["trajectoire"], bd, t),
                         "effort_supplementaire_pt": float(a["effort"].get(t, 0.0) - refd["effort"].get(t, 0.0))})
    print(f"[{time.time() - T0:5.0f} s] D", flush=True)
    df = pd.DataFrame(rows); df.to_csv(OUT / "l104_programmes.csv", index=False)
    L = ["# L1-04 — Programmes 2027 et coût de la dette (écarts à la référence du même monde)", ""]
    for t in HOR:
        L += [f"## {t}", "", "| Monde | Programme | PIB % | Emploi (milliers) | Prix % | RDB réel % | Dette pt PIB | Dette Md€ 2026 | OAT pt | Intérêts pt PIB | Effort suppl. pt |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in df[df.annee == t].iterrows():
            eff = r.get("effort_supplementaire_pt", np.nan)
            L.append(f"| {r.monde} | {r.programme} | {r.PIB_pct:+.2f} | {r.emploi_k:+.0f} | {r.prix_pct:+.2f} | {r.rdb_reel_pct:+.2f} | {r.dette_pt:+.1f} | {r.dette_Md2026:+.0f} | {r.oat_pt:+.2f} | {r.interets_pt:+.2f} | {'' if pd.isna(eff) else f'{eff:+.2f}'} |")
        L.append("")
    (OUT / "l104_programmes.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
