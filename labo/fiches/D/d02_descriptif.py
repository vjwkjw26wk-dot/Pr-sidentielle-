"""Chantier D — tableaux descriptifs du module énergie-industrie (M38, M39). Sorties : resultats/d02_*.csv|md|json.
Exécution : python3 labo/fiches/D/d02_descriptif.py
"""
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import m38_energie as M38  # noqa: E402
import m39_industrie as M39  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)


def md(df, nd=1):
    return df.round(nd).to_markdown()


def main():
    T = M39.table_es()
    blocs = []
    # 1. énergie par branche (25 branches du cœur + NM + ménages), 2022 et 2024
    for a in (2022, 2023):
        u = M38.bilan_branches(a, "USE")
        ub = M38.vers_branches_coeur(u.drop(index="HH"))
        ub.loc["Ménages"] = u.loc["HH"]
        ub["total"] = ub.sum(axis=1)
        (ub / 1000).to_csv(OUT / f"d02_energie_branches_{a}_PJ.csv")
        if a == 2022:
            blocs.append(("Énergie utilisée par branche du cœur, 2022 (PJ, PEFA USE, entrées de transformation comprises)", md(ub / 1000, 0)))
    er = M38.vers_branches_coeur(M38.bilan_branches(2022, "ER_USE").drop(index="HH"))
    # 2. intensités (énergie / VA), branches A64
    it = M38.intensites(2022, "USE")
    it_er = M38.intensites(2022, "ER_USE")
    it.to_csv(OUT / "d02_intensites_2022.csv")
    top = it.assign(brule_hors_nucleaire=it_er["total_hors_nucleaire"]).sort_values("total_hors_nucleaire", ascending=False).head(15)
    blocs.append(("Intensités énergétiques 2022 (TJ par M€ de VA ; « brûlé » = emplois pertinents pour les émissions)",
                  md(top[["electricite", "gaz", "petrole", "charbon", "total_hors_nucleaire", "brule_hors_nucleaire", "va_MEUR"]], 2)))
    # évolution 2015-2024 de l'intensité agrégée
    ev = []
    for a in range(2015, 2024):
        try:
            u = M38.bilan_branches(a, "ER_USE").drop(index="HH").drop(columns="nucleaire").sum().sum()
            va = M38.valeur_ajoutee(a).sum()
            co2 = M38.emissions_par_vecteur(a)["total"].sum()
            ev.append({"annee": a, "energie_brulee_PJ": u / 1000, "va_MEUR": va, "intensite_TJ_MEUR": u / va, "co2_combustion_Mt": co2 / 1000})
        except Exception as e:  # noqa: BLE001
            ev.append({"annee": a, "erreur": str(e)[:60]})
    ev = pd.DataFrame(ev).set_index("annee")
    ev.to_csv(OUT / "d02_evolution_intensite.csv")
    blocs.append(("Énergie brûlée par les branches et CO2 de combustion (ménages compris), 2015-2024", md(ev, 2)))
    # 3. émissions : combustion (PEFA × facteurs) contre inventaire (env_ac_ainah_r2)
    em = M38.emissions_par_vecteur(2022)
    inv = M38.emissions_inventaire(2022, "CO2")
    cmp_ = pd.DataFrame({"combustion_kt": em["total"], "inventaire_kt": inv.reindex(em.index)})
    cmp_["ratio"] = cmp_.combustion_kt / cmp_.inventaire_kt
    cmp_.to_csv(OUT / "d02_emissions_comparaison_2022.csv")
    tot = {"combustion_Mt": float(em["total"].sum() / 1000), "inventaire_Mt": float((inv["TOTAL"] + inv["HH"]) / 1000),
           "par_vecteur_Mt": {k: float(v / 1000) for k, v in em.drop(columns="total").sum().items()}}
    blocs.append(("CO2 de combustion (PEFA × facteurs GIEC) et inventaire (procédés compris), 2022, principales sources (kt)",
                  md(cmp_.sort_values("inventaire_kt", ascending=False).head(15), 2)
                  + f"\n\nTotal : combustion {tot['combustion_Mt']:.1f} Mt, inventaire {tot['inventaire_Mt']:.1f} Mt."))
    # 4. dépendance, fournisseurs, prix, mix, capacités
    dep = {a: M38.dependance_energetique(a) for a in (2019, 2022, 2023, 2024)}
    four = pd.concat([M38.fournisseurs_energie(a) for a in (2021, 2023, 2024)])
    four.to_csv(OUT / "d02_fournisseurs_energie.csv")
    blocs.append(("Dépendance énergétique (%, deux conventions)", md(pd.DataFrame({a: {k: v for k, v in d.items() if not isinstance(v, dict)} for a, d in dep.items()}).drop(index="annee"), 1)))
    blocs.append(("Concentration des fournisseurs d'énergie importée", md(four.reset_index().set_index(["vecteur", "annee"])[["hhi_pays", "part_hors_ue_pct", "trois_premiers"]], 0)))
    pr = M38.prix_energie()
    pr.to_csv(OUT / "d02_prix_energie.csv", index=False)
    piv = pr[pr.semestre.isin(["2022-S2", "2024-S2", "2025-S2"])].pivot_table(index=["vecteur", "categorie", "taxes"], columns=["geo", "semestre"], values="eur_kwh")
    blocs.append(("Prix moyens de l'électricité et du gaz (€/kWh), France, Allemagne, UE", md(piv, 3)))
    el = M38.elasticite_prix_elec_gaz()
    el_fr = M38.elasticite_prix_elec_gaz("FR")
    mix = pd.DataFrame({a: M38.mix_electrique(a) for a in (2019, 2022, 2024)})
    mix.to_csv(OUT / "d02_mix_electrique.csv")
    blocs.append(("Mix de production électrique (% de la production brute)", md(mix, 1)))
    tuc = M38.tuc_industrie()
    blocs.append(("Taux d'utilisation des capacités, industrie manufacturière (%, Commission européenne)",
                  md(tuc.loc[2015:].to_frame("tuc_pct").T, 1) + f"\n\nMoyenne 2000-2019 : {tuc.loc[2000:2019].mean():.1f} %."))
    # 5. dépendances matérielles
    ci = M39.contenu_importe(T).join(M39.contenu_importe_hors_ue(T)[["direct_hors_ue", "total_hors_ue"]])
    ci.to_csv(OUT / "d02_contenu_importe.csv")
    blocs.append(("Contenu en importations (par € de demande finale de produit intérieur ; total = direct + indirect), 15 premiers",
                  md(ci.sort_values("total", ascending=False).head(15)[["direct", "total", "direct_hors_ue", "total_hors_ue", "penetration_importations"]], 3)))
    ph = M39.parts_hors_ue()
    ph.to_csv(OUT / "d02_parts_hors_ue_figaro.csv")
    manuf = ph[ph.index.str.startswith("CPA_C") | ph.index.isin(["CPA_B", "CPA_D"])]
    blocs.append(("Origine des importations par produit (FIGARO 2022), industrie et énergie",
                  md(manuf[["importations_MEUR", "part_hors_ue", "part_chine", "part_etats_unis", "hhi_borne_basse", "hhi_borne_haute", "premier_fournisseur", "part_premier"]], 2)))
    cf = M39.controle_figaro(T)
    cf.to_csv(OUT / "d02_controle_figaro.csv")
    tot_cf = float(cf.figaro.sum() / cf.tes_m5.sum() - 1)
    cs = M39.concentration_strategiques(2024)
    cs = cs[cs.importations_MEUR >= 1.0]
    cs.to_csv(OUT / "d02_produits_strategiques_2024.csv")
    blocs.append(("Produits stratégiques (Comext 2024, SH4) : concentration des fournisseurs", md(cs, 1)))
    ex = M39.exposition_branches(T)
    ex.to_csv(OUT / "d02_exposition_branches.csv")
    blocs.append(("Exposition des produits-branches (20 premiers par effet d'une hausse de 10 % des prix des énergies importées)",
                  md(ex.sort_values("prix_si_energie_importee_+10pct", ascending=False).head(20), 2)))
    sv = M39.indicateurs_souverainete()
    synth = {"emissions": tot, "dependance": dep, "elasticite_elec_gaz_UE": el, "elasticite_elec_gaz_FR": el_fr,
             "ecart_figaro_tes_importations": tot_cf, "souverainete": sv, "part_gaz_dans_B_2024": M39.part_gaz_dans_B()}
    (OUT / "d02_synthese.json").write_text(json.dumps(synth, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    texte = "# Chantier D — tableaux descriptifs (M38, M39)\n\nGénéré par `labo/fiches/D/d02_descriptif.py`.\n\n"
    texte += "\n\n".join(f"## {t}\n\n{b}" for t, b in blocs)
    texte += ("\n\n## Synthèse\n\n```json\n" + json.dumps(synth, indent=1, ensure_ascii=False, default=float)[:6000] + "\n```\n")
    (OUT / "d02_descriptif.md").write_text(texte, encoding="utf-8")
    print(json.dumps({k: synth[k] for k in ("emissions", "elasticite_elec_gaz_UE", "elasticite_elec_gaz_FR", "ecart_figaro_tes_importations", "part_gaz_dans_B_2024")}, indent=1, default=float))
    print(ev.round(2))


if __name__ == "__main__":
    main()
