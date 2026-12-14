"""Phase G — contributions par groupe de canaux (configuration A1). Chaque groupe est simulé SEUL (les autres écarts de la
traduction sont retirés) ; l'interaction = total − somme des groupes. Décomposition non additive par construction
(fermeture Z, effets de prix, boule de neige) : à lire comme ordres de grandeur. Usage : g04_canaux.py <programme> ..."""
import sys, pathlib, pickle, copy
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
# emploi_additionnel = seniors maintenus en emploi (M9, âge de la retraite) : rattaché à la population active (correction
# du 14 déc. 2026 : la première version le classait par erreur dans les dépenses publiques)
GROUPES = {"depenses_publiques": ("conso_publique", "autres_investissements", "fbcf_apu_pib_supplement", "autres_depenses_pib"),
           "prestations_dont_pensions": ("ajust_prestations",),
           "prelevements": ("calage", "taux_cotisations", "taux_is", "marges_branche"),
           "salaires_cout_travail_ustar": ("chomage_structurel", "niveaux", "choc_salaire", "productivite"),
           "population_active_et_emploi_seniors": ("population_active", "emploi_additionnel")}
env, reg, eff = K.charger(); c = K.conf("A1"); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
A = pickle.load(open(OUT / "g01_A1.pkl", "rb"))
rows = []
def ind(a, t):
    return {"dette_pt": a.dette_pib[t] - b.dette_pib[t], "solde_pt": a.solde_pib[t] - b.solde_pib[t], "PIB_reel_%": 100 * np.log(a.pib[t] / b.pib[t]),
            "emploi_k": a.emploi[t] - b.emploi[t], "prix_%": 100 * np.log(a.pc[t] / b.pc[t]),
            "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]}
for p in sys.argv[1:]:
    tr0 = K.traduction(p, c); couverts = {k for g in GROUPES.values() for k in g}
    manquants = set(tr0["ecarts"]) - couverts
    assert not manquants, manquants
    for t in (2031, 2036, 2046):
        rows.append({"programme": p, "groupe": "TOTAL", "annee": t, **ind(A[p], t)})
    for g, cles in GROUPES.items():
        tr = copy.deepcopy(tr0); tr["ecarts"] = {k: w for k, w in tr0["ecarts"].items() if k in cles}
        if not tr["ecarts"]:
            continue
        a = K.G.simuler(env, reg, K.P.programme(tr), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
        for t in (2031, 2036, 2046):
            rows.append({"programme": p, "groupe": g, "annee": t, **ind(a, t)})
        print(p, g, round(rows[-1]["dette_pt"], 1), round(rows[-1]["PIB_reel_%"], 2), flush=True)
pd.DataFrame(rows).to_csv(OUT / f"g04_canaux_{'_'.join(sys.argv[1:])}.csv", index=False, float_format="%.4g")
