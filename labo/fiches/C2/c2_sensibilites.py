"""C2 — décomposition de travail_v1 (options une à une) et configuration demandée « pZ0 + travail_v1 » (sans modifier m23).
Sortie : resultats/c2_sensibilites.md|csv (2036 et 2046, écarts à la référence du même monde)."""
import pickle, time
from c2_commun import *  # noqa
import m25_programmes as P
import m41_travail as T
t0 = time.time()
tr_cot = pickle.load(open(OUT2 / "traduction_cotisations.pkl", "rb"))
chocs = {"population_active_-1%": CHOCS["population_active_-1%"], "conso_publique_+1ptPIB": CHOCS["conso_publique_+1ptPIB"],
         "cotisations_-1ptPIB": P.programme(tr_cot)}
VARIANTES = {  # nom : (configuration, mécanismes, options de travail_v1)
    "pC1 (cœur)": ("pC1", (), {}),
    "u* symétrique seul": ("pC1", ("travail_v1",), {"phillips_ustar": False}),
    "+ Phillips sur u − u*, asymétrie autour de u*": ("pC1", ("travail_v1",), {"asymetrie": "ecart"}),
    "travail_v1 complet (rigidité nominale)": ("pC1", ("travail_v1",), {}),
    "pZ0 (p13 sans Z)": ("pZ0", (), {}),
    "pZ0 + travail_v1": ("pZ0", ("travail_v1",), {}),
}
lignes = []
defaut = dict(T.PARAMS)
for nom_v, (conf, mec, opts) in VARIANTES.items():
    env = environnement(conf)
    T.PARAMS.update({**defaut, **opts})
    for z in (("aucune",) if conf == "pZ0" else ("z", "aucune")):
        configurer(env, mec, z)
        b, out = evaluer_chocs(env, chocs)
        for nom, a in out.items():
            k = 1 / (16e3 / float(b.pib_nominal[2025]) * 100) if nom.startswith("cotis") else 1.0
            gs = pd.Series({t: profil(env, a, b, t)["g_pt"] for t in range(2027, 2047)}); pic = gs.abs().idxmax()
            for t in (2036, 2046):
                d = profil(env, a, b, t)
                lignes.append({"variante": nom_v, "Z": z, "choc": nom, "annee": t, "PIB_%": k * d["PIB_%"], "emploi_k": k * d["emploi_k"],
                               "u*_pt": k * d["ustar_pt"], "g_pt": k * d["g_pt"], "prix_%": k * d["prix_%"],
                               "salaire_reel_%": k * d["salaire_reel_%"], "Zdev_%PIB": k * d["Zdev_%PIB"],
                               "resorbe_%": 100 * (1 - gs[t] / gs[pic])})
        print(nom_v, z, f"{time.time() - t0:.0f} s", flush=True)
T.PARAMS.update(defaut)
df = pd.DataFrame(lignes); df.to_csv(OUT2 / "c2_sensibilites.csv", index=False)
L = ["# C2 — décomposition de travail_v1 et pZ0 + travail_v1", "", "Cotisations normalisées pour 1 pt de PIB ex ante.", ""]
for nom in chocs:
    L += [f"## {nom}", "", df[df.choc == nom].drop(columns="choc").set_index(["variante", "Z", "annee"]).round(2).to_markdown(), ""]
(OUT2 / "c2_sensibilites.md").write_text("\n".join(L)); print("\n".join(L))
