"""C3 — Cohérence avec le module énergie-industrie (M38, M39) : dépendances sectorielles dans la référence pC1 / pC3.
Pour chaque produit : concurrent (φ s'applique) ou non, part importée de base (demande finale intérieure, CI), part en 2046
(φ de la référence), saturation ; produits énergétiques de M38 (LIEN_TES) et contenu en importations de M39 (TES 2022).
Usage : python3 labo/fiches/C3/c3_dependances.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from c3_reference import *  # noqa  (correctif local de la clé du cache)
import m38_energie as M38
import m39_industrie as M39


def leontief_parts(mod, phi, logistique=False):
    """Réplique de M8.Modele._leontief (fact_imp = 1) : importations totales et parts importées maximales, avec la forme
    linéaire écrêtée du cœur ou la forme logistique proposée (P2) s' = s φ / (1 − s + s φ)."""
    n = len(mod.P)
    phi_p = 1.0 + (phi - 1.0) * mod.concurrent
    f = (lambda s, ph: s * ph / (1 - s + s * ph)) if logistique else (lambda s, ph: np.clip(s * ph, 0, 1))
    pim = f(mod.part_imp_ci, phi_p[:, None])
    Am = mod.Atot * pim
    Ad = mod.Atot - Am
    fd, fm, smax = np.zeros(n), np.zeros(n), np.zeros(n)
    for k in M8.CAT:
        v = mod.struct[k] * mod.dem[k]
        sh = f(np.asarray(mod.part_imp[k]), phi_p if k != "X" else np.ones(n))
        fd += v * (1 - sh); fm += v * sh
        if k != "X":
            smax = np.maximum(smax, np.where(np.asarray(mod.struct[k]) > 0, sh, 0))
    x = np.linalg.solve(np.eye(n) - Ad, fd)
    return float((Am @ x + fm).sum()), smax


def demo_logistique(mod, phi_lin):
    """Pour la demande finale de la dernière année simulée (mod.dem) : φ' de la forme logistique qui donne les mêmes
    importations totales que la forme linéaire à φ ; parts maximales."""
    cible, s_lin = leontief_parts(mod, phi_lin)
    lo, hi = 0.3, 20.0
    for _ in range(60):
        ph = 0.5 * (lo + hi)
        if leontief_parts(mod, ph, True)[0] > cible:
            hi = ph
        else:
            lo = ph
    _, s_log = leontief_parts(mod, ph, True)
    _, s_base = leontief_parts(mod, 1.0)
    hors = s_base < 0.999                      # produits non entièrement importés dans le TES de base
    return {"phi_lineaire": phi_lin, "phi_logistique": ph, "satures_lineaire_hors_base": int((s_lin[hors] >= 0.999).sum()),
            "satures_logistique_hors_base": int((s_log[hors] >= 0.999).sum()), "satures_dans_le_TES_de_base": int((~hors).sum()),
            "part_max_logistique_hors_base": float(s_log[hors].max()), "produits_>=0,95_logistique": int((s_log[hors] >= 0.95).sum())}


def main():
    L = ["# C3 — Dépendances sectorielles : parts importées par produit (référence R0)", ""]
    envs = {"pC1": G.Environnement.charger("pC1", "part_constante"), "pC3": charger_pC3()}
    mod = envs["pC3"].mod
    traj = {c: G.simuler(e, G.regime_central("R0", "centrale"))["trajectoire"] for c, e in envs.items()}
    dem = sum(np.asarray(mod.struct[k]) * float(mod.tot[k]) for k in ("C", "G", "I"))
    s_fd = sum(np.asarray(mod.part_imp[k]) * np.asarray(mod.struct[k]) * float(mod.tot[k]) for k in ("C", "G", "I")) / np.where(dem > 0, dem, np.nan)
    s_max = np.max([np.asarray(mod.part_imp[k]) * (np.asarray(mod.struct[k]) > 0) for k in ("C", "G", "I")], axis=0)
    d = pd.DataFrame({"concurrent": mod.concurrent, "part_FD_base": s_fd, "part_max_base": s_max}, index=mod.P)
    for c, b in traj.items():
        phi = float(b.phi_imports[2046])
        phi_p = 1 + (phi - 1) * mod.concurrent
        d[f"part_max_2046_{c}"] = np.minimum(s_max * phi_p, 1.0)
    energie = [p for p in mod.P if any(p.startswith(x) for x in ("CPA_B", "CPA_C19", "CPA_D"))]
    try:
        ci = M39.contenu_importe()
        d = d.join(ci[[c for c in ci.columns if "total" in c or "penetration" in c]], how="left")
    except Exception as e:  # noqa: BLE001
        L += [f"(contenu en importations M39 indisponible : {e})", ""]
    L += [f"φ 2046 : " + ", ".join(f"{c} {float(b.phi_imports[2046]):.2f}" for c, b in traj.items()), "",
          "## Produits énergétiques (M38 : CPA_B, CPA_C19, CPA_D)", "", d.loc[energie].round(3).to_markdown(), "",
          "## Produits dont la part importée maximale atteint 100 % en 2046 (pC1 ou pC3)", "",
          d[(d.filter(like="part_max_2046").max(axis=1) >= 0.999)].round(3).to_markdown(), "",
          "## Dix produits les plus importés (part maximale de base)", "", d.sort_values("part_max_base", ascending=False).head(10).round(3).to_markdown(), ""]
    demo = {}
    for c, e in envs.items():
        b = G.simuler(e, G.regime_central("R0", "centrale"))["trajectoire"]     # laisse mod.dem à la dernière année
        demo[c] = demo_logistique(e.mod, float(b.phi_imports[b.index.max()]))
    L += ["## Parts importées logistiques (proposition P2), dernière année simulée : même total d'importations", "",
          pd.DataFrame(demo).T.round(3).to_markdown(), ""]
    (RES / "c3_dependances.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
