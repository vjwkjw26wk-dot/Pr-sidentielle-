"""Option du banc (V2-04) : paramètres de retraite de la version précédente de p5 (k = 0,89 descriptif, transmission 1,
valeur ajoutée des seniors non comptée, substitution hors ARE nulle) — sert à isoler l'effet du nouveau calibrage."""
import m31_marche_travail as M31


def preparer(env, env_h):
    M31.RETRAITE.update(k_relevement=0.89, transmission=1.0, va_seniors=None, substitution_hors_are=0.0,
                        k_abaissement=0.89, remplacement_abaissement=0.0)
    env.R["exogenes"].va_seniors = None
