"""M28 (v1.2) — Cas types de ménages calculés avec OpenFisca-France (législation 2026).

1. Sortie du RSA vers l'emploi : revenu disponible d'une personne qui reprend un emploi (salaire net, RSA perdu,
   prime d'activité, aide au logement, impôt sur le revenu, frais de reprise d'activité) — mesure H08 d'Horizons.
2. Fonctions élémentaires réutilisées par l'étude du couple (phase9/menage.py) : salaire net et net imposable selon
   la catégorie de salarié.
Les frais de reprise d'activité sont une hypothèse [H] (transport et frais divers), signalée comme telle.
"""
from __future__ import annotations

import functools

import pandas as pd
from openfisca_core.simulation_builder import SimulationBuilder
from openfisca_france import FranceTaxBenefitSystem

ANNEE = 2026
MOIS = f"{ANNEE}-06"
SMIC_BRUT_MENSUEL_2026 = 12.02 * 151.67          # SMIC horaire au 1er janvier 2026 (D)
FRAIS_REPRISE = {"temps plein": 120.0, "mi-temps": 80.0}   # €/mois [H] : transport, repas, garde éventuelle exclue
LOYER, ZONE = 500.0, "zone_2"                       # [H] logement locatif du secteur libre, agglomération moyenne


@functools.lru_cache(maxsize=1)
def tbs():
    return FranceTaxBenefitSystem()


def _mois(annee=ANNEE):
    return [f"{annee}-{m:02d}" for m in range(1, 13)]


def simuler_personne(brut_mensuel: float, enfants: int = 0, loyer: float = LOYER, categorie="prive_non_cadre",
                     variables=("salaire_net", "rsa", "ppa", "aide_logement", "impot_revenu_restant_a_payer")) -> dict:
    """Personne seule (35 ans), éventuellement avec enfants, locataire. Revenus constants sur l'année. €/mois."""
    T = tbs()
    sal = {m: brut_mensuel for m in _mois(ANNEE - 1) + _mois(ANNEE)}
    ind = {"a": {"date_naissance": {"ETERNITY": "1991-01-01"}, "salaire_de_base": sal,
                 "categorie_salarie": {m: (categorie if brut_mensuel > 0 else "non_pertinent") for m in sal},
                 "contrat_de_travail": {m: ("temps_plein" if brut_mensuel >= SMIC_BRUT_MENSUEL_2026 * 0.99 else
                                            ("temps_partiel" if brut_mensuel > 0 else "sans_objet")) for m in sal},
                 "heures_remunerees_volume": {m: (min(151.67, 151.67 * brut_mensuel / SMIC_BRUT_MENSUEL_2026) if brut_mensuel > 0 else 0) for m in sal}}}
    enf = []
    for k in range(enfants):
        ind[f"e{k}"] = {"date_naissance": {"ETERNITY": f"{2018 - 2 * k}-01-01"}}
        enf.append(f"e{k}")
    sit = {"individus": ind,
           "foyers_fiscaux": {"f": {"declarants": ["a"], "personnes_a_charge": enf}},
           "menages": {"m": {"personne_de_reference": ["a"], "enfants": enf, "loyer": {m: loyer for m in _mois()},
                             "statut_occupation_logement": {m: "locataire_vide" for m in _mois()},
                             "zone_apl": {m: ZONE for m in _mois()}}},
           "familles": {"fa": {"parents": ["a"], "enfants": enf}}}
    sim = SimulationBuilder().build_from_entities(T, sit)
    out = {}
    for v in variables:
        if v == "impot_revenu_restant_a_payer":
            out["impot_revenu"] = -float(sim.calculate(v, str(ANNEE))[0]) / 12   # payé au titre des revenus de l'année
        elif v == "salaire_net":
            out[v] = float(sim.calculate_add(v, MOIS)[0])
        else:
            out[v] = float(sim.calculate_add(v, MOIS)[0])
    return out


def sortie_rsa(enfants: int = 0) -> pd.DataFrame:
    """Revenu disponible mensuel : au RSA sans emploi, puis reprise d'emploi au SMIC (mi-temps, temps plein) et à
    1,2 SMIC. Le passage de l'allocation à l'emploi n'est pas une perte sèche : la prime d'activité et l'aide au
    logement compensent une partie du RSA perdu."""
    cas = {"au RSA, sans emploi": (0.0, None), "SMIC mi-temps": (SMIC_BRUT_MENSUEL_2026 / 2, "mi-temps"),
           "SMIC temps plein": (SMIC_BRUT_MENSUEL_2026, "temps plein"), "1,2 SMIC temps plein": (1.2 * SMIC_BRUT_MENSUEL_2026, "temps plein")}
    rows = []
    for nom, (brut, frais) in cas.items():
        r = simuler_personne(brut, enfants)
        rd = r["salaire_net"] + r["rsa"] + r["ppa"] + r["aide_logement"] - r["impot_revenu"]
        f = FRAIS_REPRISE.get(frais, 0.0)
        rows.append({"situation": nom, "salaire net": r["salaire_net"], "RSA": r["rsa"], "prime d'activité": r["ppa"],
                     "aide au logement": r["aide_logement"], "impôt sur le revenu": r["impot_revenu"],
                     "revenu disponible": rd, "frais de reprise [H]": f, "revenu disponible net de frais": rd - f})
    d = pd.DataFrame(rows).set_index("situation")
    base = d.loc["au RSA, sans emploi", "revenu disponible net de frais"]
    d["gain mensuel net de frais"] = d["revenu disponible net de frais"] - base
    d["taux marginal implicite (%)"] = 100 * (1 - d["gain mensuel net de frais"] / d["salaire net"].where(d["salaire net"] > 0))
    return d


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(sortie_rsa(0).round(0))
    print(sortie_rsa(1).round(0))
