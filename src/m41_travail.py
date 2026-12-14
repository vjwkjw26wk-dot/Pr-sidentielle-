"""Consolidation C (11 déc. 2026) — mécanisme « travail_v1 » (chantier C2 ; voir labo/fiches/C/PLAN.md et
labo/fiches/C2/RAPPORT.md).

Un mécanisme corrige ou remplace des équations du cœur M8 par des crochets (m8_modele._crochet) :
    f(valeur_par_defaut, ctx) -> nouvelle valeur
ctx = variables locales de M8 au point d'appel (lecture seule, sauf les dictionnaires d'état A, H, niv, etat et ctx["self"],
où le mécanisme garde ses stocks). Crochets disponibles : dlw (salaire), dn (emploi, par branche b), dp (prix de VA,
par branche), di (investissement, par branche), lcu (coût d'usage), dC (consommation), dX (exportations), dM
(importations), fin_annee (après l'enregistrement de l'année t), decalage_ustar (chômage structurel).
Activation : M8.SPEC["mecanismes"] = ("travail_v1", ...) (configurations pC* de m23_regimes).

travail_v1 — équations (notations de M8 ; u en points, logs) :

1. Chômage structurel endogène SYMÉTRIQUE (crochet decalage_ustar, Z2-09) :
       u*_t = u_b,t + Σ_t / β,      Σ = σ_W · coin + smic_ws (M8._deplacement_ws),   β = γ / λ_w (M8.beta_ws, 0,018)
   au lieu de Σ / (β · ASYM) dans le cœur : l'asymétrie des salaires est une propriété de la DYNAMIQUE (vitesse de baisse
   des salaires au-dessus de u*), pas de l'équilibre ; l'équation de salaire du cœur, à l'équilibre, ne cible Σ/(β·ASYM)
   que si u > u_b, si bien que pour Σ < 0 la fermeture Z visait un u* deux fois trop bas (Z2-09).

2. Courbe de Phillips sur l'écart au chômage structurel ENDOGÈNE (crochet dlw) :
   cœur :      Δln w = … + γ · a(u₋₁ − u_b) · (u₋₁ − u_b) + λ_w [ln w − ln pc − ln prod − Σ]₋₁ + …
   travail_v1 : Δln w = … + γ · a(u₋₁ − u*) · (u₋₁ − u*)  + λ_w [ln w − ln pc − ln prod]₋₁ + …
   a(x) = ASYM_SALAIRES si x > 0, 1 sinon. Les deux formes sont IDENTIQUES sans asymétrie (γ(u − u*) = γ(u − u_b) − λ_w Σ) ;
   elles ne diffèrent que par le point de rupture de l'asymétrie (u* au lieu de u_b). Σ quitte le terme de rappel pour
   passer par u* (pas de double compte). γ, λ_w : inchangés (W4, β = 0,018 [L Mésange 2017]) ; la pente γ n'est pas
   identifiable sur données françaises annuelles 1997-2024 (signe positif, non significatif : labo/fiches/C2).

   Rigidité à la baisse (PARAMS["asymetrie"] = "nominale") : la pente γ est SYMÉTRIQUE autour de u* (Mésange 2017) ;
   seule une baisse NOMINALE du salaire notionnel est amortie (× ASYM_SALAIRES = 0,5), ce qui est la rigidité documentée
   (rigidité nominale à la baisse ; en France le salaire moyen par tête marchand n'a baissé qu'en 2020 sur 1996-2024).
   Le cœur appliquait la demi-pente dès que u > u_b, y compris quand les salaires nominaux croissent de 2-3 %/an : comme
   la référence R2 est au-dessus de u* sur tout l'horizon (8,5-10 % contre 7 %), toutes les variantes y subissaient une
   pente salariale effective moitié de celle de Mésange.

3. Prix : la tension du marché du travail passe aux prix par le coût salarial unitaire (équation des prix de VA du cœur,
   transmission 0,72 à court terme, frontière à long terme) ; le crochet dp n'est PAS utilisé (aucune estimation
   française d'un effet direct du chômage ou des tensions sur les prix : tucd 0,002 ± 0,001, Z2 ; κ reste [L]).

Toutes les options sont dans PARAMS ; PARAMS_NEUTRES rend le mécanisme sans effet (tests d'identité).
"""
import numpy as np

import m7_equations as E
import m8_modele as M8

PARAMS = {
    "ustar_symetrique": True,     # 1. u* = u_b + Σ/β [L Mésange 2017 : u* −1,51 pt pour −1 pt de PIB de cotisations]
    "phillips_ustar": True,       # 2. pression salariale sur u − u* endogène, asymétrie autour de u*  [H, Z2-09]
    "asymetrie": "nominale",      # 2b. "ecart" : pente × ASYM quand u > u* (forme du cœur, autour de u*) ; "nominale" :
                                  #   rigidité nominale à la baisse au sens de la littérature (la pente est symétrique ;
                                  #   seule une baisse NOMINALE du salaire notionnel est amortie, × ASYM) [L, voir RAPPORT]
}
PARAMS_NEUTRES = {"ustar_symetrique": False, "phillips_ustar": False, "asymetrie": "ecart"}


def _asym(ex, x):
    return M8._par(ex, "ASYM_SALAIRES") if x > 0 else 1.0


def _regle():
    """D1 (11 déc. 2026) : règle de rigidité salariale choisie par la configuration (M8.SPEC["travail_regle"]) :
    "nominale" (défaut, pC5) ; "ecart" (demi-pente quand u > u*, forme du cœur autour de u*) ; "aucune" (pente
    symétrique, sans rigidité : isole la réaction aux tensions) ; "p13" (règle du cœur, mécanisme neutralisé)."""
    return M8.SPEC.get("travail_regle") or PARAMS["asymetrie"]


def decalage_ustar(d, ctx):
    """u* symétrique : Σ/β au lieu de Σ/(β·ASYM)."""
    if not PARAMS["ustar_symetrique"] or _regle() == "p13":
        return d
    self, ex, t = ctx["self"], ctx["ex"], ctx["t"]
    if not M8.SPEC.get("ustar_asymetrie", True):
        return d
    return self._deplacement_ws(ex, t) / self.beta_ws()


def dlw(v, ctx):
    """Courbe de salaire (Phillips autour de u*) + dérive de la norme salariale (mandat Z2, défaut inactif)."""
    v = _dlw_base(v, ctx)
    nu = float(M8.SPEC.get("convergence_nu") or 0.0)
    if not nu:
        return v
    # Mandat Z2 (14 déc. 2026) : propriété NAIRU. Tant que u₋₁ ≠ u*_t, la norme salariale de long terme dérive :
    # D_t = D_{t-1} − ν (u₋₁ − u*_t) (log, ν par point et par an) ; terme de rappel λ_w (ln w − cible − D) ⇒ −λ_w D_t.
    # Sans dérive (ν = 0), un écart persistant ne produit qu'un déplacement BORNÉ du salaire réel (γ/λ_w).
    self, ex, t = ctx["self"], ctx["ex"], ctx["t"]
    if t < DEBUT_DERIVE:          # années observées et calées (≤ 2026) inchangées
        return v
    d = getattr(ex, "_derive_salaire", None)
    if d is None:
        d = ex._derive_salaire = {}
    if t not in d:
        d[t] = d.get(t - 1, 0.0) - nu * (ctx["u_prev"] - self.u_star_courant(t))
    return v - ctx["lam_w"] * d[t]


DEBUT_DERIVE = 2027


def _dlw_base(v, ctx):
    """Phillips sur u₋₁ − u*_t (u* endogène) ; Σ retiré du terme de rappel (il passe par u*)."""
    if not PARAMS["phillips_ustar"] or _regle() == "p13":
        return v
    self, ex, t = ctx["self"], ctx["ex"], ctx["t"]
    ugap, u_prev, lam_w = ctx["ugap"], ctx["u_prev"], ctx["lam_w"]
    g = u_prev - self.u_star_courant(t)
    sig = self._deplacement_ws(ex, t)
    if _regle() == "aucune":
        return v - E.PHILLIPS * ugap * _asym(ex, ugap) + E.PHILLIPS * g + lam_w * sig
    if _regle() == "nominale":
        v = v - E.PHILLIPS * ugap * _asym(ex, ugap) + E.PHILLIPS * g + lam_w * sig
        return v * M8._par(ex, "ASYM_SALAIRES") if v < 0 else v
    return v - E.PHILLIPS * ugap * _asym(ex, ugap) + E.PHILLIPS * g * _asym(ex, g) + lam_w * sig


CROCHETS = {"decalage_ustar": decalage_ustar, "dlw": dlw}

M8.MECANISMES["travail_v1"] = CROCHETS
