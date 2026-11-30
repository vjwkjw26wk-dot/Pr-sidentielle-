"""V4-01 — Campagne de cohérence du modèle consolidé (après V3-02) : comptes macroéconomiques, micro-macro,
démographie, revenus et prélèvements, retraites individuelles et agrégées, boucle de consommation.
Lit les résultats de la campagne V3 (v301, v302). Sortie : labo/fiches/V4/resultats/v401_coherence.json et .md
"""
import json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests")]
import numpy as np, pandas as pd
import m32_population_dynamique as M32, m34_moteur_dynamique as M34

RES3 = R / "labo" / "fiches" / "V3" / "resultats"
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)


def main():
    ref = pickle.load(open(RES3 / "v301_reference_p5.pkl", "rb"))
    b = ref["macro"]
    syn = json.loads((RES3 / "v302_synthese_p5.json").read_text())
    C = {}
    # 1. comptes macroéconomiques : identités (B8G, B9) et identité de la dette
    ident = {k: float(b[k].abs().max()) for k in ("_identite_b8g", "_identite_b9") if k in b}
    dd = (b.dette - b.dette.shift(1) + b.solde).loc[2024:2036]
    C["comptes"] = {"identites_max_abs_M€": ident, "identite_dette_max_abs_M€": float(dd.abs().max())}
    # 2. démographie
    J = ref["journal_demo"]
    C["demographie"] = {"deces_rapport_insee_min_max": [min(j["deces_pondere"] / j["deces_insee"] for j in J), max(j["deces_pondere"] / j["deces_insee"] for j in J)],
                        "naissances_rapport_min_max": [min(j["naissances_pondere"] / j["naissances_attendues"] for j in J), max(j["naissances_pondere"] / j["naissances_attendues"] for j in J)],
                        "ecart_calage_avant_max": max(j["calage"]["ecart_relatif_max_avant"] for j in J),
                        "structure": syn["controles"]["structure"]}
    demo = M32.Demographie.insee()
    pers = ref["personnes"]
    def part65(t):
        p = pd.concat([demo.population(s, t) for s in ("F", "H")], axis=1).sum(axis=1)
        return float(p[p.index >= 65].sum() / p.sum())
    C["demographie"]["part_65_plus"] = {t: {"micro": float(pers[t].poids[pers[t].age >= 65].sum() / pers[t].poids.sum()),
                                            "insee_ensemble": part65(t + 1)} for t in (2024, 2030, 2036) if t in pers}
    # 3. marché du travail et revenus
    C["marche_travail"] = syn["controles"]["marche_travail"]
    C["revenus"] = syn["controles"]["revenus"]
    M = ref["menages"]
    g_mic = float((M[2036].revenu * M[2036].poids).sum() / (M[2024].revenu * M[2024].poids).sum())
    C["revenus_croissance_2024_2036"] = {"micro_nominal": g_mic, "macro_rdb_nominal": float(b.rdb[2036] / b.rdb[2024]),
                                         "ecart_pt": 100 * (g_mic / float(b.rdb[2036] / b.rdb[2024]) - 1)}
    # 4. retraites : liquidants (V3-02) et masse
    Jm = ref["journal_m33"]
    C["retraites"] = {"liquidants": {j["annee"]: j.get("liquidants") for j in Jm},
                      "masse_pensions_Md": {t: float((M[t].pensions * M[t].poids).sum() / 1e9) for t in sorted(M)},
                      "imputation": ref.get("imputation_carrieres")}
    p36 = pers.get(2036)
    if p36 is not None and "trim" in p36:
        r = p36[(p36.etat == "R") & (p36.annee_liquidation >= 2025) & (p36.poids > 0) & (p36.age < 75)]
        C["retraites"]["duree_liquidants_2025_2036"] = {
            "moyenne": float(np.average(r.trim, weights=r.poids)),
            "quantiles": {q: float(np.interp(q, (r.poids.reindex(r.trim.sort_values().index).cumsum() / r.poids.sum()).to_numpy(),
                                             r.trim.sort_values().to_numpy())) for q in (0.1, 0.25, 0.5, 0.75, 0.9)},
            "par_sexe": {s: float(np.average(r.trim[r.sexe == s], weights=r.poids[r.sexe == s])) for s in ("F", "H")},
            "pension_moyenne_par_sexe": {s: float(np.average(r.pensions[r.sexe == s], weights=r.poids[r.sexe == s])) for s in ("F", "H")},
            "pension_moyenne_par_csp": {g: float(np.average(x.pensions, weights=x.poids)) for g, x in r.groupby(r.GS.astype(str).str[:1]) if len(x) > 20}}
    # 5. micro-macro par programme et boucle
    C["programmes"] = {c: {"residuel_pt": {t: v["residuel_pt"] for t, v in o["coherence"].items()},
                           "boucle_ecart_final_M€": o["iterations"][-1].get("ecart_max_M€"),
                           "correction_M€": o["iterations"][-1]["correction"]} for c, o in syn["programmes"].items()}
    (OUT / "v401_coherence.json").write_text(json.dumps(C, indent=1, default=float, ensure_ascii=False))
    print(json.dumps({k: v for k, v in C.items() if k in ("comptes", "revenus_croissance_2024_2036", "programmes")}, indent=1, default=float)[:3000])
    print(json.dumps(C["retraites"].get("duree_liquidants_2025_2036"), indent=1, default=float))


if __name__ == "__main__":
    main()
