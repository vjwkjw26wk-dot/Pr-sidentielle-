"""Chantier P (L1-09) — décomposition de l'écart M9 − COR et effet des corrections proposées.

Pour chaque variante d'options de M9 (cumulées, puis une à une) : M9 recalé (2015) puis évalué avec les prix et
salaires de la référence p10 ; croissance des retraités, de la pension moyenne réelle et de la masse réelle ; flux
d'entrées et de sorties ; pension des entrants rapportée au stock ; rétropolation 2010-2024 (prix et salaires
observés) ; dette publique 2036 de la référence p10, régime R0 à taux exogènes, la masse des pensions remplaçant celle
de la référence par le même canal que le calage (m8_reference.ajust_pensions).

Usage : python3 labo/fiches/P/p_decomposition.py   (≈ 3 min ; écrit resultats/p_decomposition.{json,md})
"""
from __future__ import annotations

import copy
import json
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from p_commun import *  # noqa: F401,F403,E402
import m8_reference as RF  # noqa: E402
import m23_regimes as G  # noqa: E402

PERIODES = ((2025, 2030), (2030, 2036), (2025, 2036), (2030, 2045))
VARIANTES = [  # (code, libellé, options cumulées)
    ("V0", "référence p10", {}),
    ("V1", "+ P1 prix observés 2023-2025", {"PRIX_OBSERVES_REFERENCE": True}),
    ("V2", "+ P2 liquidation suit l'AOD et la durée", {"LIQUIDATION_AOD_INTEGRALE": True}),
    ("V3", "+ P3 lissage infra-annuel", {"LISSAGE_GENERATION": True}),
    ("V4", "+ P4 régimes en points depuis 1996", {"ANNEE_DEBUT_POINTS": 1996}),
    ("V5", "+ P5 montée en charge des 25 ans", {"PHASE_25_ANS": True}),
    ("V6", "+ P6a Agirc-Arrco 2025-2026 observé", {"REGLES_AGIRC_ARRCO_COR": "observe"}),
    ("V7", "+ P6b Agirc-Arrco 2027+ convention COR", {"REGLES_AGIRC_ARRCO_COR": "cor"}),
]


def retro(P):
    o = P.obs
    r = {}
    for t in (2010, 2015, 2019, 2023, 2024):
        nb, ma = P.masse(t)
        r[t] = dict(ecart_masse=100 * (ma / 1e6 / o.masse_droit_direct[t] - 1), ecart_retraites=100 * (nb / o.retraites[t] - 1))
    nb0, m0 = P.masse(2015)
    nb1, m1 = P.masse(2024)
    pm_m9 = 100 * np.log((m1 / nb1) / (m0 / nb0) / (P._prix(2024) / P._prix(2015))) / 9
    pm_obs = 100 * np.log((o.masse_droit_direct[2024] / o.retraites[2024]) / (o.masse_droit_direct[2015] / o.retraites[2015])
                          / (P._prix(2024) / P._prix(2015))) / 9
    nor = {}
    for a, b in ((2015, 2023), (2017, 2023)):     # DREES fiche 5, colonne « corrigée de la revalorisation légale »
        na, ma = P.masse(a)
        nb_, mb = P.masse(b)
        nor[f"{a}-{b}"] = 100 * np.log((mb / nb_) / (ma / na) / (P._prix(b - 1) / P._prix(a - 1))) / (b - a)
    return r, pm_m9, pm_obs, nor


def dette_2036(env, P_new):
    """Dette 2036 (% du PIB) de p10 R0 taux exogènes avec la masse P_new ({t: (M€, milliers)})."""
    ex0 = env.R["exogenes"]
    ref = env.reference
    d_aj = RF.ajust_pensions(env.mod, ex0, ref, P_new) - RF.ajust_pensions(env.mod, ex0, ref, env.R["pensions"])

    def appliquer(mod, ex):
        ex.ajust_prestations = ex.ajust_prestations.add(d_aj, fill_value=0.0)
    out = G.simuler(env, G.regime("R0"), G.Programme(nom="pensions_P", appliquer=appliquer))
    tr = out["trajectoire"]
    return float(tr.dette_pib[2036]), float(tr.solde_pib[2036])


def evaluer(env, act, opts):
    with options(**opts):
        P = M9.Pensions(act)
        prix, sal = trajectoires(env, P)
        s = serie(P, prix, sal, range(2023, 2046))
        fl = {t: flux(P, t, prix, sal) for t in (2023, 2026, 2030, 2033, 2036)}
        ent = [flux(P, t, prix, sal)["entrees"] for t in range(2026, 2034)]
        r, pm_m9, pm_obs, nor = retro(P)
        Pn = {int(t): (float(s.masse[t]), float(s.retraites[t])) for t in s.index}
        for t in env.reference.index:            # années hors 2023-2045 : masse de la variante aussi
            if int(t) not in Pn:
                nb, ma = P.masse(int(t), salaires=sal, prix=prix)
                Pn[int(t)] = (ma / 1e6, nb / 1e3)
        dette, solde = dette_2036(env, Pn)
    return dict(
        nu=P.nu, pi=P.pi,
        retraites_2025=float(s.retraites[2025]), masse_2025=float(s.masse[2025]), masse_2036=float(s.masse[2036]),
        masse_pib_2025=float(100 * s.masse[2025] / env.reference.pib_nominal[2025]),
        masse_pib_2036=float(100 * s.masse[2036] / env.reference.pib_nominal[2036]),
        croissance={f"{a}-{b}": dict(retraites=taux(s.retraites, a, b), pension_moyenne=taux(s.pension_reelle, a, b),
                                     depenses=taux(s.masse_reelle, a, b)) for a, b in PERIODES},
        entrees_2023=float(fl[2023]["entrees"]), sorties_2023=float(fl[2023]["sorties"]),
        entrees_moy_2026_2033=float(np.mean(ent)), entrees_min_2026_2033=float(np.min(ent)),
        entrants_sur_stock={t: float(fl[t]["pension_entrants"] / fl[t]["pension_moyenne"]) for t in fl},
        sortants_sur_stock={t: float(fl[t]["pension_sortants"] / fl[t]["pension_moyenne_0"]) for t in fl},  # même année
        retro=r, pension_moyenne_reelle_2015_2024=dict(m9=pm_m9, observe=pm_obs), noria_historique=nor,
        dette_2036=dette, solde_2036=solde)


def main():
    env = environnement_p10()
    assert M9.PART_REGIMES_POINTS == M9.PART_REGIMES_POINTS_DEFAUT
    act = M9.ActiviteSeniors()
    res = {"cumulees": {}, "isolees": {}}
    cum = {}
    for code, lib, o in VARIANTES:
        cum = {**cum, **o}
        res["cumulees"][code] = {"libelle": lib, "options": dict(cum), **evaluer(env, act, cum)}
        print(code, lib, round(res["cumulees"][code]["masse_2036"]), round(res["cumulees"][code]["dette_2036"], 2), flush=True)
    for code, lib, o in VARIANTES[1:]:
        res["isolees"][code] = {"libelle": lib.replace("+ ", ""), "options": dict(o), **evaluer(env, act, o)}
        print("isolée", code, round(res["isolees"][code]["masse_2036"]), round(res["isolees"][code]["dette_2036"], 2), flush=True)
    (OUT / "p_decomposition.json").write_text(json.dumps(res, indent=1, default=float))
    ecrire_md(res)


def ecrire_md(res):
    v0 = res["cumulees"]["V0"]
    L = ["# Chantier P — décomposition de l'écart des pensions M9 − COR (référence p10)", "",
         "Croissance annuelle moyenne (%, euros constants déflatés par l'indice de revalorisation de M9). "
         "COR 2026, tableau 2.1 : 2025-2030 retraités 0,5 / pension moyenne 0,5 / dépenses 0,9 ; "
         "2030-2045 : 0,8 / 0,1 / 0,9.", ""]
    for bloc, titre in (("cumulees", "Options cumulées"), ("isolees", "Options isolées (chacune seule sur p10)")):
        L += [f"## {titre}", "",
              "| Variante | N 25-30 | PM 25-30 | M 25-30 | N 30-45 | PM 30-45 | M 30-45 | M 25-36 | Masse 2036 (Md€) | Δ masse 2036 | Dette 2036 (% PIB) | Δ dette |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for code, r in res[bloc].items():
            c = r["croissance"]
            L.append(f"| {code} {r['libelle']} | {c['2025-2030']['retraites']:.2f} | {c['2025-2030']['pension_moyenne']:.2f} | "
                     f"{c['2025-2030']['depenses']:.2f} | {c['2030-2045']['retraites']:.2f} | {c['2030-2045']['pension_moyenne']:.2f} | "
                     f"{c['2030-2045']['depenses']:.2f} | {c['2025-2036']['depenses']:.2f} | {r['masse_2036'] / 1e3:.1f} | "
                     f"{(r['masse_2036'] - v0['masse_2036']) / 1e3:+.1f} | {r['dette_2036']:.2f} | {r['dette_2036'] - v0['dette_2036']:+.2f} |")
        L.append("")
    L += ["## Flux et effet de noria (options cumulées)", "",
          "| Variante | Entrées 2023 (k) | Sorties 2023 (k) | Entrées moy. 2026-2033 (k) | Min. | Entrants/stock 2023 | 2030 | 2036 | Sortants/stock 2030 | Rétro 2024 masse | Rétro 2024 retraités | PM réelle 2015-2024 M9 / SESPROS | Noria 2015-2023 / 2017-2023 (DREES 0,60 / 0,45) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for code, r in res["cumulees"].items():
        es, ss = r["entrants_sur_stock"], r["sortants_sur_stock"]
        g = lambda d, t: d.get(t, d.get(str(t)))  # noqa: E731
        L.append(f"| {code} | {r['entrees_2023'] / 1e3:.0f} | {r['sorties_2023'] / 1e3:.0f} | {r['entrees_moy_2026_2033'] / 1e3:.0f} | "
                 f"{r['entrees_min_2026_2033'] / 1e3:.0f} | {g(es, 2023):.3f} | {g(es, 2030):.3f} | {g(es, 2036):.3f} | {g(ss, 2030):.3f} | "
                 f"{g(r['retro'], 2024)['ecart_masse']:+.1f} % | {g(r['retro'], 2024)['ecart_retraites']:+.1f} % | "
                 f"{r['pension_moyenne_reelle_2015_2024']['m9']:.2f} / {r['pension_moyenne_reelle_2015_2024']['observe']:.2f} | "
                 f"{r['noria_historique']['2015-2023']:.2f} / {r['noria_historique']['2017-2023']:.2f} |")
    L += ["", "Repères [D] : DREES 2025, fiche 2 : 781 000 primo-liquidants en 2023 ; stock +223 000 (fiche 1), d'où ≈ 560 000 "
          "sorties ; fiche 7 : pension des nouveaux retraités 2023 = 1 557 € contre 1 666 € pour l'ensemble (−7 %) ; "
          "fiche 5 : évolution de la pension moyenne corrigée de la revalorisation légale (≈ effet de noria) 0,60 %/an "
          "en moyenne 2015-2023 et 0,45 %/an en 2017-2023. Entrants/stock : pension de liquidation rapportée à la pension "
          "moyenne du stock de la même année ; sortants/stock : année précédente.", ""]
    (OUT / "p_decomposition.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
