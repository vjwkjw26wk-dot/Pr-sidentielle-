"""L1-06 — Écart de trajectoire de dette avec la Commission européenne (Debt Sustainability Monitor 2025, fiche France).

Comparaison de la référence « politique inchangée » du modèle (R0 : pas de règle budgétaire, configurations p5 et p6
avec régime de taux du lot 1) au scénario central de la Commission (solde primaire structurel figé à son niveau 2026,
coût du vieillissement ajouté). Décomposition de l'écart de dette 2036 par la récurrence
  d_t = d_{t−1} (1 + i_t) / ((1 + g_t)(1 + π_t)) − sp_t + sfa_t,
en remplaçant une à une les composantes de la Commission par celles du modèle (moyenne des ordres de remplacement,
décomposition de Shapley à 5 facteurs : taux apparent, croissance réelle, inflation, solde primaire, flux de créances).
Données Commission : IP 332 (février 2026), fiche France, tableaux p. 167-168 [D, saisis à la main].
"""
import itertools, json, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R / "tests")]
import numpy as np, pandas as pd
import m23_regimes as G

OUT = pathlib.Path(__file__).parent / "resultats"
ANS = list(range(2026, 2037))
CE = pd.DataFrame({
    "dette": [113.2, 116.3, 118.1, 120.0, 122.2, 124.2, 126.5, 129.1, 131.7, 134.5, 137.6, 140.8, 144.0],
    "solde_primaire": [-3.7, -3.2, -2.3, -2.4, -2.5, -2.1, -2.1, -2.1, -2.1, -2.1, -2.2, -2.2, -2.2],
    "interets": [2.1, 2.3, 2.5, 2.8, 3.0, 3.3, 3.5, 3.8, 4.1, 4.4, 4.7, 5.0, 5.3],
    "taux_apparent": [1.9, 2.1, 2.2, 2.4, 2.6, 2.8, 2.9, 3.1, 3.3, 3.4, 3.6, 3.7, 3.9],
    "croissance": [1.2, 0.7, 0.9, 1.0, 0.9, 0.9, 0.7, 0.6, 0.7, 0.7, 0.7, 0.6, 0.8],
    "croissance_potentielle": [1.3, 1.2, 1.1, 1.0, 0.8, 0.7, 0.6, 0.6, 0.7, 0.7, 0.7, 0.6, 0.8],
    "inflation": [2.1, 1.5, 1.7, 1.8, 1.9, 1.9, 2.0, 2.1, 2.1, 2.2, 2.2, 2.3, 2.3],
    "sfa": [1.1, 0.0, -0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]}, index=range(2024, 2037))
FACT = ("taux_apparent", "croissance", "inflation", "solde_primaire", "sfa")


def modele(conf, reg):
    b = G.simuler(G.Environnement.charger(conf, "part_constante"), reg)["trajectoire"]
    d = pd.DataFrame(index=range(2024, 2037))
    d["dette"] = [float(b.dette_pib[t]) for t in d.index]
    d["solde_primaire"] = [float(b.solde_primaire_pib[t]) for t in d.index]
    d["interets"] = [float(100 * b.interets[t] / b.pib_nominal[t]) for t in d.index]
    d["taux_apparent"] = [float(b.taux_apparent[t]) for t in d.index]
    d["croissance"] = [float(100 * (b.pib[t] / b.pib[t - 1] - 1)) for t in d.index]
    d["croissance_potentielle"] = [float(100 * (b.pib_potentiel[t] / b.pib_potentiel[t - 1] - 1)) for t in d.index]
    d["inflation"] = [float(100 * ((b.pib_nominal[t] / b.pib[t]) / (b.pib_nominal[t - 1] / b.pib[t - 1]) - 1)) for t in d.index]
    # flux de créances implicite (résidu de la récurrence)
    sfa = []
    for t in d.index:
        if t - 1 not in b.index:
            sfa.append(0.0); continue
        dp = float(b.dette_pib[t - 1]); i = d.taux_apparent[t] / 100; g = d.croissance[t] / 100; pi = d.inflation[t] / 100
        sfa.append(d.dette[t] - (dp * (1 + i) / ((1 + g) * (1 + pi)) - d.solde_primaire[t]))
    d["sfa"] = sfa
    return d


def recurrence(base, comp, d0):
    d = d0
    for t in ANS:
        x = {f: (comp[f] if f in comp else base)[f][t] for f in FACT}
        d = d * (1 + x["taux_apparent"] / 100) / ((1 + x["croissance"] / 100) * (1 + x["inflation"] / 100)) - x["solde_primaire"] + x["sfa"]
    return d


def shapley(m, d0):
    v = lambda S: recurrence(CE, {f: m for f in S}, d0)  # noqa: E731
    phi = {}
    n = len(FACT)
    for f in FACT:
        tot = 0.0
        autres = [x for x in FACT if x != f]
        for k in range(n):
            for S in itertools.combinations(autres, k):
                w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
                tot += w * (v(set(S) | {f}) - v(set(S)))
        phi[f] = tot
    return phi


def main():
    mondes = {"p5_R0_taux_exogenes": modele("p5", G.regime("R0")), "p6_R0_lot1": modele("p6", G.regime_lot1("R0")), "p7_R0_lot1_vieillissement": modele("p7", G.regime_lot1("R0"))}
    out = {"commission": CE.to_dict(), "mondes": {}}
    L = ["# L1-06 — Dette de référence : modèle (politique inchangée, R0) et Commission (DSM 2025)", ""]
    for nom, m in mondes.items():
        d0 = CE.dette[2025]
        phi = shapley(m, d0)
        rec_ce = recurrence(CE, {}, d0)
        out["mondes"][nom] = {"trajectoire": m.to_dict(), "decomposition_2036": phi, "dette_2036_modele": float(m.dette[2036]),
                              "dette_2036_commission": float(CE.dette[2036]), "controle_recurrence_commission": float(rec_ce),
                              "ecart_dette_2025": float(m.dette[2025] - CE.dette[2025])}
        L += [f"## {nom}", "", "| Année | Dette (modèle / CE) | Solde primaire | Taux apparent | Croissance réelle | Croissance potentielle | Inflation (déflateur ; CE : taux d'inflation) |", "|---|---|---|---|---|---|---|"]
        for t in (2026, 2028, 2031, 2034, 2036):
            L.append(f"| {t} | {m.dette[t]:.1f} / {CE.dette[t]:.1f} | {m.solde_primaire[t]:.2f} / {CE.solde_primaire[t]:.1f} | {m.taux_apparent[t]:.2f} / {CE.taux_apparent[t]:.1f} | {m.croissance[t]:.2f} / {CE.croissance[t]:.1f} | {m.croissance_potentielle[t]:.2f} / {CE.croissance_potentielle[t]:.1f} | {m.inflation[t]:.2f} / {CE.inflation[t]:.1f} |")
        L += ["", f"Écart de dette 2036 (récurrence partant de 116,3 % en 2025) : {sum(phi.values()):+.1f} points, dont : " +
              "; ".join(f"{k} {v:+.1f}" for k, v in phi.items()) +
              f". Contrôle : la récurrence avec les composantes de la Commission redonne {rec_ce:.1f} % (publié : 144,0 %).", ""]
    (OUT / "l106_ecart_commission.json").write_text(json.dumps(out, indent=1, default=float))
    (OUT / "l106.md").write_text("\n".join(L)); print("\n".join(L))


if __name__ == "__main__":
    main()
