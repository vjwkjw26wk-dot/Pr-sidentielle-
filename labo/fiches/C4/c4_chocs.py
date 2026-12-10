"""C4 — validation par chocs : taux (Euribor +1 pt, OAT +1 pt), prix immobiliers −10 %, chocs de c_commun.CHOCS ;
configurations pC1, pC4, et leurs variantes « Z neutralisé » (Zdev = 0). Écarts à la référence du même régime (R2
centrale, effort de la référence imposé). Usage : python3 c4_chocs.py [confs…] [--chocs a,b] [--sortie nom]

Configurations « Z neutralisé » : définies localement (m23 n'est pas modifié). Environnement.charger ne pose la fermeture
en écart (fermeture_ecart) que pour les noms de sa liste : on réutilise donc les noms « pZ0 » (→ pC4 Z neutralisé) et
« pZb1 » (→ pC1 Z neutralisé) en remplaçant leur fonction de configuration DANS CE PROCESSUS seulement.
"""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m8_modele as M8
import m42_finance as F

OUT4 = pathlib.Path(__file__).parent / "resultats"; OUT4.mkdir(exist_ok=True)
_ORIG = dict(G.CONFIGURATIONS)


def _z0(meca):
    def f():
        _ORIG["pC1"]()
        M8.SPEC.update({"fermeture_variantes": "aucune"})
        if meca:
            G._mecanismes(*meca)
    return f


G.CONFIGURATIONS["pZ0"] = _z0(("finance_v1",))      # pC4, Z neutralisé
G.CONFIGURATIONS["pZb1"] = _z0(())                   # pC1, Z neutralisé
NOMS = {"pC1": "pC1", "pC4": "pC4", "pZb1": "pC1_Z0", "pZ0": "pC4_Z0"}


def _rho():
    import m24_monetaire as M24
    return float(M24.parametres()["bce_lissage"])


def _choc_immo(rel):
    def f(mod, ex):
        ex.c4_choc_prix_immo = {2027: rel}
    return f


def chocs():
    rho, fin = _rho(), 2047
    nul = lambda mod, ex: None  # noqa: E731
    d = {"euribor_+1pt": (nul, {"chocs_directeur": {t: (1.0 if t == 2027 else 1 - rho) for t in range(2027, fin + 1)}}),
         "oat_+1pt": (nul, {"chocs_bund": {t: 1.0 for t in range(2027, fin + 1)}}),
         "prix_immo_-10%": (_choc_immo(-0.10), {})}
    d.update({k: (f, {}) for k, f in CHOCS.items()})
    return d


def regime(**chocs_mon):
    reg = copy.deepcopy(G.regime_central("R2", "centrale"))
    for k, v in chocs_mon.items():
        setattr(reg.monetaire, k, dict(v))
    return reg


def indic(a, b, t):
    d = indicateurs(a, b, t)
    d.update({"conso_%": 100 * np.log(a.c[t] / b.c[t]), "fbcf_%": 100 * np.log(a.fbcf[t] / b.fbcf[t]),
              "credit_men_pt": a.mon_ecart_credit_menages[t] - b.mon_ecart_credit_menages[t],
              "credit_snf_pt": a.mon_ecart_credit_entreprises[t] - b.mon_ecart_credit_entreprises[t]})
    return d


def evaluer_chocs(conf, noms_chocs, annees=(2028, 2029, 2030, 2031, 2036, 2046)):
    env = G.Environnement.charger(conf, "part_constante")
    lignes, refs = [], {}
    for nom in noms_chocs:
        f, mon = chocs()[nom]
        # référence : même régime SANS choc de taux (les chocs de taux sont des variantes du régime monétaire)
        if "ref" not in refs:
            r = G.simuler(env, regime()); refs["ref"] = r
        r = refs["ref"]; b = r["trajectoire"]
        a = G.simuler(env, regime(**mon), G.Programme(nom, f, nom), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in annees:
            lignes.append({"conf": NOMS.get(conf, conf), "choc": nom, "annee": t, **indic(a, b, t)})
    return pd.DataFrame(lignes), refs["ref"]["trajectoire"]


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    opts = dict(x[2:].split("=", 1) for x in sys.argv[1:] if x.startswith("--"))
    confs = args or ["pC1", "pC4", "pZb1", "pZ0"]
    noms = opts.get("chocs", ",".join(chocs())).split(",")
    sortie = opts.get("sortie", "c4_chocs")
    dfs, refs = [], {}
    for c in confs:
        df, b = evaluer_chocs(c, noms); dfs.append(df); refs[NOMS.get(c, c)] = b
        print(df.round(3).to_string(), flush=True)
    df = pd.concat(dfs)
    df.to_csv(OUT4 / f"{sortie}.csv", index=False)
    # identité de la référence (mode « ecart ») : pC4 contre pC1
    if "pC1" in refs and "pC4" in refs:
        a, b = refs["pC4"], refs["pC1"]
        com = [k for k in b.columns if k in a.columns and np.issubdtype(b[k].dtype, np.number)]
        ec = float(np.nanmax(np.abs((a[com] - b[com]).values) / (np.abs(b[com].values) + 1e-9)))
        print(f"écart relatif maximal référence pC4 / pC1 : {ec:.2e}")
        json.dump({"ecart_reference_pC4_pC1": ec}, open(OUT4 / f"{sortie}_reference.json", "w"))
    L = [f"# C4 — chocs ({', '.join(NOMS.get(c, c) for c in confs)})", ""]
    for nom in noms:
        L += [f"## {nom}", "", df[df.choc == nom].drop(columns="choc").set_index(["conf", "annee"]).round(3).to_markdown(), ""]
    (OUT4 / f"{sortie}.md").write_text("\n".join(L))
