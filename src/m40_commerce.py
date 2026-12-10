"""Consolidation C (11 déc. 2026) — mécanisme « commerce_v1 » (squelette ; voir labo/fiches/C/PLAN.md).

Un mécanisme corrige ou remplace des équations du cœur M8 par des crochets (m8_modele._crochet) :
    f(valeur_par_defaut, ctx) -> nouvelle valeur
ctx = variables locales de M8 au point d'appel (lecture seule, sauf les dictionnaires d'état A, H, niv, etat et ctx["self"],
où le mécanisme garde ses stocks). Crochets disponibles : dlw (salaire), dn (emploi, par branche b), dp (prix de VA,
par branche), di (investissement, par branche), lcu (coût d'usage), dC (consommation), dX (exportations), dM
(importations), fin_annee (après l'enregistrement de l'année t), decalage_ustar (chômage structurel).
Activation : M8.SPEC["mecanismes"] = ("commerce_v1", ...) (configurations pC* de m23_regimes).
"""
import m8_modele as M8

CROCHETS = {}

M8.MECANISMES["commerce_v1"] = CROCHETS
