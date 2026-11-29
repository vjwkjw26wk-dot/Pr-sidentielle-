"""Chantier immigration — campagne de scénarios M29 dans le modèle bouclé (environnement p4 / part constante, R2 figé,
taux exogènes). Effets à 5, 10 et 20 ans (2031, 2036, 2046) : population, actifs, emploi, chômage, PIB, PIB par
habitant, solde et dette publics, dépenses publiques directes.

Usage : python3 labo/fiches/IMM/scenarios.py [noms…]   → labo/fiches/IMM/resultats/scenarios.csv (+ .json)
"""
import json
import pathlib
import sys
import time
import warnings

warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import m23_regimes as G  # noqa: E402
import m29_migrations as M  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)
D0 = 2028
TOUS = {m: {"facteur": -0.25, "debut": D0} for m in M.MOTIFS if m != "ue"}

SCENARIOS = {
    # --- variantes démographiques (référence Insee : +150 000/an)
    "D1 solde +70 000 (Insee bas), profils m29": M.Scenario("D1", solde_total={2028: 70_000}),
    "D2 solde +230 000 (Insee haut), profils m29": M.Scenario("D2", solde_total={2028: 230_000}),
    "D3 solde nul (Insee), profils m29": M.Scenario("D3", solde_total={2028: 0}),
    # --- leviers sur les entrées (hors UE)
    "E1 entrées familiales −50 %": M.Scenario("E1", entrees={"famille": {"facteur": -0.5, "debut": D0}}),
    "E2 entrées humanitaires −50 %": M.Scenario("E2", entrees={"humanitaire": {"facteur": -0.5, "debut": D0}}),
    "E3 entrées étudiantes −50 %": M.Scenario("E3", entrees={"etudes": {"facteur": -0.5, "debut": D0}}),
    "E4 entrées de travail +50 %": M.Scenario("E4", entrees={"travail": {"facteur": 0.5, "debut": D0}}),
    "E5 composition : −17 000 famille, +17 000 travail": M.Scenario("E5", entrees={
        "famille": {"delta": -17.0, "debut": D0}, "travail": {"delta": 17.0, "debut": D0}}),
    "E6 entrées hors UE −25 %": M.Scenario("E6", entrees=TOUS),
    # --- levier sur le stock
    "S1 départs +20 000/an pendant 5 ans (séjour irrégulier)": M.Scenario("S1", departs={
        "milliers": 20.0, "debut": D0, "duree": 5, "profil": "irreguliers"}),
    "S2 départs +20 000/an pendant 5 ans (profil moyen)": M.Scenario("S2", departs={
        "milliers": 20.0, "debut": D0, "duree": 5, "profil": "ensemble"}),
    # --- conditions
    "C1 prestations réservées (familles, logement, minima ; hors UE)": M.Scenario("C1", prestations={
        "familles": 1, "logement": 1, "minima": 1, "champ": "hors_ue", "debut": D0}),
    "C2 délai de 5 ans pour familles et logement (hors UE)": M.Scenario("C2", prestations={
        "familles": 1, "logement": 1, "champ": "hors_ue", "delai": 5, "debut": D0}),
    "C3 suppression de l'AME (report 35 %)": M.Scenario("C3", ame={"suppression": True, "report": 0.35, "debut": D0}),
    "C4 intégration : +5 pts d'emploi des primo-arrivants, 3 000 €/entrant": M.Scenario("C4", integration={
        "gain_emploi": 0.05, "motifs": ["famille", "humanitaire", "autres"], "cout": 3_000, "debut": D0}),
}
# Traduction hypothétique d'un paquet de type RN [H] (aucun chiffrage détaillé publié) : fin du regroupement familial
# et restriction des autres entrées familiales (−50 %), asile restreint (−50 %), éloignements +15 000/an pendant 5 ans,
# priorité nationale sur les prestations (hors UE), suppression de l'AME.
SCENARIOS["RN paquet (traduction hypothétique)"] = M.Scenario(
    "RN", entrees={"famille": {"facteur": -0.5, "debut": D0}, "humanitaire": {"facteur": -0.5, "debut": D0}},
    departs={"milliers": 15.0, "debut": D0, "duree": 5, "profil": "irreguliers"},
    prestations={"familles": 1, "logement": 1, "minima": 1, "champ": "hors_ue", "debut": D0},
    ame={"suppression": True, "report": 0.35, "debut": D0})

ANNEES = (2031, 2036, 2046)


def main(noms=None, conf="p4"):
    t0 = time.time()
    env = G.Environnement.charger(conf, "part_constante")          # refonte v2 : p4 (v1.2), p5, p5x
    reg = G.regime("R2", monetaire="bce") if conf == "p5x" else G.regime("R2")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    pop_ref = M._population_reference()
    rows = []
    for nom, sc in SCENARIOS.items():
        if noms and not any(n in nom for n in noms):
            continue
        r = M.resultats(sc, range(2026, 2048))
        dep = M.depenses_publiques(r)
        e = G.evaluer(env, reg, M.programme(sc, env), ref=ref)
        a = e["variante"]["trajectoire"]
        for t in ANNEES:
            dpop = float(r.population[t])
            pib_hab = 100 * (np.log(a.pib[t] / (pop_ref[t] + dpop)) - np.log(b.pib[t] / pop_ref[t]))
            rows.append({"scenario": nom, "annee": t, "population_k": dpop, "immigres_k": float(r.immigres[t]),
                         "actifs_k": float(r.actifs[t]), "emplois_m29_k": float(r.emplois[t]),
                         "emploi_k": float(a.emploi[t] - b.emploi[t]), "chomage_pt": float(a.chomage[t] - b.chomage[t]),
                         "pib_pct": float(100 * np.log(a.pib[t] / b.pib[t])), "pib_hab_pct": pib_hab,
                         "prix_pct": float(100 * np.log(a.pc[t] / b.pc[t])),
                         "solde_pt": float(a.solde_pib[t] - b.solde_pib[t]), "dette_pt": float(a.dette_pib[t] - b.dette_pib[t]),
                         "dette_Md": float((a.dette_pib[t] * a.pib_nominal[t] - b.dette_pib[t] * b.pib_nominal[t]) / 100 / 1e3),
                         "conso_pub_directe_Md24": float(dep.conso_publique_Meur[t] / 1e3),
                         "prestations_directes_Md24": float(dep.prestations_Meur[t] / 1e3)})
        print(f"{nom} {time.time() - t0:.0f} s", flush=True)
    df = pd.DataFrame(rows)
    suffixe = ("" if not noms else "_" + "_".join(noms)) + ("" if conf == "p4" else f"_{conf}")
    df.to_csv(OUT / f"scenarios{suffixe}.csv", index=False)
    print(df.round(2).to_string())
    return df


if __name__ == "__main__":
    a = sys.argv[1:]
    conf = "p4"
    if "--conf" in a:
        i = a.index("--conf"); conf = a[i + 1]; a = a[:i] + a[i + 2:]
    main(a or None, conf)
