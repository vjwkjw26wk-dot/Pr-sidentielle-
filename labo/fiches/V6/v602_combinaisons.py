"""V6-02 — Combinaisons de mesures favorables au niveau de vie : simulation complète (macro + moteur dynamique avec
boucle de consommation) et robustesse macroéconomique.

Critères et contraintes (rapport, chapitre « combinaisons ») :
- C1 « rapide » : maximiser le niveau de vie médian réel à 5 ans (2031) ;
- C2 « durable » : maximiser le niveau de vie médian réel et l'emploi à 10 ans (2036) ;
- C3 « équilibrée » : niveau de vie médian et du premier tiers de la distribution, part de gagnants, sans dégrader
  la dette ;
- contrainte commune : écart de dette publique à la référence ≤ +1 point de PIB en 2036 (C3 : ≤ 0), mesures
  financées dans la combinaison ; une combinaison qui ne la respecte pas est publiée comme telle.
Usage : python3 labo/fiches/V6/v602_combinaisons.py [C1 C2 C3] [--macro-seulement]
Sortie : labo/fiches/V6/resultats/v602_<combinaison>.pkl, v602_robustesse.csv
"""
import argparse, copy, pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(R / "labo" / "fiches" / "V3"),
                str(R / "labo" / "fiches" / "V4"), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m32_population_dynamique as M32, m34_moteur_dynamique as M34
from simulateur import executer as X
import v601_mesures_isolees as V1

OUT = pathlib.Path(__file__).parent / "resultats"
T0 = time.time()
log = lambda *a: print(f"[{time.time() - T0:6.0f} s]", *a, flush=True)  # noqa: E731
COMBINAISONS = {}          # rempli par definir() à partir du criblage v601


def definir():
    """Combinaisons retenues (montants en unités des curseurs). Voir le rapport pour la construction."""
    return {
        "C1": {"libelle": "Rapide : revenus d'activité modestes, familles, première tranche de l'IR",
               "curseurs": {"prime_activite": 15, "rsa": 10, "allocations_familiales": 20, "ir_t1": 10,
                            "csg_activite": -0.5, "successions": 50, "isf": 0.5}},
        "C2": {"libelle": "Durable : capital humain, logement, investissement et coût du travail",
               "curseurs": {"education": 8, "formation": 3, "logements_sociaux": 50, "investissement_public": 5,
                            "cotisations_employeurs": -8, "prime_activite": 10, "successions": 50, "isf": 0.5,
                            "autres_depenses": -6}},
        "C3": {"libelle": "Équilibrée : activité, services publics, fiscalité des ménages modestes",
               "curseurs": {"prime_activite": 10, "rsa": 10, "education": 5, "logements_sociaux": 30, "formation": 3,
                            "csg_activite": -0.5, "ir_t1": 10, "successions": 60, "isf": 0.5, "autres_depenses": -4}},
        "C3b": {"libelle": "Équilibrée, financée sans droits de succession (IS, fonctionnement, TVA)",
                "curseurs": {"prime_activite": 10, "rsa": 10, "education": 5, "logements_sociaux": 30, "formation": 3,
                             "csg_activite": -0.5, "ir_t1": 10, "taux_is": 28.8, "autres_depenses": -8, "tva": 0.5}},
    }


def traduire(curseurs, env_h, nom):
    st = V1.statique(curseurs, nom)
    S = st.pop("_S") if st else None
    capt = {}
    orig = X.construire

    def espion(scenario, *a_, **k_):
        o_ = orig(scenario, *a_, **k_)
        if scenario.get("nom", "").startswith("v602"):
            capt["mesures"] = copy.deepcopy(scenario["mesures"])
            capt["info"] = {kk: o_[3].get(kk) for kk in ("m16", "regle_age", "comportements", "statique")}
        return o_
    X.construire = espion
    base_st = st if st else {"impot_revenu_M€": 0.0, "prestations_versees_M€": 0.0, "ajustement_conso_M€": 0.0}
    try:
        trad = P.traduire(curseurs, env_h, f"v602_{nom}", microsimulation="reprise", statique=base_st,
                          debuts={k: V1.DEBUT for k in curseurs})
        comp = (capt.get("info") or {}).get("comportements") or {}
        extra = sum(float(comp[k].get("net_centrale_M€", 0.0)) for k in ("pfu", "isf") if k in comp)
        if extra:
            st2 = dict(base_st); st2["impot_revenu_M€"] += extra
            trad = P.traduire(curseurs, env_h, f"v602b_{nom}", microsimulation="reprise", statique=st2,
                              debuts={k: V1.DEBUT for k in curseurs})
    finally:
        X.construire = orig
    return trad, capt, S


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("noms", nargs="*"); ap.add_argument("--macro-seulement", action="store_true")
    a_ = ap.parse_args()
    import m15_offre_travail as M15
    import v301_dynamique as V
    combos = definir()
    noms = a_.noms or list(combos)
    env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    M15.table()
    reg = G.regime("R2")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    res_ref = pickle.load(open(R / "labo/fiches/V3/resultats/v301_reference_p5.pkl", "rb"))
    etat0 = M34.etat_de_base()
    demo = M32.Demographie.insee()
    ofa = (2025, 2027, 2029, 2031, 2033, 2036)
    fr = OUT / "v602_robustesse.csv"
    rob = [r for r in pd.read_csv(fr).to_dict("records") if r["combinaison"] not in noms] if fr.exists() else []
    for n in noms:
        cb = combos[n]
        trad, capt, S = traduire(cb["curseurs"], env_h, n)
        a0 = G.evaluer(env, reg, P.programme(trad), ref=ref)["variante"]["trajectoire"]
        log(n, "macro : PIB 2036", round(float(100 * np.log(a0.pib[2036] / b.pib[2036])), 2), "dette", round(float(a0.dette_pib[2036] - b.dette_pib[2036]), 2))
        # robustesse macroéconomique
        for nom_v, conf, kw, venv in [("central", "p5", {}, None), ("p5_beta044", "p5_beta044", {}, None), ("p5x", "p5x", {"monetaire": "bce"}, None),
                                      ("productivité +0,5", "p5", {}, __import__("v402_sensibilites").prod(0.005)),
                                      ("productivité −0,5", "p5", {}, __import__("v402_sensibilites").prod(-0.005)),
                                      ("taux hauts", "p5", {}, G.variante_oat(cible=5.9))]:
            e_ = G.Environnement.charger(conf, "part_constante")
            rg = G.regime("R2", **kw)
            rf = G.simuler(e_, rg, variante_env=venv)
            av = G.evaluer(e_, rg, P.programme(trad), ref=rf, variante_env=venv)["variante"]["trajectoire"]
            bv = rf["trajectoire"]
            for t in (2031, 2036):
                rob.append({"combinaison": n, "variante": nom_v, "annee": t, "PIB_pct": float(100 * np.log(av.pib[t] / bv.pib[t])),
                            "emploi_k": float(av.emploi[t] - bv.emploi[t]), "dette_pt": float(av.dette_pib[t] - bv.dette_pib[t]),
                            "rdb_reel_pct": float(100 * np.log(av.rdb[t] / av.pc[t] / (bv.rdb[t] / bv.pc[t])))})
        pd.DataFrame(rob).to_csv(OUT / "v602_robustesse.csv", index=False)
        if a_.macro_seulement:
            continue
        reforme, debut, mes = V.mesures_menages(capt["mesures"], capt["info"])
        regle = capt["info"].get("regle_age") or "actuelle"
        mondeS = M34.niveau_de_vie(etat0["P"], etat0["F"], M34.openfisca(etat0["P"], etat0["F"], 1.0, reforme, f"v602_{n}_S"),
                                   {**mes, "transferts": [(x, k, M34.ANNEE_BASE) for x, k, _ in mes["transferts"]],
                                    "csg": {**mes["csg"], "debut": M34.ANNEE_BASE} if "csg" in mes else None,
                                    "aides_logement": None}, M34.ANNEE_BASE, M34.preparer_macro(b)) if reforme or mes.get("transferts") else None
        D0 = M34.simuler_monde(M34.Monde(f"v602_{n}_D0", V.macro_menages(a0, capt["info"]), demo, regle, reforme, debut, mes,
                                         pensions_cible=M34.cible_pensions(res_ref, b, a0),
                                             ref_liquidation=M34.liquidations_reference(res_ref)), etat0, journal=log, of_annees=ofa)
        corr = M34.correction_conso(res_ref, D0, M34.ANNEES)
        s_ = pd.Series(corr).reindex(range(2025, max(env.annees) + 1)).interpolate().ffill().fillna(0.0)
        aD = G.evaluer(env, reg, P.programme(V.trad_avec_conso(trad, s_.to_dict())), ref=ref)["variante"]["trajectoire"]
        D = M34.simuler_monde(M34.Monde(f"v602_{n}_D1", V.macro_menages(aD, capt["info"]), demo, regle, reforme, debut, mes,
                                        pensions_cible=M34.cible_pensions(res_ref, b, aD),
                                             ref_liquidation=M34.liquidations_reference(res_ref)), etat0, journal=log, of_annees=ofa)
        corr2 = M34.correction_conso(res_ref, D, M34.ANNEES)
        out = {"definition": cb, "traduction": {k: trad.get(k) for k in ("nom", "curseurs")}, "info": capt["info"],
               "macro_D0": a0, "macro_D": aD, "D": D, "S": mondeS, "correction": corr2,
               "ecart_boucle_M€": max(abs(corr2[t] - corr[t]) for t in corr),
               "comparaison": {t: M34.comparer(res_ref, D, t) for t in (2031, 2036)}}
        pickle.dump(out, open(OUT / f"v602_{n}.pkl", "wb"))
        c = out["comparaison"]
        log(n, "niveau de vie moyen 2031/2036", round(c[2031]["global"]["pct"], 2), round(c[2036]["global"]["pct"], 2))


if __name__ == "__main__":
    main()
