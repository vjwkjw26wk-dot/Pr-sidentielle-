"""Z2-04 (chantier Z2) — cohérence sectorielle des trois programmes (traductions v4.0, comme L1/l109), p13 +
regime_central("R2", "centrale"), effort de la référence imposé ; lecture « Z actif » (convention p13) et « Z gelé »
(Exogenes.gel["Z"] = Z de la référence : Zdev = 0).

Par branche marchande b (25) et année (2031, 2036, 2046), écarts à la référence :
  VA en volume q, capital K (fin d'année t − 1), emploi N, prix de VA, FBCF I ;
  « utilisation implicite » : Δln(q_t) − Δln(K_{t−1}) (même définition que M8._tuc : TUC ∝ q / capacité, capacité ∝ K) ;
  taux d'investissement I/K (écart en points) ;
  énergie implicite (M38) : Σ_b ε_b q_b, ε_b intensité énergétique 2022 (TJ par M€ de VA, hors nucléaire) [D] ;
  part de la variation de la VA de la branche due à Zdev : (Δq_actif − Δq_gelé) / Δq_actif.
Alertes : |Δln TUC| > 5 % (≈ 4 points de TUC autour de 80 %) ; Δq < −15 % ; Δq > +15 % ; I/K < δ (désinvestissement
net) ; branche dont plus de la moitié de la variation vient de Zdev.
Sorties : resultats/z204_branches.json, z204_branches.md, z204_branches.csv"""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import time

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo/banc"), str(R / "labo/fiches/V3"),
                str(R / "labo/fiches/V8"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/L1"), str(R / "labo/fiches/Z2"),
                str(R / "labo/fiches/E")]
import numpy as np
import pandas as pd

import m23_regimes as G
import m25_programmes as P
import m38_energie as M38
from v802_sensibilites import traductions, CAND
import z202_canaux_chocs as Z

OUT = pathlib.Path(__file__).parent / "resultats"
ANS = (2031, 2036, 2046)
T0 = time.time()


def capture(env, reg, prog=None, effort=None, ref_traj=None, z_gele=None):
    venv = None
    if z_gele is not None:
        def venv(mod, ex):
            ex.gel = {**(ex.gel or {}), "Z": dict(z_gele)}
    if prog is None:
        r = G.simuler(env, reg, variante_env=venv)
    else:
        r = G.simuler(env, reg, prog, effort_impose=effort, ref_traj=ref_traj, variante_env=venv)
    H = copy.deepcopy(env.mod.H)
    return r, H


def table_branches(env, Ha, Hb, ta, tb):
    mod = env.mod
    eps = M38.vers_branches_coeur(M38.intensites(2022))["total_hors_nucleaire"]
    rows = []
    for b in mod.BR:
        delta = 1 - (mod.hist[b].k[mod.B] - mod.hist[b].i[mod.B]) / mod.hist[b].k[mod.B - 1]
        for t in ANS:
            lg = lambda x, y: float(100 * np.log(x / y))  # noqa: E731
            dq = lg(Hb[b]["q"][t], Ha[b]["q"][t])
            dk = lg(Hb[b]["k"][t - 1], Ha[b]["k"][t - 1])
            rows.append({"branche": b, "annee": t, "dq_pct": dq, "dk_pct": dk, "dtuc_pct": dq - dk,
                         "dn_pct": lg(Hb[b]["n"][t], Ha[b]["n"][t]), "dpva_pct": lg(Hb[b]["pva"][t], Ha[b]["pva"][t]),
                         "di_pct": lg(Hb[b]["i"][t], Ha[b]["i"][t]),
                         "ik_var_pct": 100 * Hb[b]["i"][t] / Hb[b]["k"][t - 1], "ik_ref_pct": 100 * Ha[b]["i"][t] / Ha[b]["k"][t - 1],
                         "delta_pct": 100 * delta, "poids_va": float(mod.va_br0[b]) / float(sum(mod.va_br0[x] for x in mod.BR)),
                         "eps_TJ_MEUR": float(eps.get(b, np.nan)), "q_ref": Ha[b]["q"][t], "q_var": Hb[b]["q"][t]})
    return pd.DataFrame(rows)


def main():
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    trads = traductions(env5, env5h)
    env = Z.env()
    reg = G.regime_central("R2", "centrale")
    ref, Hr = capture(env, reg)
    zref = ref["trajectoire"].supplement_demande_fermeture.to_dict()
    base_z = float(sum(env.mod.va0) + sum(env.mod.tx0))
    allt, macro = [], {}
    for c in CAND:
        prog = P.programme(trads[c][0])
        for lib, zg in (("Z actif", None), ("Z gelé", zref)):
            r, H = capture(env, reg, prog, ref["effort"], ref["trajectoire"], zg)
            d = table_branches(env, Hr, H, ref["trajectoire"], r["trajectoire"])
            d["programme"], d["lecture"] = c, lib
            allt.append(d)
            a, b = ref["trajectoire"], r["trajectoire"]
            macro[f"{c}|{lib}"] = {int(t): {"pib_pct": float(100 * np.log(b.pib[t] / a.pib[t])), "chomage_pt": float(b.chomage[t] - a.chomage[t]),
                                            "prix_pct": float(100 * np.log(b.pc[t] / a.pc[t])), "dette_pt": float(b.dette_pib[t] - a.dette_pib[t]),
                                            "zdev_pib_pct": float(100 * (b.supplement_demande_fermeture[t] - a.supplement_demande_fermeture[t]) / base_z),
                                            "taux_epargne_pt": float(b.taux_epargne[t] - a.taux_epargne[t]),
                                            "capital_pct": float(100 * np.log(b.capital_marchand[t] / a.capital_marchand[t])),
                                            "solde_ext_pt": float(100 * (b.solde_exterieur[t] / b.pib_nominal[t] - a.solde_exterieur[t] / a.pib_nominal[t])),
                                            "tuc_industrie_pt": float(b.tuc_industrie[t] - a.tuc_industrie[t]),
                                            "vol_industrie_pct": float(100 * np.log(b.vol_industrie[t] / a.vol_industrie[t]))}
                                        for t in ANS}
            print(f"[{time.time() - T0:5.0f} s] {c} {lib} PIB 2046 {macro[f'{c}|{lib}'][2046]['pib_pct']:+.2f} Zdev {macro[f'{c}|{lib}'][2046]['zdev_pib_pct']:+.2f}", flush=True)
    D = pd.concat(allt, ignore_index=True)
    # part de Zdev dans la variation de VA de chaque branche
    piv = D.pivot_table(index=["programme", "branche", "annee"], columns="lecture", values="dq_pct")
    piv["part_z"] = (piv["Z actif"] - piv["Z gelé"]) / piv["Z actif"].where(piv["Z actif"].abs() > 0.2)
    D = D.merge(piv["part_z"].reset_index(), on=["programme", "branche", "annee"], how="left")
    # énergie implicite (indice), par programme et lecture
    en = {}
    for (c, lib, t), g in D.groupby(["programme", "lecture", "annee"]):
        e_ref = float((g.eps_TJ_MEUR * g.q_ref).sum()); e_var = float((g.eps_TJ_MEUR * g.q_var).sum())
        en[f"{c}|{lib}|{t}"] = 100 * np.log(e_var / e_ref)
    D["alerte"] = ""
    D.loc[D.dtuc_pct.abs() > 5, "alerte"] += "TUC;"
    D.loc[D.dq_pct < -15, "alerte"] += "effondrement;"
    D.loc[D.dq_pct > 15, "alerte"] += "envolee;"
    D.loc[D.ik_var_pct < D.delta_pct, "alerte"] += "desinvestissement_net;"
    D.loc[(D.lecture == "Z actif") & (D.part_z.abs() > 0.5) & (D.dq_pct.abs() > 1), "alerte"] += "porte_par_Z;"
    D.to_csv(OUT / "z204_branches.csv", index=False)
    (OUT / "z204_branches.json").write_text(json.dumps({"macro": macro, "energie_pct": en}, indent=0, ensure_ascii=False))
    L = ["# Z2-04 — Cohérence sectorielle des programmes (p13, R2 centrale, règle figée)", "",
         "## Agrégats", "", "| programme | lecture | année | PIB % | chômage pt | prix % | dette pt | Zdev % PIB | taux d'épargne pt | capital % | TUC ind. pt | VA ind. % | énergie % |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in macro.items():
        c, lib = k.split("|")
        for t in ANS:
            x = v[t]
            L.append(f"| {c} | {lib} | {t} | {x['pib_pct']:+.2f} | {x['chomage_pt']:+.2f} | {x['prix_pct']:+.2f} | {x['dette_pt']:+.1f} | {x['zdev_pib_pct']:+.2f} | "
                     f"{x['taux_epargne_pt']:+.2f} | {x['capital_pct']:+.2f} | {x['tuc_industrie_pt']:+.2f} | {x['vol_industrie_pct']:+.2f} | {en[f'{c}|{lib}|{t}']:+.2f} |")
    for c in CAND:
        L += ["", f"## {c} — branches en 2046 (Z actif / Z gelé)", "",
              "| branche | poids VA | Δq % actif | gelé | part Zdev | ΔK % actif | ΔTUC % actif | gelé | Δn % actif | Δpva % actif | I/K var (δ) actif | alertes (actif) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        a = D[(D.programme == c) & (D.annee == 2046) & (D.lecture == "Z actif")].set_index("branche")
        g = D[(D.programme == c) & (D.annee == 2046) & (D.lecture == "Z gelé")].set_index("branche")
        for b in a.index:
            x, y = a.loc[b], g.loc[b]
            pz = "" if pd.isna(x.part_z) else f"{x.part_z:+.2f}"
            L.append(f"| {b} | {x.poids_va:.3f} | {x.dq_pct:+.1f} | {y.dq_pct:+.1f} | {pz} | {x.dk_pct:+.1f} | {x.dtuc_pct:+.1f} | {y.dtuc_pct:+.1f} | "
                     f"{x.dn_pct:+.1f} | {x.dpva_pct:+.1f} | {x.ik_var_pct:.1f} ({x.delta_pct:.1f}) | {x.alerte} |")
    L += ["", "## Alertes (toutes années)", ""]
    al = D[D.alerte != ""].groupby(["programme", "lecture", "annee"]).apply(lambda g: ", ".join(f"{b}[{a}]" for b, a in zip(g.branche, g.alerte)))
    L += [f"- {k[0]} / {k[1]} / {k[2]} : {v}" for k, v in al.items()]
    (OUT / "z204_branches.md").write_text("\n".join(L))
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
