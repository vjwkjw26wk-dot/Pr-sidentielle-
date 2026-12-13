"""Phase 2 — investigation complémentaire (aucune modification du modèle ni des résultats publiés).
1. Z : séries annuelles (écart de chômage au u*, Z, gain effectif) pour un choc de demande et un choc d'offre, Z
   endogène / figé (figé = Z des variantes égal à la trajectoire de Z de la RÉFÉRENCE, pas zéro) ; trajectoires des
   programmes sauvegardées pour décomposer l'effet de Z sur la dette.
2. Canal comptable : pG2 (Z = consommation taxée), pG2_zf (60/40, sans capital) ; neutralité fiscale calculée ex post.
3. Robustesse : pG2 et pG2_b (β = 0,044), Z endogène / figé.
4. Capacités : ex.mu_import (goulots → importations) 0,5 et 1,0 ; ex.kappa_prix 0,20 (×2) ; référence et variantes
   avec le même réglage (variante_env), le central n'est pas modifié.
Contrôles : référence inchangée après chaque bloc figé ; configuration via env.spec (registre AUD-10)."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
progs = programmes()
P3 = {k: progs[k] for k in ("melenchon", "le_pen", "philippe")}
CHOCS = {"G+1pt": progs["conso_publique_+1ptPIB"], "prod+1%": progs["productivite_+1%"]}
TRAJ = {}


def run(conf, ferm="endogene", varenv=None, chocs=None, cle=None):
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg, variante_env=varenv); b = r["trajectoire"]
    sauv = env.spec.get("fermeture_variantes")
    if ferm == "figee":
        env.spec["fermeture_variantes"] = "aucune"
    out = {"reference": b}
    for nom, p in (chocs or {**P3, **CHOCS}).items():
        out[nom] = G.simuler(env, reg, p, effort_impose=r["effort"], ref_traj=b, variante_env=varenv)["trajectoire"]
    if ferm == "figee":
        if sauv is None:
            env.spec.pop("fermeture_variantes", None)
        else:
            env.spec["fermeture_variantes"] = sauv
        b2 = G.simuler(env, reg, variante_env=varenv)["trajectoire"]
        assert float((b2.pib - b.pib).abs().max()) < 1e-6 and float((b2.dette - b.dette).abs().max()) < 1e-6
    TRAJ[cle or f"{conf}|{ferm}"] = out
    pickle.dump(TRAJ, open(OUT / "a202_traj.pkl", "wb"))
    print(cle or f"{conf}|{ferm}", "fait", flush=True)


def mu(v):
    def f(mod, ex):
        ex.mu_import = v
    return f


def kp(v):
    def f(mod, ex):
        ex.kappa_prix = v
    return f


for conf in ("pG2", "pG2_b"):
    for ferm in ("endogene", "figee"):
        run(conf, ferm)
run("pG2_zf", "endogene")
run("pG2", "endogene", mu(0.5), {**P3, "G+1pt": CHOCS["G+1pt"]}, "pG2|mu_import_0.5")
run("pG2", "endogene", mu(1.0), {**P3, "G+1pt": CHOCS["G+1pt"]}, "pG2|mu_import_1.0")
run("pG2", "endogene", kp(0.20), {**P3, "G+1pt": CHOCS["G+1pt"]}, "pG2|kappa_prix_0.20")
print("terminé")
