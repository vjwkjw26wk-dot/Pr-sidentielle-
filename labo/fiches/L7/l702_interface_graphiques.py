"""Lot 7 — interface de consultation et graphiques, générés depuis livrables/base/<conf>/ (aucun calcul du moteur ici).
Sorties : livrables/interface/index.html (page autonome : sélecteur de configuration, programmes, mesures, Pareto,
déciles ; chaque graphique indique son fichier et ses colonnes sources) ; livrables/figures/<conf>/*.png et
MANIFESTE.csv (figure → fichier source, colonnes, script) pour le rapport et la présentation."""
import json, pathlib, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
RAC = pathlib.Path(__file__).resolve().parents[3]
BASE = RAC / "livrables" / "base"
CONFS = [c for c in ("pG2", "pG1", "pG2b") if (BASE / c).exists()]
NOMS = {"melenchon": "Mélenchon", "le_pen": "Le Pen", "philippe": "Philippe"}
COUL = {"melenchon": "#c0392b", "le_pen": "#1f3a93", "philippe": "#e6a700"}
LIB_CONF = {"pG2": "pG2 — central (corrections du 13 déc.)", "pG1": "pG1 — avant corrections L6-01/L6-02",
            "pG2b": "pG2b — courbe de salaire β = 0,044 (mesures et Pareto)"}
manif, data = [], {}


def lire(conf, f):
    p = BASE / conf / f
    return pd.read_csv(p) if p.exists() else None


def fig(conf, nom, src, cols, fn):
    d = RAC / "livrables" / "figures" / conf; d.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(7, 4)); fn(); plt.tight_layout(); plt.savefig(d / f"{nom}.png", dpi=130); plt.close()
    manif.append({"configuration": conf, "figure": f"figures/{conf}/{nom}.png", "source": f"base/{conf}/{src}",
                  "colonnes": cols, "script": "labo/fiches/L7/l702_interface_graphiques.py"})


for conf in CONFS:
    D = {}
    tr = lire(conf, "programmes_trajectoires.csv")
    if tr is not None and conf != "pG2b":
        D["trajectoires"] = tr.round(3).to_dict(orient="list")
        for ind, lib in (("dette_pt", "Dette publique (écart, points de PIB)"), ("PIB_%", "PIB en volume (écart, %)"),
                         ("emploi_k", "Emploi (écart, milliers)"), ("rdb_reel_%", "Pouvoir d'achat du RDB (écart, %)"),
                         ("chomage_pt", "Chômage (écart, points)"), ("solde_ext_pt", "Solde extérieur (écart, points de PIB)")):
            def f(ind=ind, lib=lib):
                for p in NOMS:
                    s = tr[tr.programme == p]; plt.plot(s.annee, s[ind], color=COUL[p], label=NOMS[p], lw=2)
                plt.axhline(0, color="grey", lw=0.8); plt.title(lib + f" — R2, {conf}"); plt.legend(frameon=False)
            fig(conf, f"programmes_{ind.replace('%', 'pct')}", "programmes_trajectoires.csv", f"programme, annee, {ind}", f)
    dd = lire(conf, "dette_decomposition.csv")
    if dd is not None:
        COMP = [("dep_direct", "dépenses primaires : mesures"), ("dep_indexation", "dépenses : indexation (prix)"),
                ("dep_chomage", "allocations chômage"), ("rec_taux", "recettes : taux de prélèvement"),
                ("rec_induites", "recettes induites (activité, prix)"), ("int_stock", "intérêts : stock"),
                ("int_taux", "intérêts : taux"), ("denominateur_PIB", "PIB nominal (dénominateur)")]
        def f(dd=dd, COMP=COMP):
            d = dd[dd.annee == 2046].set_index("programme").reindex(list(NOMS))
            x = np.arange(3); bas_p, bas_n = np.zeros(3), np.zeros(3)
            cols = plt.cm.tab10.colors
            for i, (c, lib) in enumerate(COMP):
                v = d[c].values
                plt.bar(x, np.where(v > 0, v, 0), bottom=bas_p, color=cols[i], label=lib); bas_p += np.where(v > 0, v, 0)
                plt.bar(x, np.where(v < 0, v, 0), bottom=bas_n, color=cols[i]); bas_n += np.where(v < 0, v, 0)
            plt.scatter(x, d.ecart_dette_pt, color="black", zorder=3, label="écart de dette")
            plt.xticks(x, [NOMS[p] for p in NOMS]); plt.axhline(0, color="grey", lw=0.8)
            plt.title(f"Décomposition de l'écart de dette 2046 (points de PIB) — {conf}"); plt.legend(fontsize=6, frameon=False)
        fig(conf, "dette_decomposition_2046", "dette_decomposition.csv", "programme, annee=2046, composantes", f)
        D["dette_decomposition"] = dd.round(2).to_dict(orient="list")
    em = lire(conf, "incertitude_emulateur.csv")
    if em is not None:
        D["incertitude"] = em.fillna("").to_dict(orient="list")
        def f(em=em):
            e = em[(em.annee == 2046) & (em.indicateur == "dette_pt")].set_index("programme").reindex(list(NOMS))
            y = np.arange(3)
            plt.hlines(y, e.p10, e.p90, color=[COUL[p] for p in NOMS], lw=6, alpha=0.5)
            plt.scatter(e.p50, y, color="black", zorder=3, label="médiane")
            plt.scatter(e.central, y, marker="x", color="red", zorder=3, label="cas central")
            plt.yticks(y, [NOMS[p] for p in NOMS]); plt.axvline(0, color="grey", lw=0.8)
            plt.xlabel("écart de dette 2046 (points de PIB) — intervalle p10-p90")
            plt.title(f"Incertitude conditionnelle aux pondérations (émulateur v3) — {conf}"); plt.legend(frameon=False, fontsize=7)
        fig(conf, "incertitude_dette_2046", "incertitude_emulateur.csv", "indicateur=dette_pt, annee=2046, central, p10, p50, p90", f)
    se = lire(conf, "sensibilites_dette_2046.csv")
    if se is not None:
        def f(se=se):
            s_ = se.set_index("hypothese")
            s_ = s_.drop(index=[i for i in s_.index if i == "pG2"])
            s_[list(NOMS)].plot.barh(ax=plt.gca(), color=[COUL[p] for p in NOMS])
            plt.axvline(0, color="grey", lw=0.8); plt.xlabel("variation de l'écart de dette 2046 (points)")
            plt.title(f"Sensibilité de l'écart de dette 2046 aux hypothèses — {conf}"); plt.legend([NOMS[p] for p in NOMS], frameon=False, fontsize=7)
        fig(conf, "sensibilites_dette_2046", "sensibilites_dette_2046.csv", "hypothese, melenchon, le_pen, philippe", f)
    ph = lire(conf, "par_habitant.csv")
    if ph is not None:
        D["par_habitant"] = ph.round(2).to_dict(orient="list")
    di = lire(conf, "distribution.csv")
    if di is not None:
        D["distribution"] = di.round(1).to_dict(orient="list")
        def f(di=di):
            d = di[di.annee == 2036]
            for i, p in enumerate(NOMS):
                s = d[d.programme == p].sort_values("decile")
                plt.bar(s.decile + (i - 1) * 0.27, s.total_elargi, width=0.27, color=COUL[p], label=NOMS[p])
            plt.axhline(0, color="grey", lw=0.8); plt.xticks(range(1, 11)); plt.xlabel("décile de niveau de vie")
            plt.title(f"Niveau de vie élargi 2036 (€/UC, écart) — {conf}"); plt.legend(frameon=False)
        fig(conf, "distribution_2036", "distribution.csv", "programme, annee=2036, decile, total_elargi", f)
    mv = lire(conf, "mesures_mvpf.csv")
    if mv is not None:
        D["mesures"] = mv.round(3).replace([float("inf")], 1e9).to_dict(orient="list")
        def f(mv=mv):
            plt.scatter(mv.cout_net_VA_Md, mv.cap_VA_Md, color="#555")
            for _, r in mv.iterrows():
                plt.annotate(r.mesure.split("_")[0], (r.cout_net_VA_Md, r.cap_VA_Md), fontsize=7)
            lim = max(mv.cout_net_VA_Md.abs().max(), mv.cap_VA_Md.abs().max())
            plt.plot([-lim, lim], [-lim, lim], ls="--", color="grey", lw=0.8)
            plt.axhline(0, color="grey", lw=0.5); plt.axvline(0, color="grey", lw=0.5)
            plt.xlabel("coût net actualisé (Md€ 2025)"); plt.ylabel("bénéfice pour les ménages (CAP, Md€)")
            plt.title(f"Mesures : coût net et bénéfice (MVPF = pente) — {conf}")
        fig(conf, "mesures_cout_benefice", "mesures_mvpf.csv", "mesure, cout_net_VA_Md, cap_VA_Md", f)
    fr = lire(conf, "pareto_fronts.csv")
    if fr is not None:
        D["fronts"] = fr.round(2).to_dict(orient="list")
        def f(fr=fr):
            for k, c in zip(fr.front.unique(), ("#2e86c1", "#28b463", "#af601a", "#7d3c98")):
                s = fr[fr.front == k].sort_values("moins_dette_pt_2046")
                obj = k.split(" / ")[0]
                plt.plot(-s.moins_dette_pt_2046, s[obj] / s[obj].abs().max(), marker=".", color=c, label=obj)
            plt.xlabel("dette 2046 (écart, points de PIB)"); plt.ylabel("objectif (normalisé)")
            plt.title(f"Fronts de Pareto contre la dette — {conf}"); plt.legend(frameon=False, fontsize=7)
        fig(conf, "pareto_fronts", "pareto_fronts.csv", "front, objectifs, moins_dette_pt_2046", f)
    for n in ("pareto_cibles.csv", "pareto_frequence_front.csv", "programmes_synthese.csv", "immigration.csv", "leviers.csv", "audit_travail.csv"):
        x = lire(conf, n)
        if x is not None:
            D[n[:-4]] = x.round(3).replace([float("inf")], 1e9).fillna("").to_dict(orient="list")
    data[conf] = D
pd.DataFrame(manif).to_csv(RAC / "livrables" / "figures" / "MANIFESTE.csv", index=False)

HTML = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Simulateur Présidentielle — résultats</title>
<style>body{font-family:system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:16px;color:#222}h1{font-size:22px}
h2{font-size:17px;margin-top:28px;border-bottom:1px solid #ddd}table{border-collapse:collapse;font-size:12px}
td,th{border:1px solid #ddd;padding:3px 6px;text-align:right}th{background:#f4f4f4}td:first-child{text-align:left}
.src{font-size:11px;color:#777}.avert{background:#fff7e0;padding:8px;font-size:13px}select{font-size:14px}
svg{background:#fafafa}</style></head><body>
<h1>Simulateur macroéconomique — comparaison des programmes et évaluation des mesures</h1>
<p class="avert">Résultats conditionnels : écarts à un compte de référence conventionnel (législation inchangée), sous
les hypothèses de la configuration choisie. Ce ne sont pas des prévisions ; aucune note globale n'est calculée.</p>
<p>Configuration : <select id="conf"></select> <span id="libconf" class="src"></span></p>
<h2>Programmes : trajectoires (régime R2)</h2>
<p>Indicateur : <select id="ind"></select></p><div id="traj"></div><p class="src" id="srctraj"></p>
<h2>Programmes : synthèse 2030 / 2036 / 2046</h2><div id="synth"></div><p class="src">Source : base/&lt;conf&gt;/programmes_synthese.csv (e1_comparaison)</p>
<h2>Distribution : niveau de vie élargi par décile (2036, €/UC)</h2><div id="dist"></div>
<p class="src">Source : base/&lt;conf&gt;/distribution.csv, colonne total_elargi (statique + indirect + services publics)</p>
<h2>Mesures élémentaires : coût net, bénéfice, MVPF</h2><div id="mes"></div>
<p class="src">Source : base/&lt;conf&gt;/mesures_mvpf.csv (M46 ; VA 2028-2046, taux 3,2 %, régime R0)</p>
<h2>Combinaisons efficaces sous contrainte de dette 2046</h2><div id="cib"></div>
<p class="src">Source : base/&lt;conf&gt;/pareto_cibles.csv (métamodèle additif ; à confirmer par simulation jointe)</p>
<h2>Présence des mesures sur le front de Pareto à cinq objectifs</h2><div id="freq"></div>
<p class="src">Source : base/&lt;conf&gt;/pareto_frequence_front.csv</p>
<script>
const DATA = __DATA__; const LIB = __LIB__;
const NOMS = {melenchon:"Mélenchon", le_pen:"Le Pen", philippe:"Philippe"}, COUL = {melenchon:"#c0392b", le_pen:"#1f3a93", philippe:"#e6a700"};
const IND = {"dette_pt":"Dette (points de PIB)","PIB_%":"PIB (%)","emploi_k":"Emploi (milliers)","chomage_pt":"Chômage (points)",
 "rdb_reel_%":"Pouvoir d'achat du RDB (%)","salaire_reel_%":"Salaire réel (%)","prix_%":"Prix (%)","solde_pt":"Solde public (points de PIB)",
 "emploi_public_k":"Emploi non marchand (milliers)","solde_ext_pt":"Solde extérieur (points de PIB)"};
const fmt = v => (typeof v === "number") ? (Math.abs(v) >= 1e8 ? "∞" : (Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(2))) : v;
function table(obj, cols) { if (!obj) return "<p>non disponible pour cette configuration</p>";
  const n = obj[cols[0]].length; let h = "<table><tr>" + cols.map(c => "<th>" + c + "</th>").join("") + "</tr>";
  for (let i = 0; i < n; i++) h += "<tr>" + cols.map(c => "<td>" + fmt(obj[c][i]) + "</td>").join("") + "</tr>"; return h + "</table>"; }
function lignes(tr, ind) { const W = 760, H = 300, m = 40; const ans = [...new Set(tr.annee)].sort();
  const vals = tr[ind]; const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  const sx = a => m + (a - ans[0]) / (ans[ans.length - 1] - ans[0]) * (W - 2 * m), sy = v => H - m - (v - lo) / ((hi - lo) || 1) * (H - 2 * m);
  let s = `<svg width="${W}" height="${H}"><line x1="${m}" x2="${W - m}" y1="${sy(0)}" y2="${sy(0)}" stroke="#999"/>`;
  for (const p in NOMS) { const pts = tr.programme.map((q, i) => q === p ? `${sx(tr.annee[i])},${sy(vals[i])}` : null).filter(x => x);
    s += `<polyline fill="none" stroke="${COUL[p]}" stroke-width="2" points="${pts.join(" ")}"/>`;
    const k = tr.programme.lastIndexOf(p); s += `<text x="${W - m + 2}" y="${sy(vals[k])}" font-size="11" fill="${COUL[p]}">${NOMS[p]} ${fmt(vals[k])}</text>`; }
  s += `<text x="${m}" y="${H - 10}" font-size="11">${ans[0]}</text><text x="${W - m}" y="${H - 10}" font-size="11" text-anchor="end">${ans[ans.length - 1]}</text>`;
  s += `<text x="4" y="${sy(hi)}" font-size="11">${fmt(hi)}</text><text x="4" y="${sy(lo)}" font-size="11">${fmt(lo)}</text></svg>`; return s; }
function maj() { const c = document.getElementById("conf").value, D = DATA[c]; document.getElementById("libconf").textContent = LIB[c] || "";
  const ind = document.getElementById("ind").value;
  document.getElementById("traj").innerHTML = D.trajectoires ? lignes(D.trajectoires, ind) : "<p>trajectoires : voir pG2 (pG2b ne concerne que les mesures)</p>";
  document.getElementById("srctraj").textContent = `Source : base/${c}/programmes_trajectoires.csv, colonne ${ind} (d8_residus, R2 central)`;
  document.getElementById("synth").innerHTML = D.programmes_synthese ? table(D.programmes_synthese, ["conf","regime","variante","annee","PIB_%","emploi_k","chomage_pt","prix_%","salaire_reel_%","dette_pt"].filter(k => k in D.programmes_synthese)) : "<p>non disponible</p>";
  if (D.distribution) { const d = D.distribution, o = {decile: [...Array(10).keys()].map(i => i + 1)};
    for (const p in NOMS) o[NOMS[p]] = o.decile.map(k => { const i = d.decile.findIndex((x, j) => x === k && d.programme[j] === p && d.annee[j] === 2036); return i >= 0 ? d.total_elargi[i] : NaN; });
    document.getElementById("dist").innerHTML = table(o, ["decile", ...Object.values(NOMS)]); } else document.getElementById("dist").innerHTML = "<p>non disponible</p>";
  document.getElementById("mes").innerHTML = table(D.mesures, ["mesure","cout_net_VA_Md","cap_VA_Md","mvpf","mvpf_hors_services","lecture","emploi_k_2046","PIB_%_2046","dette_pt_2046","D1_%_2036","D10_%_2036"]);
  document.getElementById("cib").innerHTML = table(D.pareto_cibles, ["dette_max_pt","objectif","combinaison","cap_VA_Md","egalite_D1_D10_pt","emploi_k_2036","productivite_%_2046","moins_dette_pt_2046"]);
  const fq = D.pareto_frequence_front; document.getElementById("freq").innerHTML = fq ? table({mesure: fq["Unnamed: 0"], part: fq["0"]}, ["mesure", "part"]) : ""; }
const sc = document.getElementById("conf"); for (const c in DATA) sc.add(new Option(c, c));
const si = document.getElementById("ind"); for (const k in IND) si.add(new Option(IND[k], k));
sc.onchange = maj; si.onchange = maj; maj();
</script></body></html>"""
o = RAC / "livrables" / "interface"; o.mkdir(parents=True, exist_ok=True)
(o / "index.html").write_text(HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False, default=str)).replace("__LIB__", json.dumps(LIB_CONF, ensure_ascii=False)))
print(len(manif), "figures ;", (o / "index.html").stat().st_size // 1024, "ko")
