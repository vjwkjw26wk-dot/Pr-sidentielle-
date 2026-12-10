"""Chantier Z1 — mission 4 : que remplace Z ? Sensibilité de Zdev (p13) et de la résorption spontanée de l'écart
u − u* (pZ0, sans Z) aux paramètres EXISTANTS des canaux explicites de retour à l'équilibre, sans modifier p13 :
  phillips2   pente de la courbe de salaire (γ) × 2 (jeu « phillips » de M23) — agit aussi sur β = γ/λ, donc divise
              par 2 le déplacement de u* dû au coin et au SMIC (u* = u_base + Σ/(β·ASYM)) ;
  asym1       ASYM_SALAIRES = 1 (pas de rigidité à la baisse ; central 0,5 [L]) — agit aussi sur u* (même raison) ;
  kappa2      pente des prix de VA sur l'écart de production × 2 (KAPPA_PRIX 0,10 → 0,20, haut de la fourchette [L]) ;
  commerce_mesange  élasticités-prix exportations −0,73 (Mésange 2017, LT) et importations 0,35 (Mésange 2017) ;
  commerce_haut     exportations −1,0 (ancienne valeur v1.2) et importations 0,8 (borne haute M7 2009-2019) ;
  psi_taux04  effet du taux réel sur la consommation 0,4 (haut de la fourchette du registre STRUCTURELS) ;
  combine     phillips2 + asym1 + kappa2 + commerce_haut.
Les variantes de commerce s'appliquent dès 2026 (référence du même monde légèrement modifiée, comme p5x).
Sortie : resultats/z1_sensibilites.csv"""
import time
import pandas as pd
import z1_commun as Z
import m23_regimes as G

G.JEUX_PARAMETRES["z1_phillips2"] = {"phillips": 2.0}
G.JEUX_PARAMETRES["z1_kappa2"] = {"kappa_prix": 2.0}
G.JEUX_PARAMETRES["z1_combine"] = {"phillips": 2.0, "kappa_prix": 2.0}


def commerce(ex_x, ex_m):
    def f(mod, ex):
        pe = mod.eq["exportations"].res.params.copy(); pe["dlprel"] = ex_x
        pm = mod.eq["importations"].res.params.copy(); pm["lprel_1"] = -ex_m * -pm["lm_1"]
        ex.parametres_alternatifs = {"debut": 2026, "params": {"exportations": pe, "importations": pm}}
    return f


def comportements(**kw):
    def f(mod, ex):
        ex.comportements = {**(ex.comportements or {}), **kw}
    return f


def compose(*fs):
    def f(mod, ex):
        for g in fs:
            g(mod, ex)
    return f


SENS = {
    "phillips2": dict(parametres="z1_phillips2"),
    "asym1": dict(variante_env=comportements(ASYM_SALAIRES=1.0)),
    "kappa2": dict(parametres="z1_kappa2"),
    "commerce_mesange": dict(variante_env=commerce(-0.73, 0.35)),
    "commerce_haut": dict(variante_env=commerce(-1.0, 0.8)),
    "psi_taux04": dict(structurels={"PSI_TAUX": 0.4}),
    "combine": dict(parametres="z1_combine", variante_env=compose(comportements(ASYM_SALAIRES=1.0), commerce(-1.0, 0.8))),
}

if __name__ == "__main__":
    t0 = time.time()
    progs = Z.programmes()
    rows = []
    for nom, s in SENS.items():
        kw = {k: v for k, v in s.items() if k in ("parametres", "structurels")}
        for conf in ("p13", "pZ0"):
            reg = G.regime_central("R2", "centrale", **kw)
            r, _ = Z.executer(conf, progs, reg=reg, variante_env=s.get("variante_env"), annees=[2031, 2036, 2046],
                              etiquette=conf)
            rows += [dict(sensibilite=nom, **x) for x in r]
            pd.DataFrame(rows).to_csv(Z.OUT / "z1_sensibilites.csv", index=False)
            print(f"[{time.time() - t0:5.0f} s] {nom} {conf}", flush=True)
