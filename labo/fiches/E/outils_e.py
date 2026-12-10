"""Chantier E — outils communs (audit de cohérence macroéconomique, configuration p8 + regime_lot1("R2")).

Aucune modification de src/ : les chocs sont des Programmes (fonctions qui modifient une copie des exogènes) évalués
comme dans m23.evaluer (règle budgétaire figée : effort de la référence imposé ; fermeture en écart à la référence).
"""
from __future__ import annotations

import copy
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
if str(R / "src") not in sys.path:
    sys.path.insert(0, str(R / "src"))

import numpy as np
import pandas as pd

import m23_regimes as G
import m8_modele as M8

DEBUT = 2027
_ENV, _REF = {}, {}


def env(conf="p8", convention="part_constante"):
    k = (conf, convention)
    if k not in _ENV:
        _ENV[k] = G.Environnement.charger(conf, convention)
    return _ENV[k]


def regime(code="R2"):
    return G.regime_lot1(code)


def reference(conf="p8", code="R2"):
    k = (conf, code)
    if k not in _REF:
        _REF[k] = G.simuler(env(conf), regime(code))
    return _REF[k]


def evaluer(appliquer, conf="p8", code="R2", reg_var=None, nom="choc"):
    """Δ = Y(E, R, P) − Y(E, R, ∅), règle figée (comme m23.evaluer). `reg_var` : régime de la variante (chocs monétaires)."""
    e = env(conf)
    ref = reference(conf, code)
    reg = reg_var or regime(code)
    impose = ref["effort"] if reg.budgetaire.mode == "figee" else None
    var = G.simuler(e, reg, G.Programme(nom, appliquer), effort_impose=impose, ref_traj=ref["trajectoire"])
    return ref["trajectoire"], var["trajectoire"]


def ecarts(a, b, annees=(2027, 2028, 2031, 2036, 2046)):
    """Tableau d'écarts usuels variante − référence."""
    d = pd.DataFrame({
        "pib_%": 100 * (b.pib / a.pib - 1),
        "prix_conso_%": 100 * (b.pc / a.pc - 1),
        "salaire_reel_%": 100 * ((b.salaire / b.pc) / (a.salaire / a.pc) - 1),
        "emploi_k": b.emploi - a.emploi,
        "chomage_pt": b.chomage - a.chomage,
        "solde_pib_pt": b.solde_pib - a.solde_pib,
        "solde_primaire_pt": b.solde_primaire_pib - a.solde_primaire_pib,
        "dette_pib_pt": b.dette_pib - a.dette_pib,
        "dette_Md€": (b.dette - a.dette) / 1e3,
        "solde_ext_pt": 100 * (b.solde_exterieur / b.pib_nominal - a.solde_exterieur / a.pib_nominal),
        "potentiel_%": 100 * (b.pib_potentiel / a.pib_potentiel - 1),
        "oat_pt": b.mon_oat - a.mon_oat,
    })
    return d.loc[[t for t in annees if t in d.index]]


def ecart_avant(a, b, debut=DEBUT):
    """Écart absolu maximal (toutes colonnes numériques) avant la mesure : doit être exactement nul."""
    num = [c for c in a.columns if c in b.columns and np.issubdtype(a[c].dtype, np.number)]
    x = (a.loc[a.index < debut, num] - b.loc[b.index < debut, num]).abs()
    return float(np.nanmax(x.values)) if x.size else 0.0


# ------------------------------------------------------------------------------------------------------- chocs simples
def _serie_depuis(s, debut, f):
    s = s.copy().astype(float)
    for t in s.index:
        if t >= debut:
            s[t] = f(t, s[t])
    return s


def _niveau(ex, cle, debut, val, fin=2060):
    niv = dict(ex.niveaux or {})
    s = niv.get(cle)
    s = s.copy() if isinstance(s, pd.Series) else pd.Series(dtype=float)
    for t in range(debut, fin + 1):
        s[t] = float(s.get(t, 0.0)) + val
    niv[cle] = s.sort_index()
    ex.niveaux = niv


def choc_depense_publique(pts=1.0, debut=DEBUT):
    """Consommation publique en volume −pts point de PIB (part de base), permanente."""
    def f(mod, ex):
        part_g = float(mod.macro.g_cp[mod.B] / mod.macro.pib_cp[mod.B])
        ex.conso_publique = _serie_depuis(ex.conso_publique, debut, lambda t, v: v * (1 - pts / 100 / part_g))
    return f


def choc_tva(pts=1.0, debut=DEBUT, repercussion=0.9):
    """Impôts sur les produits +pts point de PIB (même traduction que la règle budgétaire de M23)."""
    def f(mod, ex):
        B = mod.B
        part_d2 = float(mod.apu.d2rec[B] / mod.macro.pib_cp[B]); part_c = float(mod.macro.c_cp[B] / mod.macro.pib_cp[B])
        _niveau(ex, "impots_produits", debut, pts / 100 / part_d2)
        _niveau(ex, "prix_conso", debut, repercussion * pts / 100 / part_c)
    return f


def choc_cotisations(md=10.0, debut=DEBUT):
    """Cotisations des employeurs +md Md€ (traduction de simulateur/executer.py, marché du travail « ws »)."""
    def f(mod, ex):
        import m31_marche_travail as M31
        A0 = 2025 if 2025 in mod.men.index else mod.B
        d1, d61 = float(mod.men.d1[A0]), float(mod.men.d61[A0])
        d1_m = d1 - float(mod.apu.d1pay[A0])
        cs = ex.choc_salaire.copy() if ex.choc_salaire is not None else pd.Series(dtype=float)
        cs[debut] = float(cs.get(debut, 0.0)) + float(np.log1p(md * 1e3 / d1_m))
        ex.choc_salaire = cs.sort_index()
        _niveau(ex, "coin_socio_fiscal", debut, M31.coin_cotisations_employeurs(md * 1e3, d1_m))
        base = ex.taux_cotisations if ex.taux_cotisations is not None else pd.Series(dtype=float)
        ex.taux_cotisations = pd.Series({a: float(base.get(a, 1.0)) * ((1 + md * 1e3 / d61) if a >= debut else 1.0)
                                         for a in ex.population_active.index})
    return f


def choc_petrole(hausse=0.5, debut=DEBUT, produits=("CPA_B", "CPA_C19")):
    """Prix d'importation du pétrole brut et raffiné ×(1 + hausse), permanent."""
    def f(mod, ex):
        pm = ex.prix_import.copy()
        for p in produits:
            if p in pm.columns:
                pm.loc[pm.index >= debut, p] *= (1 + hausse)
        ex.prix_import = pm
    return f


def choc_productivite(niveau=0.01, debut=DEBUT):
    """Productivité par tête des branches : +niveau (log) une fois pour toutes en `debut`."""
    def f(mod, ex):
        s = ex.productivite.copy() if ex.productivite is not None else pd.Series(dtype=float)
        s[debut] = float(s.get(debut, 0.0)) + niveau
        ex.productivite = s.sort_index()
    return f


def choc_population_active(rel=0.01, debut=DEBUT):
    def f(mod, ex):
        ex.population_active = _serie_depuis(ex.population_active, debut, lambda t, v: v * (1 + rel))
    return f


def regime_choc_taux(code="R2", pts=1.0, debut=DEBUT, fin=2047):
    """Régime lot 1 avec un choc permanent de +pts sur le Bund (donc l'OAT) à partir de `debut`."""
    reg = copy.deepcopy(regime(code))
    reg.monetaire.chocs_bund = {t: pts for t in range(debut, fin + 1)}
    return reg


CHOCS = {
    "depense_publique_-1pt": (choc_depense_publique(1.0), None),
    "tva_+1pt": (choc_tva(1.0), None),
    "cotisations_+10Md": (choc_cotisations(10.0), None),
    "taux_+1pt": (lambda mod, ex: None, "taux"),
    "petrole_+50%": (choc_petrole(0.5), None),
    "productivite_+1%": (choc_productivite(0.01), None),
    "population_active_+1%": (choc_population_active(0.01), None),
}


def evaluer_choc(nom, conf="p8", code="R2"):
    f, reg = CHOCS[nom]
    reg_var = regime_choc_taux(code) if reg == "taux" else None
    return evaluer(f, conf, code, reg_var=reg_var, nom=nom)
