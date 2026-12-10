"""Chantier B — décomposition actualisée de l'écart de dette 2036 entre la référence du modèle (politique inchangée, R0,
regime_lot1) et la Commission (DSM 2025, fiche France), avant et après corrections (b_simuler.py).

Même méthode que L1-06 (labo/fiches/L1/l106_ecart_commission.py, dont les données de la Commission et la décomposition de
Shapley à 5 facteurs sont reprises) : récurrence d_t = d_{t−1}(1+i)/((1+g)(1+π)) − sp + sfa, départ 2025 de la Commission
(116,3 %). Ajoute :
  - la part du solde primaire due au niveau de 2026 (calé sur le solde du FMI d'octobre 2026) et celle due à sa dérive ;
  - la dérive 2026-2036 du solde primaire poste par poste (points de PIB) ;
  - le niveau de la charge d'intérêts 2023-2026 comparé aux données publiées (D41 consolidé, Eurostat gov_10a_main ;
    PLF 2027 pour 2026).
Entrées : resultats/traj_<conf>_<corrections>_R0.csv ; sorties : resultats/b_ecart_commission.md|json."""
import importlib.util, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import pandas as pd

spec = importlib.util.spec_from_file_location("l106", R / "labo/fiches/L1/l106_ecart_commission.py")
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
CE, FACT = L.CE, L.FACT
OUT = pathlib.Path(__file__).parent / "resultats"
# Charge d'intérêts publiée (D41 consolidé des APU, M€) [D] : Eurostat gov_10a_main (2023-2025) ; 2026 : PLF 2027
# (rapport général du Sénat, tome I, 4 novembre 2026 : 79,2 Md€, 2,6 % du PIB) [prévision, B].
D41_PUBLIE = {2023: 53409.9, 2024: 60130.9, 2025: 65720.9, 2026: 79200.0}
POSTES = {"cotisations": +1, "tva_etc": +1, "fp_impots_menages": +1, "is_": +1, "fp_autres_recettes": +1,
          "fp_remunerations_publiques": -1, "fp_conso_publique_hors_remun": -1, "fp_prestations_base": -1,
          "fp_pensions_ajust": -1, "fp_are": -1, "fp_autres_depenses": -1}


def composantes(b: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame(index=range(2024, 2037))
    d["dette"] = [float(b.dette_pib[t]) for t in d.index]
    d["solde_primaire"] = [float(b.solde_primaire_pib[t]) for t in d.index]
    d["interets"] = [float(100 * b.interets[t] / b.pib_nominal[t]) for t in d.index]
    d["taux_apparent"] = [float(b.taux_apparent[t]) for t in d.index]
    d["croissance"] = [float(100 * (b.pib[t] / b.pib[t - 1] - 1)) for t in d.index]
    d["croissance_potentielle"] = [float(100 * (b.pib_potentiel[t] / b.pib_potentiel[t - 1] - 1)) for t in d.index]
    d["inflation"] = [float(100 * ((b.pib_nominal[t] / b.pib[t]) / (b.pib_nominal[t - 1] / b.pib[t - 1]) - 1)) for t in d.index]
    sfa = []
    for t in d.index:
        dp = float(b.dette_pib[t - 1]); i = d.taux_apparent[t] / 100; g = d.croissance[t] / 100; pi = d.inflation[t] / 100
        sfa.append(d.dette[t] - (dp * (1 + i) / ((1 + g) * (1 + pi)) - d.solde_primaire[t]))
    d["sfa"] = sfa
    return d


def scinder_solde_primaire(m, d0):
    """Part du facteur « solde primaire » due au niveau 2026 (sp modèle 2026 maintenu) et à la dérive après 2026 :
    contributions de Shapley à 6 facteurs (le solde primaire du modèle = niveau 2026 + dérive)."""
    niveau = m.copy()
    niveau["solde_primaire"] = [m.solde_primaire[t] if t <= 2026 else m.solde_primaire[2026] for t in m.index]
    # solde primaire du modèle = CE + (niveau − CE) + (modèle − niveau)
    base = CE.copy()
    fac = list(FACT[:3]) + ["sp_niveau", "sp_derive", "sfa"]

    def comp(S):
        c = {f: (m if f in S else CE)[f] for f in ("taux_apparent", "croissance", "inflation", "sfa")}
        sp = CE.solde_primaire.copy()
        if "sp_niveau" in S:
            sp = sp + (niveau.solde_primaire - CE.solde_primaire)
        if "sp_derive" in S:
            sp = sp + (m.solde_primaire - niveau.solde_primaire)
        c["solde_primaire"] = sp
        return pd.DataFrame(c)
    import itertools, math
    v = lambda S: L.recurrence(base, {f: comp(S) for f in FACT}, d0)  # noqa: E731
    n = len(fac); phi = {}
    for f in fac:
        tot = 0.0
        autres = [x for x in fac if x != f]
        for k in range(n):
            for S in itertools.combinations(autres, k):
                w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
                tot += w * (v(set(S) | {f}) - v(set(S)))
        phi[f] = tot
    return phi


def derive_postes(b, a0=2026, a1=2036):
    P = b.pib_nominal
    return {k: float(s * 100 * (b[k][a1] / P[a1] - b[k][a0] / P[a0])) for k, s in POSTES.items()}


def dette_par_poste(b, m, d0, a0=2026):
    """Contribution de la dérive de chaque poste (après a0) à la dette 2036, récurrence avec les composantes du modèle
    (linéaire en solde primaire : les contributions s'additionnent exactement à l'effet de la dérive totale)."""
    P = b.pib_nominal
    ref = L.recurrence(m, {}, d0)
    out = {}
    for k, s in POSTES.items():
        mm = m.copy()
        x = pd.Series({t: s * 100 * b[k][t] / P[t] for t in m.index})
        mm["solde_primaire"] = [m.solde_primaire[t] - ((x[t] - x[a0]) if t > a0 else 0.0) for t in m.index]
        out[k] = float(ref - L.recurrence(m, {f: mm for f in FACT}, d0))
    return out


def main(fichiers):
    out, Lg = {}, ["# Chantier B — écart de dette 2036 avec la Commission (DSM 2025), avant et après corrections", ""]
    Lg += ["Récurrence partant de la dette 2025 de la Commission (116,3 %) ; Shapley à 5 facteurs (L1-06), puis solde primaire "
           "scindé en niveau 2026 et dérive 2026-2036 (6 facteurs).", ""]
    Lg += ["| Monde | λ | Dette 2036 | Écart (récurrence) | Taux apparent | Croissance | Inflation | Solde primaire | dont niveau 2026 | dont dérive | Flux de créances |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    det = []
    for nom, f in fichiers.items():
        b = pd.read_csv(f, index_col=0)
        m = composantes(b)
        phi = L.shapley(m, CE.dette[2025]); phi6 = scinder_solde_primaire(m, CE.dette[2025])
        out[nom] = {"dette_2036": float(m.dette[2036]), "shapley5": phi, "shapley6": phi6, "lambda": float(b.lambda_m17.iloc[0]),
                    "interets_pib": {int(t): float(m.interets[t]) for t in m.index},
                    "interets_Md": {int(t): float(b.interets[t] / 1e3) for t in (2023, 2024, 2025, 2026)},
                    "solde_primaire": {int(t): float(m.solde_primaire[t]) for t in m.index},
                    "taux_apparent": {int(t): float(m.taux_apparent[t]) for t in m.index},
                    "derive_postes_2026_2036": derive_postes(b), "dette_2036_par_poste": dette_par_poste(b, m, CE.dette[2025]),
                    "pensions_m9_pib": {int(t): float(100 * b.pensions_m9[t] / b.pib_nominal[t]) for t in range(2024, 2037)} if "pensions_m9" in b else None}
        Lg.append(f"| {nom} | {out[nom]['lambda']:.3f} | {m.dette[2036]:.1f} | {sum(phi.values()):+.1f} | {phi['taux_apparent']:+.1f} | "
                  f"{phi['croissance']:+.1f} | {phi['inflation']:+.1f} | {phi['solde_primaire']:+.1f} | {phi6['sp_niveau']:+.1f} | "
                  f"{phi6['sp_derive']:+.1f} | {phi['sfa']:+.1f} |")
        det.append((nom, b, m))
    Lg += ["", "## Charge d'intérêts (Md€ ; % du PIB) et solde primaire", "",
           "| Monde | 2023 | 2024 | 2025 | 2026 | 2030 | 2036 | sp 2026 | sp 2036 | taux apparent 2025 / 2036 |", "|---|---|---|---|---|---|---|---|---|---|"]
    Lg.append("| publié (D41 consolidé ; 2026 : PLF 2027) | 53,4 ; 1,88 | 60,1 ; 2,05 | 65,7 ; 2,20 | 79,2 ; 2,6 | PLF : 3,7 % | — | — | — | — |")
    Lg.append(f"| Commission (DSM 2025) | — | 2,1 % | {CE.interets[2025]:.1f} % | {CE.interets[2026]:.1f} % | {CE.interets[2030]:.1f} % | "
              f"{CE.interets[2036]:.1f} % | {CE.solde_primaire[2026]:.1f} | {CE.solde_primaire[2036]:.1f} | {CE.taux_apparent[2025]:.1f} / {CE.taux_apparent[2036]:.1f} |")
    for nom, b, m in det:
        c = lambda t: f"{b.interets[t] / 1e3:.1f} ; {m.interets[t]:.2f}" if t in m.index else f"{b.interets[t] / 1e3:.1f} ; {100 * b.interets[t] / b.pib_nominal[t]:.2f}"  # noqa: E731
        Lg.append(f"| {nom} | {c(2023)} | {c(2024)} | {c(2025)} | {c(2026)} | {m.interets[2030]:.2f} % | {m.interets[2036]:.2f} % | "
                  f"{m.solde_primaire[2026]:.2f} | {m.solde_primaire[2036]:.2f} | {m.taux_apparent[2025]:.2f} / {m.taux_apparent[2036]:.2f} |")
    Lg += ["", "## Dérive du solde primaire 2026-2036 par poste (points de PIB, signe : contribution au solde)", ""]
    noms = list(POSTES)
    Lg += ["| Monde | " + " | ".join(noms) + " | total |", "|---|" + "---|" * (len(noms) + 1)]
    for nom, b, m in det:
        dp = out[nom]["derive_postes_2026_2036"]
        Lg.append(f"| {nom} | " + " | ".join(f"{dp[k]:+.2f}" for k in noms) + f" | {sum(dp.values()):+.2f} |")
    Lg += ["", "## Contribution de la dérive de chaque poste à la dette 2036 (points de PIB, composantes du modèle)", ""]
    Lg += ["| Monde | " + " | ".join(noms) + " | total |", "|---|" + "---|" * (len(noms) + 1)]
    for nom, b, m in det:
        dp = out[nom]["dette_2036_par_poste"]
        Lg.append(f"| {nom} | " + " | ".join(f"{dp[k]:+.2f}" for k in noms) + f" | {sum(dp.values()):+.2f} |")
    (OUT / "b_ecart_commission.json").write_text(json.dumps(out, indent=1, default=float))
    (OUT / "b_ecart_commission.md").write_text("\n".join(Lg) + "\n")
    print("\n".join(Lg))


if __name__ == "__main__":
    mondes = [a.split("=") for a in sys.argv[1:]] or [
        ("p7 v4 (origine)", "traj_p7_origine_R0.csv"), ("p7 + oat", "traj_p7_oat_R0.csv"),
        ("p7 + oat + lambda", "traj_p7_oat+lambda_R0.csv"), ("p7 + oat + lambda + tc", "traj_p7_oat+lambda+tc_R0.csv"),
        ("p8 v4 (origine)", "traj_p8_origine_R0.csv"), ("p8 + oat + lambda + tc", "traj_p8_oat+lambda+tc_R0.csv")]
    main({n: OUT / f for n, f in mondes if (OUT / f).exists()})
