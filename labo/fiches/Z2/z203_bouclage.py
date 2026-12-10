"""Z2-03 (chantier Z2) — E-A5 : bouclage des capacités de financement en p13, quantification du résidu et de ses sources.

Résidu (en % du PIB nominal) : Rés = CF ménages + CF sociétés non financières (M21) + solde APU − solde extérieur
(capacité de la nation). En comptabilité nationale, Rés = −(CF S12 + CF ISBLSM) + erreurs : il devrait être à peu près
stable. Sources candidates, mesurées par des comptes contrefactuels exacts :
  (1) intérêts publics (D41 versés par les APU) : M8 ne les verse à aucun secteur résident ni au reste du monde
      (revenus du patrimoine des ménages ∝ PIB nominal ; revenus primaires du reste du monde ∝ PIB nominal) ;
  (2) fermeture Z : demande servie à la production (revenus distribués) sans dépense d'aucun agent ;
  (3) écart entre PIB nominal « côté valeur ajoutée » et emplois finals (prix, stocks, impôts sur produits).
Méthode : régression du résidu de la référence sur les intérêts publics et Z (en % du PIB), 2024-2046 ; et variantes
(choc de dépense publique, Z actif / Z gelé ; choc de taux Bund +1 pt qui ne change que les intérêts) : l'écart du
résidu à la référence est comparé à l'écart des intérêts et de Zdev. Sortie : resultats/z203_bouclage.json et .md"""
from __future__ import annotations

import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "labo" / "fiches" / "Z2"), str(R / "labo" / "fiches" / "E")]
import numpy as np
import pandas as pd

import m23_regimes as G
import z202_canaux_chocs as Z

OUT = pathlib.Path(__file__).parent / "resultats"


def residu(a):
    pn = a.pib_nominal
    return pd.DataFrame({
        "residu": 100 * (a.capacite_menages + a.capacite_s11 + a.solde - a.solde_exterieur) / pn,
        "cf_menages": 100 * a.capacite_menages / pn, "cf_s11": 100 * a.capacite_s11 / pn, "solde_apu": a.solde_pib,
        "solde_ext": 100 * a.solde_exterieur / pn, "interets_apu": 100 * a.interets / pn,
        "interets_nets_s11": 100 * a.interets_s11 / pn if "interets_s11" in a else np.nan,
        "revenus_patrimoine_men": 100 * a.revenus_patrimoine_menages / pn,
    })


def main():
    e = Z.env()
    base_z = float(sum(e.mod.va0) + sum(e.mod.tx0))
    out = {}
    for code in ("R0", "R2"):
        a = G.simuler(e, G.regime_central(code, "centrale"))["trajectoire"]
        d = residu(a)
        d["z_pib"] = 100 * a.supplement_demande_fermeture / base_z          # Z en % du PIB de base (volume)
        an = [t for t in d.index if 2024 <= t <= 2046]
        X = np.column_stack([np.ones(len(an)), d.loc[an, "interets_apu"], d.loc[an, "z_pib"]])
        coef, *_ = np.linalg.lstsq(X, d.loc[an, "residu"].values, rcond=None)
        fit = X @ coef
        r2 = 1 - ((d.loc[an, "residu"] - fit) ** 2).sum() / ((d.loc[an, "residu"] - d.loc[an, "residu"].mean()) ** 2).sum()
        out[f"reference_{code}"] = {"serie": {c: {int(t): float(v) for t, v in d[c].items() if t >= 2022} for c in d.columns},
                                     "regression_2024_2046": {"const": coef[0], "interets_apu": coef[1], "z_pib": coef[2], "r2": float(r2)}}
    # variantes : écart du résidu à la référence (R2)
    ref = G.simuler(e, Z.regime())
    zref = ref["trajectoire"].supplement_demande_fermeture.to_dict()
    CH = Z.chocs()
    for nom in ("G_+1pt", "bund_+1pt"):
        f, regkw = CH[nom]
        for lib, zg in (("Z actif", False), ("Z gelé", True)):
            a, b = Z.simuler_paire(nom, f, regkw, zg, (), zref, {})
            ra, rb = residu(a), residu(b)
            dz = 100 * (b.supplement_demande_fermeture - a.supplement_demande_fermeture) / base_z
            dd = pd.DataFrame({"d_residu": rb.residu - ra.residu, "d_interets_apu": rb.interets_apu - ra.interets_apu,
                               "zdev_pib": dz, "d_cf_menages": rb.cf_menages - ra.cf_menages, "d_cf_s11": rb.cf_s11 - ra.cf_s11,
                               "d_solde_apu": rb.solde_apu - ra.solde_apu, "d_solde_ext": rb.solde_ext - ra.solde_ext})
            out[f"{nom}|{lib}"] = {c: {int(t): float(v) for t, v in dd[c].items() if t >= 2026} for c in dd.columns}
    (OUT / "z203_bouclage.json").write_text(json.dumps(out, indent=0, ensure_ascii=False))
    L = ["# Z2-03 — Bouclage des capacités de financement (E-A5), p13", ""]
    for code in ("R0", "R2"):
        s, g = out[f"reference_{code}"]["serie"], out[f"reference_{code}"]["regression_2024_2046"]
        L += [f"## Référence {code}", "", "| année | résidu | CF ménages | CF SNF | solde APU | solde ext. | intérêts APU | Z (% PIB) |", "|---|---|---|---|---|---|---|---|"]
        for t in (2024, 2026, 2031, 2036, 2041, 2046):
            L.append(f"| {t} | {s['residu'][t]:+.2f} | {s['cf_menages'][t]:+.2f} | {s['cf_s11'][t]:+.2f} | {s['solde_apu'][t]:+.2f} | "
                     f"{s['solde_ext'][t]:+.2f} | {s['interets_apu'][t]:.2f} | {s['z_pib'][t]:+.2f} |")
        L += ["", f"Régression 2024-2046 : résidu = {g['const']:+.2f} {g['interets_apu']:+.2f} × intérêts APU {g['z_pib']:+.2f} × Z ; R² = {g['r2']:.3f}", ""]
    L += ["## Variantes (écart à la référence R2, points de PIB)", "", "| variante | année | Δrésidu | Δintérêts APU | Zdev | ΔCF ménages | ΔCF SNF | Δsolde APU | Δsolde ext. |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in out.items():
        if k.startswith("reference"):
            continue
        for t in (2027, 2031, 2036, 2046):
            L.append(f"| {k} | {t} | {v['d_residu'][t]:+.2f} | {v['d_interets_apu'][t]:+.2f} | {v['zdev_pib'][t]:+.2f} | {v['d_cf_menages'][t]:+.2f} | "
                     f"{v['d_cf_s11'][t]:+.2f} | {v['d_solde_apu'][t]:+.2f} | {v['d_solde_ext'][t]:+.2f} |")
    (OUT / "z203_bouclage.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
