"""M43 — Niveau de vie élargi par décile (lot 4, 13 déc. 2026).

Ajoute à l'effet monétaire des programmes la variation des services publics individualisables et collectifs reçus
par les ménages, par décile de niveau de vie, à partir des trajectoires de M8 (variante et référence) et des mesures
de la traduction. Données et méthode : labo/fiches/L4/NOTE_niveau_de_vie_elargi.md (Insee Analyses n° 118, comptes
nationaux distribués 2023 ; clés d'usage observé pour l'enseignement et le logement, consommation moyenne pour la
santé, hypothèses de l'Insee pour l'action sociale, la culture et les dépenses collectives).

Conventions [H, documentées dans la note] :
- valorisation en VOLUME au coût de base : la rémunération publique est déflatée par l'indice de salaire public (une
  hausse du point d'indice n'est pas un supplément de service ; elle est comptée dans le revenu des agents), les
  autres consommations par le prix à la consommation ;
- dépenses affectées par la traduction (`depense_fonction` : éducation, santé, autres) imputées à leur fonction ;
  le reste de la variation (effort de la règle budgétaire, emploi public, autres mesures) selon la structure 2023 :
  64,6 % individualisable (santé 50,3 %, enseignement 26,0 %, protection sociale 18,6 %, culture 5,1 %), 35,4 %
  collective (par unité de consommation, uniforme) ;
- aides au logement exclues (déjà dans la microsimulation M10, double compte sinon) ;
- euros de 2023 par unité de consommation (UC), puis rapportés au niveau de vie élargi de base du décile.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
FICHIER = RACINE / "labo" / "fiches" / "L4" / "services_publics_deciles.csv"
G_2023 = 682.1e3          # consommation finale des APU 2023, M€ (Eurostat gov_10a_main) [D]
PART_INDIV = 0.646        # [D]
PI_F = {"sante": 0.503, "enseignement": 0.260, "action_sociale": 0.186, "culture_loisirs": 0.051}   # [D] COFOG P31 2023
FONCTION_MESURE = {"santé": "sante", "éducation": "enseignement", "autres": None}


def cles():
    """Parts par décile (somme 1) et UC par décile pour chaque fonction ; UC déduites de masse / montant par UC."""
    d = pd.read_csv(FICHIER)
    d = d[d.decile.astype(str).str.fullmatch(r"\d+") & (d.annee == 2023)].copy()
    d["decile"] = d.decile.astype(int)
    out = {}
    for f in list(PI_F) + ["depenses_collectives", "total_individualisable"]:
        x = d[d.fonction == f].drop_duplicates("decile").set_index("decile").sort_index()
        if len(x) == 10:
            out[f] = x[["montant_euros_par_uc", "part_de_la_masse"]].astype(float)
    return out


def variation_volume(a, b, t):
    """Variation de la consommation publique en volume (M€ de 2023), variante a contre référence b, année t."""
    def vol(x, s):
        return float(x.fp_remunerations_publiques[s] / x.salaire_public_idx[s] + x.fp_conso_publique_hors_remun[s] / x.pc[s])
    return G_2023 * (vol(a, t) / vol(b, t) - 1)


def services_par_decile(a, b, t, curseurs=(), deflateur_2025_2023=1.07):
    """Variation des services publics reçus, € de 2023 par UC, par décile et par fonction (DataFrame 10 × fonctions)."""
    K = cles()
    dG = variation_volume(a, b, t)
    affecte = {}
    for c in curseurs:
        if c[0] == "depense_fonction" and isinstance(c[1], dict) and t >= int(c[2]):
            f = FONCTION_MESURE.get(c[1].get("fonction"))
            if f:
                affecte[f] = affecte.get(f, 0.0) + float(c[1]["md"]) * 1e3 / deflateur_2025_2023
    reste = dG - sum(affecte.values())
    dG_f = {f: PART_INDIV * reste * p + affecte.get(f, 0.0) for f, p in PI_F.items()}
    dG_f["depenses_collectives"] = (1 - PART_INDIV) * reste
    res = {}
    for f, v in dG_f.items():
        k = K.get(f)
        if k is not None:
            res[f] = v * 1e6 * k.part_de_la_masse / unites_consommation()
    return pd.DataFrame(res)


def unites_consommation():
    """UC par décile (2023), déduites de la masse de santé et du montant par UC (≈ 4,7 millions par décile)."""
    k = cles()["sante"]
    return k.part_de_la_masse * MASSES["sante"] / k.montant_euros_par_uc


MASSES = {"sante": 209.4e9, "enseignement": 128.1e9, "action_sociale": 80.8e9, "culture_loisirs": 52.6e9,
          "depenses_collectives": 241.5e9}     # Md€ 2023, Insee Analyses n° 118 [D]




def niveau_vie_elargi_base():
    """Niveau de vie élargi de base par décile (€ par UC, 2023) : services individualisables + collectifs ; le niveau
    de vie monétaire vient de la note (tableau 1.2) s'il y figure, sinon n'est pas ajouté."""
    K = cles()
    s = K["total_individualisable"].montant_euros_par_uc if "total_individualisable" in K else 0.0
    c = K["depenses_collectives"].montant_euros_par_uc if "depenses_collectives" in K else 0.0
    return s + c
