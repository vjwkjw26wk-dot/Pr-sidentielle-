"""M30 — Population active : point d'entrée unique (refonte v2, priorité 3 ; lacune IMM-01).

Avant la refonte, trois voies modifiaient `Exogenes.population_active` par ajouts successifs, sans arbitrage commun :
M9 (âge légal, via un rapport appliqué dans `simulateur/executer.py`), M15 (incitations, ajout ad hoc) et M29 (migrations,
ajout de cohortes). La démographie simulée (M1) n'entrait pas : la population active venait de la projection centrale de
l'Insee (`m8_reference.exogenes`).

Principe : la population active d'un scénario est la somme d'une base et de composantes nommées :

    PA_t = PA_base_t + Σ_k Δ_k,t ,   k ∈ {demographie, retraites, participation, migrations, autres}

  - PA_base : population active de la référence calibrée (niveau observé de 2025 × évolution de M9 appliquée à la
    population Insee centrale), inchangée ;
  - demographie : écart dû à une population différente (projection M1 ou variante Insee) × taux d'activité par âge et
    sexe de M9 (observés avant 55 ans, modèle de M9 au-delà, règle de retraite de la référence) ;
  - retraites : écart dû à une règle de retraite différente, appliqué à la population DU SCÉNARIO (population de la
    référence + composante démographique) : l'interaction démographie × retraites est donc comptée ;
  - participation : réponses d'offre de travail (M15) ;
  - migrations : cohortes d'écart de M29 (taux d'activité propres aux immigrés par motif et durée de séjour).

Poser une composante la remplace (pas de cumul accidentel) ; chaque composante est conservée dans
`Exogenes.pa_composantes` pour la restitution et les contrôles (somme = population active, pas de double compte).
Les composantes « demographie » et « migrations » sont exclusives pour une même population : un scénario migratoire passe
soit par M29 (cohortes avec composition), soit par M1 (migrants identiques aux résidents), jamais les deux.

Statuts : taux d'activité par âge < 55 ans [D] (Eurostat lfsa_argan, dernière année observée prolongée [H]) ; modèle des
seniors [E] (M9) ; populations [D] (Insee 2026) ou [H] (scénario).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

COMPOSANTES = ("demographie", "retraites", "participation", "migrations", "autres")
_ACT = {}


def activite():
    """Modèle d'activité par âge de M9 (mis en cache)."""
    if "a" not in _ACT:
        import m9_retraites as R9
        _ACT["a"] = R9.ActiviteSeniors()
    return _ACT["a"]


def taux_par_age(sx: str, t: int, regle: str = "actuelle", ages=range(15, 75)) -> np.ndarray:
    """Taux d'activité par âge simple (15-74 ans), sexe sx ∈ {F, M}."""
    import m9_retraites as R9
    act = activite()
    r = []
    for a0 in range(min(ages), max(ages) + 1, 5):
        a1 = a0 + 4
        if a0 >= 55:
            r.extend(R9.taux_age(np.arange(a0, a1 + 1), t, act.A(sx, t), act.theta[sx], regle, sx))
        else:
            o = act.obs[(act.obs.sexe == sx) & (act.obs.a0 == a0)].set_index("annee").activite
            r.extend([float(o.get(t, o.iloc[-1]))] * 5)
    return np.asarray(r, dtype=float)


def population_active_brute(pop: dict, t: int, regle: str = "actuelle") -> float:
    """Population active 15-74 ans (milliers) pour une population par âge simple {"F": Series/array, "M": ...} (personnes)."""
    tot = 0.0
    for sx in ("F", "M"):
        p = pop[sx]
        p = p.reindex(range(15, 75)).to_numpy(dtype=float) if isinstance(p, pd.Series) else np.asarray(p, dtype=float)[15:75]
        tot += float((p * taux_par_age(sx, t, regle)).sum())
    return tot / 1e3


def population_insee(t: int) -> dict:
    act = activite()
    return {"F": act.pop["F"][t], "M": act.pop["M"][t]}


def facteur_echelle(ex_ref_pa: pd.Series, annee=2025) -> float:
    """Rapport entre la population active de la référence (niveau observé, définition des comptes) et la population
    active 15-74 ans de M9 la même année : les écarts calculés par âge sont mis à l'échelle de la définition du modèle."""
    return float(ex_ref_pa[annee]) / population_active_brute(population_insee(annee), annee)


def poser(ex, nom: str, delta: pd.Series | dict):
    """Pose (remplace) la composante `nom` (milliers, par année) et recalcule ex.population_active."""
    assert nom in COMPOSANTES, nom
    comp = dict(getattr(ex, "pa_composantes", None) or {})
    base = getattr(ex, "pa_base", None)
    if base is None:
        base = ex.population_active.copy()
        ex.pa_base = base
    comp[nom] = pd.Series(delta, dtype=float).reindex(base.index).fillna(0.0)
    if "demographie" in comp and "migrations" in comp:
        assert float(comp["demographie"].abs().sum()) == 0.0 or float(comp["migrations"].abs().sum()) == 0.0, \
            "démographie (M1) et migrations (M29) ne peuvent pas modifier la même population"
    ex.pa_composantes = comp
    ex.population_active = base + sum(comp.values())
    return ex.population_active


def ajouter(ex, nom: str, delta: pd.Series | dict):
    """Ajoute à la composante `nom` (mesures qui se cumulent dans une même catégorie, ex. plusieurs leviers M15)."""
    comp = getattr(ex, "pa_composantes", None) or {}
    prec = comp.get(nom)
    d = pd.Series(delta, dtype=float)
    if prec is not None:
        d = prec.add(d, fill_value=0.0)
    return poser(ex, nom, d)


def delta_demographique(population_scenario, annees, ex_ref_pa: pd.Series, regle="actuelle") -> pd.Series:
    """Écart de population active (milliers, définition du modèle) dû à une population différente de la projection
    centrale de l'Insee. `population_scenario(t)` renvoie {"F": …, "M": …} par âge simple (personnes)."""
    k = facteur_echelle(ex_ref_pa)
    return pd.Series({t: k * (population_active_brute(population_scenario(t), t, regle)
                              - population_active_brute(population_insee(t), t, regle)) for t in annees})


def delta_retraites(annees, regle, regle_ref, ex_ref_pa: pd.Series, population_scenario=None) -> pd.Series:
    """Écart de population active dû à une règle de retraite, appliqué à la population du scénario."""
    k = facteur_echelle(ex_ref_pa)
    pop = population_scenario or population_insee
    return pd.Series({t: k * (population_active_brute(pop(t), t, regle) - population_active_brute(pop(t), t, regle_ref))
                      for t in annees})


def population_variante_insee(nom: str):
    """Population d'une variante publiée de l'Insee (projections 2026), par âge simple et sexe."""
    import insee_projections as ip
    d = ip.charger(nom)
    return lambda t: {"F": d["popF"][t], "M": d["popH"][t]}


def controle(ex) -> float:
    """Écart maximal |PA − base − Σ composantes| (milliers) : doit être nul."""
    comp = getattr(ex, "pa_composantes", None) or {}
    if not comp:
        return 0.0
    return float((ex.population_active - ex.pa_base - sum(comp.values())).abs().max())


# ------------------------------------------------------------------------------------------------------------------
# Dépenses publiques par usager (lacune IMM-03, refonte v2) : une population différente de la projection centrale
# modifie les dépenses d'éducation et de santé, en plus de la population active. Coûts unitaires et profil de santé
# repris de M29 (mêmes sources : DEPP [E], ONDAM [F], profil par âge normalisé [H]).
# ------------------------------------------------------------------------------------------------------------------
TAUX_ETUDES_18_24 = 0.42      # part des 18-24 ans dans l'enseignement supérieur [E : MESR, ordre de grandeur]


def depenses_usagers(population_scenario, annees) -> pd.DataFrame:
    """Écart de dépenses d'éducation et de santé (M€ de 2024) dû à l'écart de population par âge."""
    import m29_migrations as M29
    norme = M29._norme_sante()
    out = {}
    for t in annees:
        ps, pc = population_scenario(t), population_insee(t)
        d = np.zeros(106)
        for sx in ("F", "M"):
            a = ps[sx].reindex(range(106)).fillna(0).to_numpy(dtype=float)
            b = pc[sx].reindex(range(106)).fillna(0).to_numpy(dtype=float)
            d += a - b
        educ = d[3:18].sum() * M29.COUT_ELEVE + d[18:25].sum() * TAUX_ETUDES_18_24 * M29.COUT_ETUDIANT
        sante = sum(d[a0:a1].sum() * M29.SANTE_MOYENNE * norme * k for a0, a1, k in M29.SANTE_PROFIL)
        out[t] = {"education_Meur": educ / 1e6, "sante_Meur": sante / 1e6}
    return pd.DataFrame(out).T


def appliquer_depenses(mod, ex, env, dep_Meur: pd.Series):
    """Ajoute à la consommation publique (volume) une dépense exprimée en M€ de 2024, indexée sur le PIB nominal par
    habitant de la référence (même conversion que M29)."""
    import m29_migrations as M29
    ref = env.reference
    pop = M29._population_reference()
    idx = (ref.pib_nominal / pop.reindex(ref.index).interpolate().ffill()) / (float(ref.pib_nominal[M29.BASE]) / float(pop[M29.BASE]))
    deflateur = ref.pib_nominal / ref.pib
    g_part = mod.T.Fd.loc[mod.P, ["P3_S13", "P3_S15"]].values.sum() + mod.T.Fm.loc[mod.P, ["P3_S13", "P3_S15"]].values.sum()
    B = mod.B
    cp = ex.conso_publique.copy()
    cp_B = float(cp[B])
    defl_B = float(mod.macro.pib_cp[B]) / float(mod.macro.pib[B])
    for t in cp.index:
        if t not in dep_Meur.index or t < 2026:
            continue
        nominal = float(dep_Meur[t]) * float(idx.get(t, 1.0))
        cp[t] = cp[t] + cp_B * (nominal / (float(deflateur[t]) / defl_B)) / g_part
    ex.conso_publique = cp
