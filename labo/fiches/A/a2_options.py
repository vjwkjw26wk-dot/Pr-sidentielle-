"""A2 — Effet de chaque option du chantier A sur un choc de productivité (niveau +1 % en 2027 et croissance +0,1 pt/an),
p8 + options, regime_lot1 R2, effort figé. Sortie : resultats/a2_options.csv"""
from commun import *
from v402_sensibilites import prod
from l203_trace_productivite import niveau
import m8_modele as M8

VARIANTES = {
    "p8": {},
    "efficience": {"choc_productivite": "efficience"},
    "invest": {"investissement_cible": "anticipee"},
    "conso": {"conso_revenu": "permanent"},
    "eff+invest": {"choc_productivite": "efficience", "investissement_cible": "anticipee"},
    "eff+conso": {"choc_productivite": "efficience", "conso_revenu": "permanent"},
    "p9 (eff+inv+conso)": dict(M8.OPTIONS_A),
}
if __name__ == "__main__":
    rows = []
    b8 = reference("p8")["trajectoire"]
    for nv, o in VARIANTES.items():
        b = reference("p8", o)["trajectoire"]
        dref = float(max((b[c] - b8[c]).abs().max() / max(b8[c].abs().max(), 1e-12) for c in ("pib", "emploi", "dette_pib", "pc")))
        for nc, f in (("niveau", niveau(0.01)), ("croissance", prod(0.001))):
            a = variante("p8", f, nc, o)
            d = ecarts(a, b, (2028, 2030, 2032, 2036, 2041, 2046))
            if "ecart_offre" in a:
                d["ecart_offre"] = a.ecart_offre.reindex(d.index)
            d["variante"], d["choc"], d["ecart_ref_p8"] = nv, nc, dref
            rows.append(d.reset_index())
            print(nv, nc, "écart réf. vs p8", f"{dref:.1e}")
            print(d[["pib", "pib_potentiel", "emploi", "chomage", "salaire_reel", "prod_tete", "pc", "c", "fbcf", "m", "x", "capital_marchand", "ecart_production", "dette_pib", "Z_pt"]].round(2).to_string())
    pd.concat(rows).to_csv(OUT / "a2_options.csv", index=False)
