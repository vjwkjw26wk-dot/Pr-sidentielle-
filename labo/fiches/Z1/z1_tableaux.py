"""Chantier Z1 — tableaux du rapport à partir de resultats/z1_scenarios.csv et z1_sensibilites.csv.
Sortie : resultats/z1_tableaux.md"""
import numpy as np
import pandas as pd
import z1_commun as Z

d = pd.read_csv(Z.OUT / "z1_scenarios.csv")
PROGS = ["melenchon", "le_pen", "philippe", "productivite_+1%", "pop_active_-1%", "depense_+1pt"]
L = ["# Z1 — tableaux (R2 centrale, effort de la référence imposé, écarts à la référence du même monde)", ""]

# 1. origine de l'écart u − u* (p13)
L += ["## 1. Origine de l'écart u − u* qui alimente Zdev (p13)", "",
      "ΔN* = ΔPA (à u* de référence) − PA·Δu* ; Δu* = Δu_base (composition, migrations) + coin socio-fiscal + SMIC ; "
      "écart u − u* = 100 (N* − N)/PA. Milliers et points.", "",
      "Δu = 100 (N_réf − N)/PA (emploi) + 100 N_réf (1/PA_réf − 1/PA) (offre de travail).", "",
      "| Choc | Fermeture | Année | ΔPA | ΔN* dont PA | dont u* | Δu* pt | dont u_base | coin | SMIC | ΔN (emploi) | Δu pt | dont PA | dont N | Δ(u − u*) pt | Zdev % PIB |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
nr = pd.read_csv(Z.OUT / "z1_niveaux_reference.csv", index_col=0)
for conf in ("p13", "pZ0"):
    p = d[d.conf == conf].set_index(["programme", "annee"])
    for pr in PROGS:
        for t in Z.HOR:
            x = p.loc[(pr, t)]
            pab, nb = float(nr.pa[t]), float(nr.emploi[t]); paa = pab + x.pa_k
            du_n, du_pa = -100 * x.emploi_k / paa, 100 * nb * (1 / pab - 1 / paa)
            L.append(f"| {pr} | {conf} | {t} | {x.pa_k:+.0f} | {x.nstar_pa_k:+.0f} | {x.nstar_ustar_k:+.0f} | {x.ustar_pt:+.2f} | "
                     f"{x.ustar_base_pt:+.2f} | {x.ustar_coin_pt:+.2f} | {x.ustar_smic_pt:+.2f} | {x.emploi_k:+.0f} | "
                     f"{x.chomage_pt:+.2f} | {du_pa:+.2f} | {du_n:+.2f} | {x.gap_pt:+.2f} | {x.zdev_pib:+.2f} |")
L.append("")

# 2. part imputable à Z (p13 − pZ0)
COLS = [("PIB_pct", "PIB %"), ("emploi_k", "Emploi k"), ("chomage_pt", "Chômage pt"), ("prix_pct", "Prix conso %"),
        ("solde_ext_pt", "Solde ext. pt PIB"), ("dette_pt", "Dette pt PIB")]
L += ["## 2. Résultat imputable à Zdev : p13 (Z intégral) − pZ0 (Z gelé à la référence)", "",
      "| Choc | Année | Zdev % PIB | " + " | ".join(f"{n} p13 | {n} pZ0 | {n} Z" for _, n in COLS) + " |",
      "|---|---|---|" + "---|" * (3 * len(COLS))]
q = d.set_index(["conf", "programme", "annee"])
for pr in PROGS:
    for t in Z.HOR:
        a, b = q.loc[("p13", pr, t)], q.loc[("pZ0", pr, t)]
        cells = []
        for c, _ in COLS:
            f = "{:+.0f}" if c == "emploi_k" else "{:+.2f}"
            cells += [f.format(a[c]), f.format(b[c]), f.format(a[c] - b[c])]
        L.append(f"| {pr} | {t} | {a.zdev_pib:+.2f} | " + " | ".join(cells) + " |")
L.append("")

# 3. scénarios de fermeture
CONFS = [("p13", "p13 (Z)"), ("pZ0", "sans Z"), ("pZb05", "|Z| ≤ 0,5 %"), ("pZb1", "|Z| ≤ 1 %"), ("pZr05", "ρ / 2")]
C3 = [("PIB_pct", "PIB %", "{:+.2f}"), ("emploi_k", "Emploi k", "{:+.0f}"), ("gap_pt", "u − u* pt", "{:+.2f}"),
      ("prix_pct", "Prix %", "{:+.2f}"), ("solde_ext_pt", "Solde ext.", "{:+.2f}"), ("dette_pt", "Dette pt", "{:+.1f}"),
      ("zdev_pib", "Zdev %", "{:+.2f}")]
L += ["## 3. Scénarios de fermeture (configurations expérimentales)", ""]
for pr in PROGS:
    L += [f"### {pr}", "", "| Fermeture | Année | " + " | ".join(n for _, n, _ in C3) + " |", "|---|---|" + "---|" * len(C3)]
    for c, nom in CONFS:
        for t in Z.HOR:
            x = q.loc[(c, pr, t)]
            L.append(f"| {nom} | {t} | " + " | ".join(f.format(x[k]) for k, _, f in C3) + " |")
    L.append("")

# 4. plausibilité : tendance 2041-2046 (pente annuelle) de l'écart u − u*, des prix et du solde extérieur
L += ["## 4. Plausibilité : pentes annuelles 2041-2046 (divergence ?) et ratio de résorption de u − u*", "",
      "Résorption = 1 − |u − u*|₂₀₄₆ / max |u − u*| (0 : aucune ; 1 : complète).", "",
      "| Choc | Fermeture | pente u − u* pt/an | pente prix %/an | pente solde ext. pt/an | pente dette pt/an | résorption |",
      "|---|---|---|---|---|---|---|"]
for pr in PROGS:
    for c, nom in CONFS:
        s = d[(d.conf == c) & (d.programme == pr)].set_index("annee")
        w = s.loc[2041:2046]
        sl = {k: float(np.polyfit(w.index, w[k], 1)[0]) for k in ("gap_pt", "prix_pct", "solde_ext_pt", "dette_pt")}
        res = 1 - abs(s.gap_pt[2046]) / max(float(s.gap_pt.abs().max()), 1e-9)
        L.append(f"| {pr} | {nom} | {sl['gap_pt']:+.3f} | {sl['prix_pct']:+.3f} | {sl['solde_ext_pt']:+.3f} | {sl['dette_pt']:+.2f} | {res:.2f} |")
L.append("")

# 5. sensibilités (mission 4)
f = Z.OUT / "z1_sensibilites.csv"
if f.exists():
    s = pd.read_csv(f)
    cen = d[d.annee.isin(Z.HOR) & d.conf.isin(["p13", "pZ0"])].assign(sensibilite="central")
    s = pd.concat([cen[s.columns.intersection(cen.columns)], s], ignore_index=True)
    s.to_csv(Z.OUT / "z1_sensibilites_complet.csv", index=False)
    SENS = ["central", "phillips2", "asym1", "kappa2", "commerce_mesange", "commerce_haut", "psi_taux04", "combine"]
    L += ["## 5. Que remplace Z ? Sensibilité aux paramètres des canaux explicites (2046)", "",
          "Zdev p13 et écart u − u* sans Z (pZ0) ; « part remplacée » = 1 − Zdev(sens.)/Zdev(central) : part de Zdev "
          "que le canal renforcé rend inutile ; Δu* : déplacement du chômage structurel (phillips2 et asym1 le modifient).", "",
          "| Choc | Sensibilité | Δu* pt | Zdev p13 % PIB | part remplacée | u − u* p13 | u − u* pZ0 | PIB p13 | PIB pZ0 | Prix pZ0 | Solde ext. pZ0 | Dette p13 | Dette pZ0 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    k = s[s.annee == 2046].set_index(["sensibilite", "conf", "programme"])
    for pr in PROGS:
        z0 = float(k.loc[("central", "p13", pr)].zdev_pib)
        for sn in SENS:
            if (sn, "p13", pr) not in k.index:
                continue
            a, b = k.loc[(sn, "p13", pr)], k.loc[(sn, "pZ0", pr)]
            L.append(f"| {pr} | {sn} | {a.ustar_pt:+.2f} | {a.zdev_pib:+.2f} | {1 - a.zdev_pib / z0 if abs(z0) > 1e-6 else float('nan'):+.2f} | "
                     f"{a.gap_pt:+.2f} | {b.gap_pt:+.2f} | {a.PIB_pct:+.2f} | {b.PIB_pct:+.2f} | {b.prix_pct:+.2f} | {b.solde_ext_pt:+.2f} | "
                     f"{a.dette_pt:+.1f} | {b.dette_pt:+.1f} |")
    L.append("")
(Z.OUT / "z1_tableaux.md").write_text("\n".join(L))
print("\n".join(L))
