"""V3-03 — Variante démographique d'un programme (hypothèse explicite, jamais au central) : programme Le Pen avec un
solde migratoire ramené à +70 000 par an à partir de 2028 (hypothèse basse de l'Insee 2026), au lieu de l'hypothèse
centrale. Le corpus ne chiffre pas les flux : la variante mesure ce que le moteur dynamique ajoute quand la population
elle-même diffère entre les mondes (macro : composante démographique de M30 via M29 ; micro : entrées d'immigrés et
cibles de calage du monde).

Usage : python3 labo/fiches/V3/v303_variante_demographique.py
Sortie : labo/fiches/V3/resultats/v303_le_pen_migr70_p5.pkl
"""
import pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m29_migrations as M29
import m32_population_dynamique as M32, m34_moteur_dynamique as M34
import v301_dynamique as V

SOLDE = {2027: None, 2028: 70_000}
RES = pathlib.Path(__file__).parent / "resultats"


def main():
    env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    reg = G.regime("R2")
    ref = G.simuler(env, reg)
    res_ref = pickle.load(open(RES / "v301_reference_p5.pkl", "rb"))
    base = pickle.load(open(RES / "v301_le_pen_p5.pkl", "rb"))
    trad, capt = V.traduire_capture("le_pen", env, env_h)
    reforme, debut, mes = V.mesures_menages(capt["mesures"], capt["info"])
    regle = capt["info"].get("regle_age") or "actuelle"
    pd_ = M29.programme_demographique({2028: 70_000}, env, "solde 70 000")
    pl = P.programme(trad)
    prog = G.Programme("le_pen + solde 70 000", lambda mod, ex: (pl.appliquer(mod, ex), pd_.appliquer(mod, ex)), "variante")
    # correction de consommation : celle du programme central (point de départ), puis une itération
    serie = pd.Series(base["iterations"][-1]["correction"]).reindex(range(2025, 2048)).interpolate().ffill().fillna(0.0)
    trad_c = V.trad_avec_conso(trad, serie.to_dict())
    plc = P.programme(trad_c)
    progc = G.Programme("le_pen + solde 70 000", lambda mod, ex: (plc.appliquer(mod, ex), pd_.appliquer(mod, ex)), "variante")
    a = G.evaluer(env, reg, progc, ref=ref)["variante"]["trajectoire"]
    demo = M32.Demographie.insee()
    D = pd_.delta_population_age
    demo.delta_pop = {s: pd.DataFrame({t: pd.Series(D[t][s] * 1e3, index=M29.AGES) for t in D}) for s in ("F", "H")}
    res = M34.simuler_monde(M34.Monde("le_pen_migr70", V.macro_menages(a, capt["info"]), demo, regle, reforme, debut, mes,
                                     pensions_cible=M34.cible_pensions(res_ref, ref["trajectoire"], a)), M34.etat_de_base(),
                           of_annees=(2025, 2027, 2029, 2031, 2033, 2036))
    out = {"macro": a, "D": res, "delta_population_k": pd_.delta_population,
           "comparaison_central": {t: M34.comparer(base["D"], res, t) for t in (2031, 2036) if t in res["menages"]},
           "vs_reference": {t: M34.comparer(res_ref, res, t) for t in (2031, 2036) if t in res["menages"]}}
    pickle.dump(out, open(RES / "v303_le_pen_migr70_p5.pkl", "wb"))
    b = ref["trajectoire"]
    for t in (2031, 2036):
        print(t, "population (k)", round(pd_.delta_population.get(t, 0)), "PIB %", round(100 * np.log(a.pib[t] / b.pib[t]), 2),
              "PIB/hab", round(100 * np.log(a.pib[t] / b.pib[t]) - 100 * pd_.delta_population.get(t, 0) / 68_500, 2),
              "dette", round(a.dette_pib[t] - b.dette_pib[t], 1), "niveau de vie D", round(out["vs_reference"][t]["global"]["pct"], 2))


if __name__ == "__main__":
    main()
