"""Figures et tableaux propres à la version 1.2 (approfondissements et ménage type), à partir de phase9/resultats.
Aucune valeur n'est saisie à la main. Usage : python3 rapport_v12/generer_v12.py (après generer.py et phase9/menage.py)."""
import json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "rapport_v12")]
import numpy as np, pandas as pd
import generer as GN
from generer import plt, FIG, DON, TAB, fr, sauver, zero, horizons, COUL, COURT, NOMS, H, ANS, GRILLE, TXT2

RES = R / "phase9" / "resultats"
D = GN.D
BLEUS = ["#0e3d7e", "#2370cd", "#84b9f3"]
GRIS = "#999999"


def md(nom, df):
    (TAB / f"{nom}.md").write_text(df.to_markdown(index=False) + "\n"); df.to_csv(TAB / f"{nom}.csv", index=False)


def val(c, sim, ind, h):
    r = D[c]["resultats"].get(sim)
    return np.nan if r is None else float(r[ind][H[h]])


# ------------------------------------------------------------------------------------------------ SMIC
def smic():
    from simulateur import executer as X
    grp = list(X.SMIC_GROUPES)
    rows = []
    for g, (e, m) in X.SMIC_GROUPES.items():
        r = {"Groupe de salaire": g, "Part de l'emploi salarié (%)": fr(100 * e, 0, False), "Part de la masse salariale (%)": fr(100 * m, 0, False)}
        for niv in ("basse", "centrale", "haute"):
            r[f"Diffusion {niv} (%)"] = fr(100 * X.SMIC_DIFFUSION[niv][grp.index(g)], 0, False)
        rows.append(r)
    md("v12_smic_groupes", pd.DataFrame(rows))
    sims = [("mesure:L24:v11", "v1.1 : choc agrégé (11 % de diffusion)"), ("mesure:L24:smic_diffusion_basse", "v1.2 : diffusion basse, ε = 0,3"),
            ("mesure:L24:smic_elasticite_0.3", "v1.2 : diffusion centrale, ε = 0,3"), ("mesure:L24", "v1.2 central : diffusion centrale, ε = 0,6"),
            ("mesure:L24:smic_elasticite_1.0", "v1.2 : diffusion centrale, ε = 1,0"), ("mesure:L24:smic_diffusion_haute", "v1.2 : diffusion haute, ε = 1,0")]
    rows = []
    for s, lab in sims:
        rows.append({"Hypothèse": lab, "Salaire réel 5 a (%)": fr(val("melenchon", s, "salaire réel (%)", 5)),
                     "Prix 5 a (%)": fr(val("melenchon", s, "prix (%)", 5)),
                     "Emploi 5 a (milliers)": fr(val("melenchon", s, "emploi (milliers)", 5), 0),
                     "Chômage 5 a (pt)": fr(val("melenchon", s, "chômage (pt)", 5), 2), "Chômage 10 a (pt)": fr(val("melenchon", s, "chômage (pt)", 10), 2),
                     "PIB 10 a (%)": fr(val("melenchon", s, "PIB (%)", 10), 2), "Solde 5 a (pt PIB)": fr(val("melenchon", s, "solde (pt PIB)", 5), 2)})
    md("v12_smic_variantes", pd.DataFrame(rows))
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    cols = ["#bbbbbb", "#84b9f3", "#5a9be8", "#257de0", "#1a5fb0", "#0e3d7e"]
    dd = {}
    for (s, lab), col in zip(sims, cols):
        r = D["melenchon"]["resultats"].get(s)
        if r is None:
            continue
        y = r["chômage (pt)"].reindex(ANS); ax.plot(ANS, y, color=col, lw=2 if s == "mesure:L24" else 1.4, label=lab); dd[lab] = y
    zero(ax); horizons(ax, False); ax.set_title("Hausse du SMIC à 1 700 € nets (L24) seule : chômage, écart à la référence, points", fontsize=8.5)
    ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=7)
    sauver(fig, "v12_smic_chomage", pd.DataFrame(dd))


# ------------------------------------------------------------------------------------------------ fiscalité LFI
def fiscalite():
    import m27_corpus as C
    rows = []
    for v, lab in (("modere", "modéré"), ("central", "central (retenu)"), ("fort", "fort")):
        b = pickle.load(open(RES / f"bareme_{v}.pkl", "rb"))
        c = b["centrale"]["comportements"]["bareme_ir_complet"]
        rows.append({"Barème hypothétique": lab, "Taux marginal supérieur (%)": fr(100 * C.BAREMES_IR_14[v][-1][1], 0, False),
                     "Rendement statique (Md€)": fr(c["statique_M€"] / 1e3, 1),
                     "dont foyers > 82 341 €/part (Md€)": fr(c["statique_hauts_revenus_M€"] / 1e3, 1),
                     "Net, réaction faible (Md€)": fr(c["net_basse_M€"] / 1e3, 1), "Net, central (Md€)": fr(c["net_centrale_M€"] / 1e3, 1),
                     "Net, réaction forte (Md€)": fr(c["net_haute_M€"] / 1e3, 1)})
    md("v12_ir_rendements", pd.DataFrame(rows))
    seuils = [x for x, _ in C.BAREMES_IR_14["central"]]
    rows = []
    for i, s in enumerate(seuils):
        rows.append({"Tranche": i + 1, "Seuil (€ par part, revenus 2025)": f"{s:,.0f}".replace(",", " "),
                     **{f"Taux {lab} (%)": fr(100 * C.BAREMES_IR_14[v][i][1], 0, False) for v, lab in (("modere", "modéré"), ("central", "central"), ("fort", "fort"))}})
    md("v12_ir_baremes", pd.DataFrame(rows))
    # distribution par décile (barème central, statique)
    b = pickle.load(open(RES / "bareme_central.pkl", "rb"))["centrale"]
    dist = pd.DataFrame(b.get("distribution") or [])
    if len(dist):
        dist.to_csv(DON / "v12_ir_distribution.csv", index=False)
    rows = []
    for s, lab in (("A", "central (érosion 10 %)"), ("A:successions_25", "érosion 25 %"), ("A:successions_40", "érosion 40 %"),
                   ("A:successions_50", "érosion 50 %"), ("A:sans_bareme_ir", "programme sans le barème IR"),
                   ("A:bareme_ir_modere", "barème modéré"), ("A:bareme_ir_fort", "barème fort")):
        rows.append({"Simulation (programme LFI complet)": lab, "Solde 5 a (pt PIB)": fr(val("melenchon", s, "solde (pt PIB)", 5), 2),
                     "PIB 10 a (%)": fr(val("melenchon", s, "PIB (%)", 10), 2), "Dette 10 a (pt PIB)": fr(val("melenchon", s, "dette (pt PIB)", 10), 1),
                     "Dette 20 a (pt PIB)": fr(val("melenchon", s, "dette (pt PIB)", 20), 1)})
    md("v12_fiscalite_lfi", pd.DataFrame(rows))
    rows = []
    for s, lab in (("mesure:L04", "érosion 10 % (v1.1)"), ("mesure:L04:erosion_25", "25 %"), ("mesure:L04:erosion_40", "40 %"), ("mesure:L04:erosion_50", "50 %")):
        rows.append({"Successions (L04) seule": lab, "Solde 5 a (pt PIB)": fr(val("melenchon", s, "solde (pt PIB)", 5), 2),
                     "Dette 10 a (pt PIB)": fr(val("melenchon", s, "dette (pt PIB)", 10), 2), "PIB 10 a (%)": fr(val("melenchon", s, "PIB (%)", 10), 2)})
    md("v12_successions", pd.DataFrame(rows))


# ------------------------------------------------------------------------------------------------ 100 Md€
SCEN = [("seul:C1:pole_public", "C1 pôle public bancaire (hors APU, 50 %)"), ("seul:C2a:fonctionnement", "C2a dépense de fonctionnement"),
        ("seul:C2b:transferts", "C2b transferts aux ménages"), ("seul:C2c:subventions", "C2c subventions (baisse d'impôts de production)"),
        ("seul:C3:investissement_public", "C3 investissement public (ε = 0,08)"),
        ("seul:C3:investissement_public_transition", "C3 investissement de transition (ε = 0,04)"),
        ("seul:C3:investissement_public_sans_offre", "C3 investissement sans effet d'offre")]


def cent_milliards():
    rows = []
    for s, lab in SCEN:
        for suf, reg in (("", "taux exogènes"), (":bce", "BCE et prime")):
            k = s + suf
            if k not in D["melenchon"]["resultats"]:
                continue
            tr, rf = D["melenchon"]["trajectoires"].get(k), D["melenchon"]["trajectoires"].get(k + "|ref")
            m = np.nan
            if tr is not None and "m" in tr:
                m = 100 * np.log(tr.m[2031] / rf.m[2031])
            rows.append({"Scénario (100 Md€/an, montée 2028-2030, seul)": lab, "Taux": reg,
                         "PIB 5 a (%)": fr(val("melenchon", k, "PIB (%)", 5)), "PIB 10 a (%)": fr(val("melenchon", k, "PIB (%)", 10)),
                         "PIB pot. 10 a (%)": fr(val("melenchon", k, "PIB potentiel (%)", 10)),
                         "Prix 10 a (%)": fr(val("melenchon", k, "prix (%)", 10)), "Import. 5 a (%)": fr(m),
                         "Solde 5 a (pt)": fr(val("melenchon", k, "solde (pt PIB)", 5)),
                         "Dette 10 a (pt)": fr(val("melenchon", k, "dette (pt PIB)", 10), 0), "Dette 20 a (pt)": fr(val("melenchon", k, "dette (pt PIB)", 20), 0)})
    md("v12_100md", pd.DataFrame(rows))
    rows = []
    for s, lab in [("A", "C1 pôle public (central v1.2)"), ("A:sans_hors_apu", "sans les 100 Md€")] + \
                  [(f"A:{x.split(':', 1)[1]}", lab) for x, lab in SCEN[1:]]:
        rows.append({"Programme LFI avec…": lab, "PIB 10 a (%)": fr(val("melenchon", s, "PIB (%)", 10)),
                     "Chômage 10 a (pt)": fr(val("melenchon", s, "chômage (pt)", 10)), "Solde 5 a (pt)": fr(val("melenchon", s, "solde (pt PIB)", 5)),
                     "Dette 10 a (pt)": fr(val("melenchon", s, "dette (pt PIB)", 10), 0), "Dette 20 a (pt)": fr(val("melenchon", s, "dette (pt PIB)", 20), 0)})
    md("v12_100md_programme", pd.DataFrame(rows))
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.3))
    cols = ["#999999", "#f47230", "#c0392b", "#8e44ad", "#0e3d7e", "#2370cd", "#84b9f3"]
    dd = {}
    for (s, lab), col in zip(SCEN, cols):
        r = D["melenchon"]["resultats"].get(s)
        if r is None:
            continue
        r = r.reindex(ANS)
        axs[0].plot(ANS, r["PIB (%)"], color=col, lw=1.5, label=lab); axs[1].plot(ANS, r["dette (pt PIB)"], color=col, lw=1.5)
        dd[(lab, "PIB")] = r["PIB (%)"]; dd[(lab, "dette")] = r["dette (pt PIB)"]
    axs[0].set_title("PIB, écart à la référence, %", fontsize=8.5); axs[1].set_title("Dette, écart, points de PIB", fontsize=8.5)
    for ax in axs:
        zero(ax); horizons(ax, False); ax.tick_params(labelsize=7.5)
    axs[0].legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2, fontsize=7)
    sauver(fig, "v12_100md", pd.DataFrame(dd))


# ------------------------------------------------------------------------------------------------ RSA
def rsa():
    d = pd.read_csv(RES / "cas_types_rsa_0enf.csv")
    t = d[["situation", "salaire net", "RSA", "prime d'activité", "aide au logement", "revenu disponible net de frais",
           "gain mensuel net de frais", "taux marginal implicite (%)"]].copy()
    t.columns = ["Situation", "Salaire net", "RSA", "Prime d'activité", "Aide logement", "Revenu net de frais", "Gain", "Taux implicite (%)"]
    for c in t.columns[1:]:
        t[c] = t[c].map(lambda x: "—" if pd.isna(x) else f"{abs(x) if abs(x) < 0.5 else x:,.0f}".replace(",", "\u202f"))
    md("v12_rsa_cas_types", t)
    fig, ax = plt.subplots(figsize=(7.0, 2.8))
    comp = [("salaire net", "#257de0"), ("RSA", "#f47230"), ("prime d'activité", "#00b894"), ("aide au logement", "#8e44ad")]
    x = np.arange(len(d))
    bas = np.zeros(len(d))
    for c, col in comp:
        ax.bar(x, d[c], bottom=bas, color=col, width=0.6, label=c, edgecolor="white", linewidth=1); bas += d[c].values
    ax.plot(x, d["revenu disponible net de frais"], "D", color="#222222", ms=5, label="revenu disponible net des frais de reprise [H]")
    for i, v in enumerate(d["revenu disponible net de frais"]):
        ax.text(i + 0.33, v, f"{v:,.0f} €".replace(",", " "), fontsize=7.5, va="center", color=TXT2)
    ax.set_xticks(x, d["situation"], fontsize=7.5); ax.set_ylabel("€ par mois", fontsize=8); ax.grid(axis="y", color=GRILLE, lw=0.6)
    ax.set_title("Sortir du RSA par l'emploi : revenu disponible mensuel (OpenFisca-France, 2026)", fontsize=8.5)
    ax.legend(loc="upper left", fontsize=7, ncol=1)
    sauver(fig, "v12_rsa_cas_types", d)
    rows = []
    for s, lab in (("mesure:H08:v11", "v1.1 : baisse de 30 % du montant (microsimulation)"), ("mesure:H08:rsa_basse", "v1.2 : effectifs −30 %, 1/6 vers l'emploi"),
                   ("mesure:H08", "v1.2 central : effectifs −30 %, 1/3 vers l'emploi"), ("mesure:H08:rsa_haute", "v1.2 : effectifs −30 %, 1/2 vers l'emploi")):
        rows.append({"Traduction de H08": lab, "Emploi 5 a (milliers)": fr(val("philippe", s, "emploi (milliers)", 5), 0),
                     "Emploi 10 a (milliers)": fr(val("philippe", s, "emploi (milliers)", 10), 0),
                     "Chômage 5 a (pt)": fr(val("philippe", s, "chômage (pt)", 5), 2), "Chômage 10 a (pt)": fr(val("philippe", s, "chômage (pt)", 10), 2),
                     "Solde 5 a (pt PIB)": fr(val("philippe", s, "solde (pt PIB)", 5), 2), "Dette 10 a (pt PIB)": fr(val("philippe", s, "dette (pt PIB)", 10), 2)})
    md("v12_rsa_variantes", pd.DataFrame(rows))


# ------------------------------------------------------------------------------------------------ retraites, 35 h
def chaines():
    d = pd.read_csv(RES / "tab_chaines.csv")
    lib = {"L34": "LFI 62 ans (L34)", "P08": "RN 62 ans (P08)", "H05": "Horizons 65 ans (H05)", "H06": "Horizons 37 h (H06)"}
    d = d[d["horizon (ans)"].isin([5, 10])].copy()
    d.insert(0, "Mesure seule", d.pop("mesure").map(lib))
    d.columns = ["Mesure seule", "Horizon (ans)", "Actifs (k)", "Emploi (k)", "Chômage (pt)", "Pensions et prest. (pt PIB)",
                 "Cotis. (pt PIB)", "Conso. (%)", "PIB (%)", "Solde (pt)", "Dette (pt)"]
    for c in d.columns[2:]:
        d[c] = d[c].map(lambda x, c=c: fr(x, 0 if "(k)" in c else 2))
    md("v12_chaines", d)
    rows = []
    for s, lab in (("mesure:H06:v10", "v1.0 : heures non rémunérées (gain de productivité)"),
                   ("mesure:H06:heures_basse", "v1.2 basse : production +15 % des heures"),
                   ("mesure:H06", "v1.2 centrale : production +30 % des heures"), ("mesure:H06:heures_haute", "v1.2 haute : production +70 % des heures")):
        rows.append({"Fin des 35 h (H06) seule": lab, "PIB 5 a (%)": fr(val("philippe", s, "PIB (%)", 5)), "PIB 10 a (%)": fr(val("philippe", s, "PIB (%)", 10)),
                     "Emploi 10 a (milliers)": fr(val("philippe", s, "emploi (milliers)", 10), 0), "Chômage 10 a (pt)": fr(val("philippe", s, "chômage (pt)", 10), 2),
                     "Salaire réel 5 a (%)": fr(val("philippe", s, "salaire réel (%)", 5)), "Prix 5 a (%)": fr(val("philippe", s, "prix (%)", 5)),
                     "Solde 5 a (pt)": fr(val("philippe", s, "solde (pt PIB)", 5), 2), "Dette 10 a (pt)": fr(val("philippe", s, "dette (pt PIB)", 10), 1)})
    md("v12_35h", pd.DataFrame(rows))


# ------------------------------------------------------------------------------------------------ ménage
def menage():
    df = pd.read_csv(RES / "menage_trajectoires.csv")
    meta = json.load(open(RES / "menage_meta.json"))
    c = df[df.variante == "central"]
    ref = c[c["scénario"] == "référence"].set_index("horizon")
    rows = []
    for sc in ["référence", "Mélenchon (LFI)", "Le Pen (RN)", "Philippe (Horizons)"]:
        x = c[c["scénario"] == sc].set_index("horizon")
        for h in ("1 an", "5 ans", "10 ans"):
            r = {"Scénario": {"référence": "Réf.", "Mélenchon (LFI)": "LFI", "Le Pen (RN)": "RN", "Philippe (Horizons)": "Horizons"}[sc], "Horizon": h, "Net cadre (€)": fr(x.loc[h, "net cadre"], 0, False),
                 "Net journaliste (€)": fr(x.loc[h, "net journaliste"], 0, False), "Impôt sur le revenu (€)": fr(x.loc[h, "impôt sur le revenu"], 0, False),
                 "Revenu disponible (€)": fr(x.loc[h, "revenu disponible"], 0, False),
                 "Revenu réel (€ 2026)": fr(x.loc[h, "revenu disponible réel (€ 2026)"], 0, False),
                 "Épargne possible (€)": fr(x.loc[h, "capacité d'épargne"], 0, False)}
            if sc != "référence":
                r["Écart de revenu réel (€ 2026)"] = fr(x.loc[h, "revenu disponible réel (€ 2026)"] - ref.loc[h, "revenu disponible réel (€ 2026)"], 0)
            else:
                r["Écart de revenu réel (€ 2026)"] = "—"
            rows.append(r)
    md("v12_menage", pd.DataFrame(rows))
    rows = []
    for (sc, v), g in df[df.variante != "central"].groupby(["scénario", "variante"]):
        g = g.set_index("horizon"); base = c[c["scénario"] == sc].set_index("horizon")
        rows.append({"Scénario": sc, "Variante": v, **{f"IR {h} (€)": fr(g.loc[h, "impôt sur le revenu"], 0, False) for h in ("5 ans", "10 ans")},
                     **{f"Écart revenu réel {h} (€ 2026)": fr(g.loc[h, "revenu disponible réel (€ 2026)"] - base.loc[h, "revenu disponible réel (€ 2026)"], 0)
                        for h in ("5 ans", "10 ans")}})
    md("v12_menage_variantes", pd.DataFrame(rows))
    t = pd.read_csv(RES / "menage_taux.csv")
    t2 = t.copy()
    for col in t2.columns[2:]:
        t2[col] = t2[col].map(lambda x: fr(x, 2, "écart" in col))
    md("v12_menage_taux", t2)
    g = pd.read_csv(RES / "menage_renegociation.csv")
    piv = g.pivot(index="nouveau taux (%)", columns="année", values="gain net").reset_index()
    piv.columns = ["Nouveau taux (%)"] + [f"Gain net si renégociation en {a} (€)" for a in piv.columns[1:]]
    piv = piv.assign(**{c_: piv[c_].map(lambda x: fr(x, 0)) for c_ in piv.columns[1:]})
    piv["Nouveau taux (%)"] = piv["Nouveau taux (%)"].map(lambda x: fr(x, 1, False))
    md("v12_menage_renegociation", piv)
    s = meta["seuils_renegociation"]
    (TAB / "texte_v12_seuils.md").write_text(
        "La renégociation devient rentable, coûts compris, en dessous d'un taux de "
        + ", ".join(f"{fr(v, 2, False)} % en {a}" for a, v in s.items())
        + f" (mensualité actuelle {fr(meta['mensualite'], 0, False)} €).")
    # figure : revenu disponible réel, écart à la référence
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9))
    hs = ["1 an", "5 ans", "10 ans"]; xb = np.arange(3); w = 0.25
    dd = {}
    for j, (k, sc) in enumerate((("melenchon", "Mélenchon (LFI)"), ("le_pen", "Le Pen (RN)"), ("philippe", "Philippe (Horizons)"))):
        x = c[c["scénario"] == sc].set_index("horizon")
        e = [x.loc[h, "revenu disponible réel (€ 2026)"] - ref.loc[h, "revenu disponible réel (€ 2026)"] for h in hs]
        ir = [x.loc[h, "impôt sur le revenu"] - ref.loc[h, "impôt sur le revenu"] for h in hs]
        axs[0].bar(xb + (j - 1) * w, e, w * 0.9, color=COUL[k], label=COURT[k]); axs[1].bar(xb + (j - 1) * w, ir, w * 0.9, color=COUL[k])
        dd[(sc, "revenu réel")] = e; dd[(sc, "IR")] = ir
    axs[0].set_title("Revenu disponible réel, écart, € de 2026/an", fontsize=8.5); axs[1].set_title("Impôt sur le revenu, écart, €/an", fontsize=8.5)
    for ax in axs:
        ax.axhline(0, color="#888888", lw=0.8); ax.set_xticks(xb, hs, fontsize=8); ax.grid(axis="y", color=GRILLE, lw=0.6)
        ax.tick_params(labelsize=7.5)
    axs[0].legend(fontsize=7.5, loc="lower left")
    sauver(fig, "v12_menage", pd.DataFrame(dd, index=hs))


if __name__ == "__main__":
    for f in (smic, fiscalite, cent_milliards, rsa, chaines, menage):
        try:
            f(); print("ok", f.__name__)
        except Exception as ex:
            print("ÉCHEC", f.__name__, type(ex).__name__, ex)
