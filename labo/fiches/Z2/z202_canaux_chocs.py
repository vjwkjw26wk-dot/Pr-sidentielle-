"""Z2-02 (chantier Z2, 10 déc. 2026) — vitesse de retour à l'équilibre par canal, chocs simples, configuration p13 +
regime_central("R2", "centrale"), règle budgétaire figée (effort de la référence imposé, comme m23.evaluer).

Pour chaque choc, deux lectures :
  * « Z actif » : convention p13 (fermeture intégrale des variantes, ρ = 0,10, en écart à la référence) ;
  * « Z gelé »  : la demande de fermeture est figée à sa valeur de la référence (Exogenes.gel["Z"], option existante
    v0.9, aucune modification de src/) : les variantes ne reviennent à l'équilibre que par les canaux explicites.
En lecture « Z gelé », les canaux explicites sont coupés un à un ou tous sauf un (paramètres alternatifs à partir de
2027, appliqués À LA RÉFÉRENCE ET À LA VARIANTE, de sorte que l'écart mesure le choc dans un modèle sans ce canal) :
  commerce : élasticités-prix des exportations (dlprel) et des importations (dlprel, lprel_1) mises à 0 ;
  phillips : pente salaire-chômage γ = 0 et pente prix-écart de production κ = 0 ;
  taux     : effet du taux réel sur la consommation (PSI_TAUX) et du coût d'usage sur l'investissement (lcu_1) à 0.
Indicateur de retour : écart de chômage au chômage structurel, en écart à la référence, g = (u − u*) − (u − u*)_réf
(la grandeur que la fermeture Z intègre) ; demi-vie = années après le pic jusqu'à |g| < |g_pic|/2 ; part résiduelle
en 2046 = g_2046 / g_pic.
Sorties : resultats/z202_canaux.json (séries) et z202_canaux.md (tableaux)."""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import time

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "labo" / "fiches" / "E")]
import numpy as np
import pandas as pd

import m23_regimes as G
import outils_e as O

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)
CONF = "p13"
DEBUT = 2027
T0 = time.time()

_ENV = {}


def env():
    if "e" not in _ENV:
        _ENV["e"] = G.Environnement.charger(CONF, "part_constante")
    return _ENV["e"]


def regime(chocs_bund=None, chocs_directeur=None):
    reg = copy.deepcopy(G.regime_central("R2", "centrale"))
    if chocs_bund:
        reg.monetaire.chocs_bund = dict(chocs_bund)
    if chocs_directeur:
        reg.monetaire.chocs_directeur = dict(chocs_directeur)
    return reg


def choc_demande_mondiale(rel=0.01, debut=DEBUT):
    def f(mod, ex):
        ex.demande_mondiale = O._serie_depuis(ex.demande_mondiale, debut, lambda t, v: v * (1 + rel))
    return f


def choc_cotisations_pib(pts=-1.0, debut=DEBUT):
    """Cotisations employeurs ± pts point de PIB 2025 (traduction de outils_e.choc_cotisations)."""
    def f(mod, ex):
        pibn = float(mod.macro.pib_cp[2025]) if 2025 in mod.macro.index else float(mod.macro.pib_cp[mod.B])
        O.choc_cotisations(md=pts / 100 * pibn / 1e3, debut=debut)(mod, ex)
    return f


def _rho_bce():
    import m24_monetaire as M24
    return float(M24.parametres()["bce_lissage"])


def chocs():
    rho = _rho_bce()
    fin = 2047
    return {
        "G_+1pt": (O.choc_depense_publique(-1.0), {}),                    # consommation publique +1 pt de PIB
        "cotis_-1pt": (choc_cotisations_pib(-1.0), {}),                   # coin socio-fiscal : −1 pt de PIB
        "bund_+1pt": (lambda mod, ex: None, {"chocs_bund": {t: 1.0 for t in range(DEBUT, fin + 1)}}),
        # taux directeur +1 pt PERMANENT : la règle de la BCE est lissée (i_t = ρ i_{t−1} + … + choc) : choc 1 puis 1 − ρ
        "euribor_+1pt": (lambda mod, ex: None, {"chocs_directeur": {t: (1.0 if t == DEBUT else 1 - rho) for t in range(DEBUT, fin + 1)}}),
        "DM_+1%": (choc_demande_mondiale(0.01), {}),
    }


def preparer(z_gele: bool, coupes: tuple, zref: dict | None):
    """variante_env : appliquée à la référence et à la variante."""
    def f(mod, ex):
        params, alt = {}, {"debut": DEBUT}
        r = {k: e.res.params.copy() for k, e in mod.eq.items()}
        if "commerce" in coupes:
            px, pm = r["exportations"], r["importations"]
            px["dlprel"] = 0.0
            pm["dlprel"] = 0.0
            pm["lprel_1"] = 0.0
            params.update(exportations=px, importations=pm)
        if "phillips" in coupes:
            # γ ≈ 0 (pas exactement 0 : β = γ/λ divise le déplacement WS de u* ; les chocs de coin socio-fiscal, qui
            # déplacent u*, ne sont donc pas simulés sans Phillips — voir main)
            alt["phillips"] = -1e-7
            ex.kappa_prix = 0.0
        if "taux" in coupes:
            pi = r["investissement_snf"]
            pi["lcu_1"] = 0.0
            params["investissement_snf"] = pi
            ex.comportements = {**(ex.comportements or {}), "PSI_TAUX": 0.0}
        if params:
            alt["params"] = params
        if len(alt) > 1:
            ex.parametres_alternatifs = alt
        if z_gele:
            ex.gel = {**(ex.gel or {}), "Z": dict(zref)}
    return f


def ugap(tr, ex_pa):
    """u − u* (points) : u* = 1 − emploi structurel / population active."""
    pa = ex_pa.reindex(tr.index).astype(float)
    us = 100 * (1 - tr.emploi_structurel / pa)
    return tr.chomage - us


def simuler_paire(nom, f, regkw, z_gele, coupes, zref, refs):
    e = env()
    venv = preparer(z_gele, coupes, zref) if (z_gele or coupes) else None
    cle = (z_gele, coupes)
    if cle not in refs:
        refs[cle] = G.simuler(e, regime(), variante_env=venv)
    ref = refs[cle]
    var = G.simuler(e, regime(**regkw), G.Programme(nom, f), effort_impose=ref["effort"], variante_env=venv,
                    ref_traj=ref["trajectoire"])
    return ref["trajectoire"], var["trajectoire"]


def indicateurs(a, b, pa_a, pa_b, base_z):
    g = (ugap(b, pa_b) - ugap(a, pa_a)).loc[DEBUT:]
    d = pd.DataFrame({
        "pib_%": 100 * np.log(b.pib / a.pib), "chomage_pt": b.chomage - a.chomage, "g_pt": ugap(b, pa_b) - ugap(a, pa_a),
        "prix_%": 100 * np.log(b.pc / a.pc), "salaire_reel_%": 100 * np.log((b.salaire / b.pc) / (a.salaire / a.pc)),
        "x_%": 100 * np.log(b.x / a.x), "m_%": 100 * np.log(b.m / a.m), "c_%": 100 * np.log(b.c / a.c),
        "fbcf_%": 100 * np.log(b.fbcf / a.fbcf), "potentiel_%": 100 * np.log(b.pib_potentiel / a.pib_potentiel),
        "solde_ext_pt": 100 * (b.solde_exterieur / b.pib_nominal - a.solde_exterieur / a.pib_nominal),
        "zdev_pib_pct": 100 * (b.supplement_demande_fermeture - a.supplement_demande_fermeture) / base_z,
        "oat_pt": b.mon_oat - a.mon_oat, "credit_snf_pt": b.mon_ecart_credit_entreprises - a.mon_ecart_credit_entreprises,
        "credit_men_pt": b.mon_ecart_credit_menages - a.mon_ecart_credit_menages,
        "dette_pt": b.dette_pib - a.dette_pib,
    }).loc[DEBUT:]
    ga = g.abs()
    tp = int(ga.idxmax())
    pic = float(g[tp])
    apres = ga.loc[tp:]
    sous = apres[apres < abs(pic) / 2]
    demi_vie = (int(sous.index[0]) - tp) if len(sous) else None
    resume = {"annee_pic": tp, "g_pic": pic, "demi_vie_ans": demi_vie, "part_residuelle_2046": float(g[2046] / pic) if pic else None}
    return d, resume


CONFIGS = [
    ("Z actif", False, ()),
    ("Z gelé, tous canaux", True, ()),
    ("Z gelé, sans commerce-prix", True, ("commerce",)),
    ("Z gelé, sans Phillips", True, ("phillips",)),
    ("Z gelé, sans taux", True, ("taux",)),
    ("Z gelé, aucun canal", True, ("commerce", "phillips", "taux")),
    ("Z gelé, commerce-prix seul", True, ("phillips", "taux")),
    ("Z gelé, Phillips seul", True, ("commerce", "taux")),
    ("Z gelé, taux seul", True, ("commerce", "phillips")),
]


def main(selection=None):
    e = env()
    ref0 = G.simuler(e, regime())["trajectoire"]
    zref = ref0.supplement_demande_fermeture.to_dict()
    base_z = float(sum(e.mod.va0) + sum(e.mod.tx0))
    out, refs = {}, {}
    CH = chocs()
    for nom, (f, regkw) in CH.items():
        if selection and nom not in selection:
            continue
        for lib, zg, coupes in CONFIGS:
            if nom.startswith("cotis") and "phillips" in coupes:
                continue
            a, b = simuler_paire(nom, f, regkw, zg, coupes, zref, refs)
            pa = e.R["exogenes"].population_active
            pa_b = pa * (1.0)          # aucun choc de population active ici
            d, rs = indicateurs(a, b, pa, pa_b, base_z)
            out[f"{nom}|{lib}"] = {"resume": rs, "serie": {c: {int(t): float(v) for t, v in d[c].items()} for c in d.columns}}
            print(f"[{time.time() - T0:6.0f} s] {nom:12s} {lib:28s} pic {rs['g_pic']:+.3f} ({rs['annee_pic']}) "
                  f"demi-vie {rs['demi_vie_ans']} résidu 2046 {rs['part_residuelle_2046']:+.2f} | PIB 2031 {d.loc[2031, 'pib_%']:+.2f} "
                  f"2046 {d.loc[2046, 'pib_%']:+.2f} | Zdev 2046 {d.loc[2046, 'zdev_pib_pct']:+.2f}", flush=True)
    (OUT / "z202_canaux.json").write_text(json.dumps(out, indent=0, ensure_ascii=False))
    ecrire_md(out)
    return out


def ecrire_md(out):
    L = ["# Z2-02 — Vitesse de retour à l'équilibre par canal (p13, R2 centrale, règle figée)", "",
         "g = (u − u*) − (u − u*)_réf en points ; demi-vie en années après le pic de |g| (— : pas de demi-retour avant 2046) ;",
         "résidu = g_2046 / g_pic. PIB en % d'écart, Zdev en % du PIB de base.", ""]
    chocs_ = sorted({k.split("|")[0] for k in out}, key=lambda s: list(chocs()).index(s))
    for c in chocs_:
        L += [f"## {c}", "", "| Lecture | pic g (année) | demi-vie | résidu 2046 | PIB 2028 | 2031 | 2036 | 2046 | prix 2036 | X 2036 | M 2036 | Zdev 2031 | Zdev 2046 |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for lib, _, _ in CONFIGS:
            k = f"{c}|{lib}"
            if k not in out:
                continue
            s, r = out[k]["serie"], out[k]["resume"]
            dv = "—" if r["demi_vie_ans"] is None else str(r["demi_vie_ans"])
            L.append(f"| {lib} | {r['g_pic']:+.2f} ({r['annee_pic']}) | {dv} | {r['part_residuelle_2046']:+.2f} | "
                     f"{s['pib_%'][2028]:+.2f} | {s['pib_%'][2031]:+.2f} | {s['pib_%'][2036]:+.2f} | {s['pib_%'][2046]:+.2f} | "
                     f"{s['prix_%'][2036]:+.2f} | {s['x_%'][2036]:+.2f} | {s['m_%'][2036]:+.2f} | {s['zdev_pib_pct'][2031]:+.2f} | {s['zdev_pib_pct'][2046]:+.2f} |")
        L.append("")
    (OUT / "z202_canaux.md").write_text("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
