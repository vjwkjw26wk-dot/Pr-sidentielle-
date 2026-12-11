"""D5 — Recalibrage de la vitesse de rappel de Z (ρ) : données historiques et réponse du modèle.

Partie A (données) : vitesse de résorption de l'écart de chômage en France, 1975-2026 (Insee, taux de chômage BIT,
France métropolitaine, CVS, idbank 001688526), avec quatre mesures du chômage structurel (Commission européenne NAWRU (AMECO), filtres HP
λ 1600 et 10 000, moyenne mobile 10 ans) ; ruptures de moyenne (recherche exhaustive, 0 à 3 ruptures, BIC) ; sous-périodes ;
épisodes de récession (délai de résorption de moitié du pic d'écart) ; comparaison internationale sur l'écart au NAIRU
de l'OCDE (6 pays).
Partie B (modèle) : réponse du chômage à un choc de demande temporaire (consommation publique +1 pt de PIB en 2027-2028)
pour plusieurs ρ et sans Z ; demi-vie de résorption après la fin du choc, à comparer aux données et à Mésange.
Usage : d5_vitesse_z.py donnees | modele"""
import sys, re, json, pathlib, numpy as np, pandas as pd
ICI = pathlib.Path(__file__).parent; OUT = ICI / "resultats"; OUT.mkdir(exist_ok=True)
RAW = ICI.parents[2] / "data" / "raw"


def ar1(g):
    import statsmodels.api as sm
    g = g.dropna()
    m = sm.OLS(g.iloc[1:].values, sm.add_constant(g.iloc[:-1].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
    rho, se = float(m.params[1]), float(m.bse[1])
    dv = lambda r: round(np.log(0.5) / np.log(r), 1) if 0 < r < 1 else None  # noqa
    return {"rho_annuel": round(rho, 2), "se": round(se, 2), "demi_vie_ans": dv(rho),
            "demi_vie_IC90": [dv(min(max(rho - 1.645 * se, 1e-3), 0.999)), dv(min(rho + 1.645 * se, 0.999))],
            "n": len(g) - 1, "periode": f"{g.index[0]}-{g.index[-1]}"}


def ruptures(y, kmax=3, hmin=5):
    """Ruptures de moyenne par programmation dynamique (SSR minimale), nombre choisi par BIC."""
    y = np.asarray(y, float); n = len(y)
    ssr = lambda i, j: float(((y[i:j] - y[i:j].mean()) ** 2).sum())  # noqa
    best = {0: (ssr(0, n), [])}
    import itertools
    for k in range(1, kmax + 1):
        cands = []
        for bps in itertools.combinations(range(hmin, n - hmin + 1), k):
            if any(b2 - b1 < hmin for b1, b2 in zip(bps, bps[1:])):
                continue
            pts = (0,) + bps + (n,)
            cands.append((sum(ssr(a, b) for a, b in zip(pts, pts[1:])), list(bps)))
        best[k] = min(cands)
    bic = {k: n * np.log(s / n) + (2 * k + 1) * np.log(n) for k, (s, _) in best.items()}
    k = min(bic, key=bic.get)
    return k, best[k][1], {kk: round(v, 1) for kk, v in bic.items()}


def donnees():
    from statsmodels.tsa.filters.hp_filter import hpfilter
    s = open(RAW / "insee_chomage_bit_001688526.xml").read()
    obs = re.findall(r'TIME_PERIOD="([^"]*)" OBS_VALUE="([^"]*)"', s)
    q = pd.Series({pd.Period(t.replace("-", ""), "Q"): float(v) for t, v in obs}).sort_index()
    ua = q.groupby(q.index.year).mean()
    ua = ua[ua.index <= 2025]
    oe = pd.read_csv(RAW / "ameco_nawru_chomage.csv")
    oe = oe[oe.annee <= 2025].pivot_table(index=["pays", "annee"], columns="var", values="valeur")
    oe.columns = [{"ZNAWRU": "NAIRU", "ZUTN": "UNR"}[c] for c in oe.columns]
    nairu_fr = oe.loc["FRA", "NAIRU"]
    tend = {"NAWRU Commission": nairu_fr.reindex(ua.index),
            "HP λ=1600 (trim.)": hpfilter(q, 1600)[1].groupby(q.index.year).mean().reindex(ua.index),
            "HP λ=10 000 (trim.)": hpfilter(q, 10000)[1].groupby(q.index.year).mean().reindex(ua.index),
            "Moyenne mobile 10 ans": q.rolling(40, center=True, min_periods=20).mean().groupby(q.index.year).mean().reindex(ua.index)}
    R = {"A1 France, période entière": {k: ar1(ua - v) for k, v in tend.items()}}
    # ruptures de moyenne du taux de chômage (le chômage structurel change de niveau)
    k, bps, bic = ruptures(ua.values)
    dates = [int(ua.index[b]) for b in bps]
    R["A2 ruptures de moyenne"] = {"nombre_BIC": k, "debut_des_regimes": dates, "BIC": bic,
                                    "moyennes": [round(float(x.mean()), 2) for x in np.split(ua.values, bps)]}
    pts = [ua.index[0]] + dates + [ua.index[-1] + 1]
    moy = pd.Series(np.concatenate([np.full(b - a, m) for a, b, m in zip(pts, pts[1:], R["A2 ruptures de moyenne"]["moyennes"])]), index=ua.index)
    R["A1 France, période entière"]["Moyennes par régime (ruptures)"] = ar1(ua - moy)
    # sous-périodes (changements de régime)
    R["A3 sous-périodes (écart au NAWRU Commission)"] = {f"{a}-{b}": ar1((ua - tend["NAWRU Commission"]).loc[a:b])
                                                    for a, b in ((1975, 1989), (1990, 2007), (2008, 2025), (1990, 2025))}
    # épisodes : pic d'écart au NAIRU et délai de résorption de moitié
    g = (ua - tend["NAWRU Commission"]).dropna()
    ep = {}
    for deb, fin in ((1984, 1990), (1992, 2001), (1996, 2001), (2009, 2019), (2013, 2019), (2020, 2025)):
        z = g.loc[deb:fin]
        pic = int(z.idxmax()); h = z.loc[pic:]
        sous = h[h <= z.max() / 2]
        ep[f"{deb}-{fin}"] = {"pic": pic, "ecart_pic_pt": round(float(z.max()), 2),
                              "ans_jusqu_a_moitie": int(sous.index[0] - pic) if len(sous) else f"> {fin - pic}"}
    R["A4 épisodes (écart au NAWRU Commission)"] = ep
    # comparaison internationale
    R["A5 écart au NAWRU, 13 pays, 1985-2025"] = {p: ar1((oe.loc[p, "UNR"] - oe.loc[p, "NAIRU"]).loc[1985:2025])
                                              for p in oe.index.get_level_values(0).unique()}
    R["serie"] = {int(k): round(float(v), 2) for k, v in ua.items()}
    R["nairu_ocde"] = {int(k): round(float(v), 2) for k, v in nairu_fr.dropna().items()}
    (OUT / "d5_donnees.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=str))
    print(json.dumps({k: v for k, v in R.items() if k not in ("serie", "nairu_ocde")}, indent=1, ensure_ascii=False, default=str))


def modele():
    sys.path.insert(0, str(ICI.parents[1] / "fiches" / "C"))
    from c_commun import G  # noqa
    import m8_modele as M8
    import dataclasses

    def choc(mod, ex):
        s = ex.conso_publique.copy()
        for t in (2027, 2028):
            s[t] = s[t] * (1 + 0.01 / 0.23)
        ex.conso_publique = s
    def choc_perm(mod, ex):
        s = ex.conso_publique.copy()
        for t in s.index:
            if t >= 2027:
                s[t] = s[t] * (1 + 0.01 / 0.23)
        ex.conso_publique = s
    PERM = len(sys.argv) > 2 and sys.argv[2] == "permanent"
    if PERM:
        sys.argv.pop(2)
    prog = G.Programme("choc", choc_perm if PERM else choc, "choc")
    rows = {}
    for conf in sys.argv[2:] or ["pE1", "pE1_sansZ"]:
        env = G.Environnement.charger(conf, "part_constante")
        rhos = [0.05, 0.10, 0.20, 0.35] if "sansZ" not in conf else [0.10]
        for rho in rhos:
            nom = f"rho_{rho}"
            G.JEUX_PARAMETRES[nom] = {"fermeture_rho": M8.RHO_DEFAUT * rho / G.RHO_V2}
            reg = dataclasses.replace(G.regime_central("R2", "centrale"), parametres=nom)
            r = G.simuler(env, reg); b = r["trajectoire"]
            a = G.simuler(env, reg, prog, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            du = (a.chomage - b.chomage).loc[2027:2046]
            dpib = 100 * np.log(a.pib / b.pib).loc[2027:2046]
            u0 = float(du.loc[2028]) if not PERM else float(du.loc[2027:2030].abs().max() * np.sign(du.loc[2027:2030].sum()))
            apres = du.loc[2029:] if not PERM else du.loc[int(du.loc[2027:2030].abs().idxmax()) + 1:]
            moit = apres[apres.abs() <= abs(u0) / 2]
            cle = (f"{conf} ρ={rho}" if "sansZ" not in conf else f"{conf} (Z gelé)") + (" permanent" if PERM else " temporaire")
            rows[cle] = {"du_2027": round(float(du[2027]), 3), "du_2028": round(u0, 3),
                         "du_2030": round(float(du[2030]), 3), "du_2033": round(float(du[2033]), 3), "du_2040": round(float(du[2040]), 3),
                         "dpib_2028_%": round(float(dpib[2028]), 3), "dpib_2033_%": round(float(dpib[2033]), 3),
                         "demi_vie_ans": int(moit.index[0] - 2028) if len(moit) else "> 18",
                         "chemin": {int(k): round(float(v), 3) for k, v in du.items()}}
            print(cle, {k: v for k, v in rows[cle].items() if k != "chemin"}, flush=True)
    f = OUT / "d5_modele.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    old.update(rows); f.write_text(json.dumps(old, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"donnees": donnees, "modele": modele}[sys.argv[1]]()
