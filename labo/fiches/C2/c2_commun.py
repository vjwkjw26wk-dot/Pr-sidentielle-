"""C2 (marché du travail) — outils : environnements pC1 / pC2 avec Z actif ou neutralisé, chocs simples, indicateurs du
marché du travail (u − u* en écart à la référence du même monde) et profils de Mésange 2017.

Convention : l'environnement est chargé une fois (référence calibrée en cache) ; les variantes de configuration sont
obtenues en modifiant `env.spec` (rétabli dans M8.SPEC par `env.activer()` à chaque simulation). `m23` n'est pas modifié.
"""
import pathlib, sys
H = pathlib.Path(__file__).resolve()
sys.path[:0] = [str(H.parents[1] / "C")]
from c_commun import *  # noqa: F401,F403  (G, P, np, pd, CHOCS, programmes, indicateurs, reference, residu)
import m8_modele as M8
import m41_travail as T  # noqa: F401  (enregistre le mécanisme travail_v1)

OUT2 = H.parent / "resultats"
OUT2.mkdir(exist_ok=True)

# Profils de Mésange 2017 (Insee, document de travail G2017/04 ; normalisation et valeurs reprises de
# labo/banc/rapports/refonte_v2.md) : horizons 1, 5, 10, 19 ans (19 = long terme), écart à la référence [L]
MESANGE = {
    "population_active_-1%": {"PIB_%": (-0.04, -0.23, None, -0.88)},
    "cotisations_-1ptPIB": {"PIB_%": (0.20, 0.97, 1.29, 1.73), "chomage_pt": (-0.35, -1.32, -1.33, -1.51)},
}

_ENV = {}


def environnement(conf="pC1"):
    if conf not in _ENV:
        _ENV[conf] = G.Environnement.charger(conf, "part_constante")
    return _ENV[conf]


def configurer(env, mecanismes=(), z="z"):
    """Configuration de travail : mécanismes actifs et fermeture des variantes (z = "z" actif, "aucune" = neutralisée)."""
    env.spec = {**env.spec, "mecanismes": tuple(mecanismes), "fermeture_variantes": z}
    if mecanismes:
        G._mecanismes(*mecanismes)
    return env


def ustar(env, traj):
    """u* endogène de chaque année d'une trajectoire : 100 (1 − N*/PA) avec N* = emploi_structurel."""
    pa = traj.emploi / (1 - traj.chomage / 100)
    return 100 * (1 - traj.emploi_structurel / pa)


def evaluer_chocs(env, chocs=None, annees=None, reg=None):
    """Référence R2 (effort de la référence imposé aux variantes) et chocs simples ; renvoie (référence, {nom: traj})."""
    reg = reg or G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    out = {}
    for nom, f in (chocs or CHOCS).items():
        pg = f if isinstance(f, G.Programme) else G.Programme(nom, f, nom)
        out[nom] = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    return b, out


def profil(env, a, b, t):
    """Indicateurs d'un choc (écart à la référence) l'année t, dont l'écart g = (u − u*) − (u − u*)_réf."""
    d = indicateurs(a, b, t)
    ua, ub = ustar(env, a), ustar(env, b)
    d["ustar_pt"] = ua[t] - ub[t]
    d["g_pt"] = (a.chomage[t] - ua[t]) - (b.chomage[t] - ub[t])
    d["pva_vs_pm_%"] = 100 * (np.log(a.pc[t] / b.pc[t]))
    return d
