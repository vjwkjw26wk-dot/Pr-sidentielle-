"""Mandat Z3 bis — règles d'indexation alternatives, isolées puis combinées, en architecture A (central publié, avec Z)
et B (sans Z ; paramètres de Z2 : γ −0,66, κ 0,10, β fixé, ν = 0). Ancrage des règles : la référence centrale A0.
R2 à effort central imposé. Règle L8-TRAD : traductions chargées avant l'environnement. Usage : z312 A|B"""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C"), str(RAC / "labo/fiches/Z3")]
import numpy as np, pandas as pd
from c_commun import programmes
PROGS = {k: v for k, v in programmes().items() if k in ("melenchon", "le_pen", "philippe")}
import m23_regimes as G, m8_modele as M8
from z301_decomposition_dette import decomposer, resume
OUT = pathlib.Path(__file__).parent / "resultats"
arch = sys.argv[1]
REGLES = {"R0_actuelles": {}, "R1_autres_prix_PIB": {"regle_autres_depenses": "prix_pib"},
          "R2_autres_prix_conso": {"regle_autres_depenses": "prix_conso"}, "R3_achats_prix_PIB": {"regle_achats_publics": "prix_pib"},
          "R4_salaire_public_theta05": {"regle_salaire_public_theta": 0.5}, "R5_prestations_sans_retard": {"regle_prestations_retard": 0},
          "RC_combinee_R1_R4": {"regle_autres_depenses": "prix_pib", "regle_salaire_public_theta": 0.5}}
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); central = r["trajectoire"]; EFF = r["effort"]
BETA0 = 0.018288146274586883
sauv = env.spec.get("fermeture_variantes")
if arch == "B":
    env.spec["fermeture_variantes"] = "aucune"
POSTES = {"remunerations_publiques": "fp_remunerations_publiques", "achats_conso_publique": "fp_conso_publique_hors_remun",
          "autres_depenses": "fp_autres_depenses", "ARE": "fp_are", "interets": "interets"}
def ind(a, t):
    d = {f"{k}_Md": a[c][t] / 1e3 for k, c in POSTES.items()}
    d["prestations_hors_ARE_Md"] = (a.prestations[t] - a.fp_are[t]) / 1e3
    d.update({f"{k}_reel_Md": v / (a.pc[t] / central.pc[2026]) for k, v in list(d.items())})
    d.update({"depenses_Md": a.depenses[t] / 1e3, "recettes_Md": a.recettes[t] / 1e3, "solde_primaire_pts": 100 * (a.solde[t] + a.interets[t]) / a.pib_nominal[t],
              "interets_pts": 100 * a.interets[t] / a.pib_nominal[t], "dette_Md": a.dette[t] / 1e3, "dette_pib": a.dette_pib[t],
              "PIB_nominal_Md": a.pib_nominal[t] / 1e3, "PIB_reel": a.pib[t], "inflation_moy": 100 * np.log(a.pc[t] / a.pc[2026]) / (t - 2026),
              "salaire_reel": a.salaire[t] / a.pc[t], "chomage": a.chomage[t],
              "controle_somme_postes": (a.depenses[t] - a.fp_remunerations_publiques[t] - a.fp_conso_publique_hors_remun[t] - a.prestations[t]
                                        - a.interets[t] - a.fp_autres_depenses[t]) / a.pib_nominal[t] * 100})
    return d
rows, dec = [], []
for nom, regles in REGLES.items():
    def v(mod, ex, regles=regles):
        ex._ancrage_fp = central
        M8.SPEC.update(regles)
        if arch == "B":
            ex.fermeture_offre = 0.0; ex.kappa_prix = 0.10; M8.E.PHILLIPS = -0.0066
            M8.SPEC["beta_ws_fixe"] = BETA0; M8.SPEC["convergence_nu"] = 0.0
    b = G.simuler(env, reg, effort_impose=EFF, variante_env=v)["trajectoire"]
    if arch == "A" and nom == "R0_actuelles":
        assert abs(b.dette_pib[2046] - central.dette_pib[2046]) < 1e-3, "ancrage : central non reproduit"
    for t in (2036, 2046):
        rows.append({"arch": arch, "regles": nom, "cas": "reference", "annee": t, **ind(b, t)})
    for p, prog in PROGS.items():
        a = G.simuler(env, reg, prog, effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]
        if arch == "A" and nom == "R0_actuelles" and p == "melenchon":
            assert abs((a.dette_pib[2046] - b.dette_pib[2046]) - 22.24) < 0.05, "programme publié non reproduit"
        for t in (2036, 2046):
            ia, ib = ind(a, t), ind(b, t)
            rows.append({"arch": arch, "regles": nom, "cas": p, "annee": t, **{k: ia[k] - ib[k] for k in ia}})
        out, _ = decomposer(a, b); dec.append({"arch": arch, "regles": nom, "prog": p, **resume(out)})
    pd.DataFrame(rows).to_csv(OUT / f"z312_{arch}.csv", index=False); pd.DataFrame(dec).to_csv(OUT / f"z312_dette_{arch}.csv", index=False)
    print(arch, nom, "fait", flush=True)
env.spec["fermeture_variantes"] = sauv
