"""Chantier D — simulations de politiques énergétiques et industrielles dans le cœur (configuration p8,
regime_lot1("R2"), effort budgétaire de la référence imposé). Écarts à la référence. Sorties : resultats/d03_*.csv|md|json.
Exécution : nice python3 labo/fiches/D/d03_simulations.py
"""
import json
import pathlib
import sys
import time

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "tests")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import m23_regimes as G  # noqa: E402
import m39_industrie as M39  # noqa: E402
from m39_industrie import Politique  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)
CONF = sys.argv[1] if len(sys.argv) > 1 else "p8"
HORIZONS = (2027, 2028, 2030, 2032, 2036, 2041, 2046)


def recyclage_menages(mod, ex, journal):
    """Variante : recette carbone reversée aux ménages en transfert forfaitaire (montant ex ante de 2025 rapporté au PIB
    de l'année de base, indexé sur le PIB nominal simulé ; distribution non modélisée ici)."""
    rec25 = journal["recette_ex_ante_MEUR_2025"]
    pib = float(mod.macro.pib_cp[2025]) if 2025 in mod.macro.pib_cp.index else float(mod.macro.pib_cp[mod.B])
    mm = dict(ex.mesure_menages or {})
    mm["prestations"] = mm.get("prestations", 0.0) + rec25 * float(mod.macro.pib_cp[mod.B]) / pib
    mm.setdefault("debut", 2027)
    mm.setdefault("annee", mod.B)
    ex.mesure_menages = mm
    journal["recyclage_MEUR_base"] = mm["prestations"]


def sans_delocalisation(mod, ex, journal):
    ex.comportements = {**(ex.comportements or {}), "ELAST_DELOC_ENERGIE": 0.0}
    journal["ELAST_DELOC_ENERGIE"] = 0.0


def poids_2022(mod, ex, journal):
    """Variante naïve (diagnostic) : +50 % sur la part du gaz dans les importations de CPA_B de 2022 (prix de crise)."""
    import json as _j
    from telechargement import jsonstat_dict
    d = _j.loads((M39.RAW / "comext_DS-045409_FR_strategiques_2022_2024.json").read_text())
    s = pd.Series(jsonstat_dict(d))
    g22 = float(s[("WORLD", "2711", "2022")]) / 1e6
    s22 = g22 / float(M39.table_es().m["CPA_B"])
    # annule le choc calibré et applique le choc aux poids de 2022
    f_cal = 1 + journal["hausse_pm_B"]
    f_22 = 1 + 0.5 * s22
    ex.prix_import["CPA_B"] = [v * (f_22 / f_cal if int(a) >= 2027 else 1.0) for a, v in zip(ex.prix_import.index, ex.prix_import["CPA_B"])]
    journal.update(part_gaz_B_2022=s22, hausse_pm_B_2022=f_22 - 1)


SCENARIOS = {
    "S1_gaz_+50": (Politique("prix_gaz_import", {"hausse": 0.5}), None),
    "S1b_gaz_+50_transmission_electricite": (Politique("prix_gaz_import", {"hausse": 0.5, "elast_elec_import": 0.78, "elast_elec_interieur": 0.78}), None),
    "S1c_gaz_+50_sans_delocalisation": (Politique("prix_gaz_import", {"hausse": 0.5}), sans_delocalisation),
    "S1d_gaz_+50_poids_2022": (Politique("prix_gaz_import", {"hausse": 0.5}), poids_2022),
    "S2_carbone_+50_tout": (Politique("prix_carbone", {"euros_tonne": 50, "perimetre": "tout"}), None),
    "S2b_carbone_+50_hors_ets": (Politique("prix_carbone", {"euros_tonne": 50, "perimetre": "hors_ets"}), None),
    "S2c_carbone_+50_recycle_menages": (Politique("prix_carbone", {"euros_tonne": 50, "perimetre": "tout"}), recyclage_menages),
    "S3_relocalisation_C21_20pct": (Politique("relocalisation", {"produits": {"CPA_C21": 0.2}, "duree": 5, "surcout": 0.10, "delai": 3}), None),
    "S3b_relocalisation_C21_20pct_subv30": (Politique("relocalisation", {"produits": {"CPA_C21": 0.2}, "duree": 5, "surcout": 0.10, "delai": 3, "subvention": 0.3}), None),
    "S3c_relocalisation_C27_20pct": (Politique("relocalisation", {"produits": {"CPA_C27": 0.2}, "duree": 5, "surcout": 0.10, "delai": 2}), None),
    "S4_droits_douane_10pct_hors_ue_industrie": (Politique("droits_douane", {"taux": 0.10, "produits": [p for p in M39.table_es().actifs if p.startswith("CPA_C") and p != "CPA_C19"]}), None),
    "S5_rupture_C26_20pct_2ans": (Politique("choc_approvisionnement", {"produit": "CPA_C26", "part_perdue": 0.2, "elasticite_demande": 0.3, "duree": 2}), None),
}
COLS = ["pib_pct", "fbcf_pct", "c_pct", "emploi_milliers", "emploi_industrie_milliers", "m_pct", "x_pct", "co2_combustion_pct",
        "energie_gaz_pct", "energie_electricite_pct", "pc_pct", "px_pct", "recettes_pct", "solde_pib", "dette_pib", "solde_exterieur"]


def main(noms=None):
    t0 = time.time()
    env = G.Environnement.charger(CONF, "part_constante")
    reg = G.regime_lot1("R2")
    ref = G.simuler(env, reg)
    sorties, journaux = {}, {}
    for nom, (pol, apres) in SCENARIOS.items():
        if noms and nom not in noms:
            continue
        r = M39.simuler_politique(env, pol, reg, ref, horizons=HORIZONS, apres=apres)
        sorties[nom] = r["ecarts"]
        journaux[nom] = {k: (v if not isinstance(v, (pd.Series, dict)) or k != "recettes_pt_pib" else {int(a): float(x) for a, x in v.items()})
                         for k, v in r["journal"].items()}
        r["ecarts"].to_csv(OUT / f"d03_{CONF}_{nom}.csv")
        print(f"{nom} ({time.time() - t0:.0f} s)")
        print(r["ecarts"][[c for c in COLS if c in r["ecarts"]]].round(2).T.to_string())
    # tableau de synthèse
    lignes = []
    for nom, e in sorties.items():
        for t in (2028, 2032, 2036, 2046):
            if t in e.index:
                lignes.append({"scenario": nom, "annee": t, **{c: e.loc[t, c] for c in COLS if c in e}})
    syn = pd.DataFrame(lignes).set_index(["scenario", "annee"])
    syn.to_csv(OUT / f"d03_{CONF}_synthese.csv")
    txt = (f"# Chantier D — simulations ({CONF}, regime_lot1(\"R2\"), effort de la référence imposé)\n\n"
           "Écarts à la référence : % (log) pour les volumes et prix, milliers pour l'emploi, points de PIB pour solde et dette, "
           "M€ courants pour le solde extérieur. Énergie et CO2 : intensités de 2022 × volumes simulés (coefficients fixes).\n\n"
           + syn.round(2).to_markdown() + "\n\n## Journaux de traduction\n\n```json\n"
           + json.dumps(journaux, indent=1, ensure_ascii=False, default=lambda o: o if isinstance(o, (int, float, str)) else str(o))[:20000] + "\n```\n")
    (OUT / f"d03_{CONF}_simulations.md").write_text(txt, encoding="utf-8")
    (OUT / f"d03_{CONF}_journaux.json").write_text(json.dumps(journaux, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"terminé en {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[2:] or None)
