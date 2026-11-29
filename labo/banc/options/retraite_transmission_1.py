"""Option du banc (V2-04) : transmission âge légal → âge effectif = 1 (M9 brut) au lieu de 0,6 ; autres paramètres
de M31.RETRAITE inchangés."""
import m31_marche_travail as M31


def preparer(env, env_h):
    M31.RETRAITE["transmission"] = 1.0
