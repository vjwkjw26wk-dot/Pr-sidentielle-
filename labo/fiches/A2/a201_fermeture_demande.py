"""Audit phase 2 (axes A et B) — tests discriminants, SANS modification du modèle.
Fermeture de moyen terme : variantes avec Z endogène (pG2) contre Z figé à la trajectoire de référence (env.spec
« fermeture_variantes » = « aucune », référence strictement identique) ; vitesses ρ 0,10 / 0,35 (pG2_r10, pG2_r35).
Chocs : demande (consommation publique +1 pt de PIB, permanente, 2027), offre (productivité +1 %, 2027), et les trois
programmes. Régime R2, effort de la référence imposé. Indicateurs : PIB, potentiel, écart de production, emploi, u*,
capital, FBCF, TUC industrie, prix, salaires, solde extérieur, dette, Z."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
progs = programmes()
CH = {k: progs[k] for k in ("conso_publique_+1ptPIB", "productivite_+1%", "melenchon", "le_pen", "philippe")}
rows = []
def ecrire(conf, ferm, nom, a, b):
    for t in (2028, 2030, 2033, 2036, 2041, 2046):
        lg = lambda x, y: 100 * np.log(x / y)  # noqa: E731
        rows.append({"conf": conf, "fermeture": ferm, "choc": nom, "annee": t, "PIB_%": lg(a.pib[t], b.pib[t]),
                     "potentiel_%": lg(a.pib_potentiel[t], b.pib_potentiel[t]),
                     "ecart_prod_pt": a.ecart_production[t] - b.ecart_production[t],
                     "emploi_k": a.emploi[t] - b.emploi[t], "emploi_struct_k": a.emploi_structurel[t] - b.emploi_structurel[t],
                     "chomage_pt": a.chomage[t] - b.chomage[t], "capital_%": lg(a.capital_marchand[t], b.capital_marchand[t]),
                     "fbcf_%": lg(a.fbcf[t], b.fbcf[t]), "conso_%": lg(a.c[t], b.c[t]),
                     "tuc_ind_pt": 100 * (a.tuc_industrie[t] - b.tuc_industrie[t]), "prix_%": lg(a.pc[t], b.pc[t]),
                     "salaire_reel_%": lg(a.salaire[t] / a.pc[t], b.salaire[t] / b.pc[t]),
                     "solde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t]),
                     "dette_pt": a.dette_pib[t] - b.dette_pib[t],
                     "Z_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]})
for conf in ("pG2", "pG2_r10", "pG2_r35"):
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    for ferm in (("endogene", "figee") if conf == "pG2" else ("endogene",)):
        sauv = env.spec.get("fermeture_variantes")
        if ferm == "figee":
            env.spec["fermeture_variantes"] = "aucune"
        for nom, p in CH.items():
            if conf != "pG2" and nom in ("melenchon", "le_pen", "philippe"):
                continue
            a = G.simuler(env, reg, p, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            ecrire(conf, ferm, nom, a, b)
        if sauv is None:
            env.spec.pop("fermeture_variantes", None)
        else:
            env.spec["fermeture_variantes"] = sauv
        # contrôle : la référence est inchangée après la variante figée
        b2 = G.simuler(env, reg)["trajectoire"]
        assert float((b2.pib - b.pib).abs().max()) < 1e-6, "référence modifiée"
        pd.DataFrame(rows).to_csv(OUT / "a201_fermeture_demande.csv", index=False)
        print(conf, ferm, "fait", flush=True)
