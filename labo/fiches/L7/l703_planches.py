"""Lot 7 — présentation v3 (20 planches) : source unique → PLANCHES_v3.md, planches_v3.html et PDF (Chrome sans tête).
Chiffres : livrables/base/pG2/ (voir la colonne « source » de chaque planche) ; mécanismes : CARTOGRAPHIE_MECANISMES.md.
Usage : python3 labo/fiches/L7/l703_planches.py"""
import html, pathlib, subprocess, base64
RAC = pathlib.Path(__file__).resolve().parents[3]
L = RAC / "livrables"; FIG = L / "figures" / "pG2"; OUT = L / "presentation"
CAT = {1: "endogène", 2: "paramétrique", 3: "exogène", 4: "absent"}

P = [
 dict(t="Trois programmes, trois trajectoires macroéconomiques",
      m="En 2046, PIB −3,7 % (Mélenchon), −4,6 % (Le Pen), +2,4 % (Philippe) par rapport à la référence ; dette +22, +22 et −10 points de PIB. Philippe est le plus favorable à la dette dans toutes les hypothèses testées ; Mélenchon et Le Pen ne sont pas départagés.",
      table=(["Écart à la référence, 2046 (R2)", "Mélenchon", "Le Pen", "Philippe"],
             [["PIB (%)", "−3,7", "−4,6", "+2,4"], ["PIB par habitant (%)", "−3,7", "−2,6", "+2,4"],
              ["Emploi (milliers)", "−1 100", "−1 380", "+120"], ["Dette (points de PIB)", "+22,2", "+22,3", "−9,8"],
              ["Dette p10 – p90 (émulateur)", "+3 / +41", "+16 / +28", "−32 / −8"],
              ["Niveau de vie D1 / D10, 2036 (€/UC)", "+996 / −4 426", "−864 / −1 617", "−659 / +549"]]),
      notes=["Résultats conditionnels : écarts à une référence à législation inchangée, pas des prévisions.",
             "Aucune note globale : neuf dimensions comparées (croissance, dette, emploi, salaires, inégalités, services publics, productivité, extérieur, soutenabilité)."],
      src="programmes_trajectoires.csv, par_habitant.csv, incertitude_emulateur.csv, distribution.csv"),
 dict(t="Comment lire le simulateur",
      m="Chaque résultat est l'écart entre une trajectoire avec le programme et un compte de référence ; chaque mécanisme a un statut explicite.",
      blocs=[("Ce que produit le modèle", ["Écarts annuels 2027-2047 au compte de référence (même régime budgétaire, même effort imposé)",
                                           "Niveaux absolus = référence + écart : conditionnels à la référence",
                                           "Résultats classés robustes, conditionnels ou exploratoires"]),
             ("Statut des mécanismes", ["1 endogène : équation estimée ou identité résolue dans la boucle",
                                        "2 paramétrique : relation imposée par un paramètre calibré",
                                        "3 exogène : trajectoire donnée", "4 absent"])],
      src="CARTOGRAPHIE_MECANISMES.md"),
 dict(t="Architecture : un modèle annuel bouclé",
      m="Les décisions des ménages, des entreprises, de l'État et du reste du monde sont résolues simultanément chaque année ; la microsimulation des ménages s'y raccorde.",
      archi=True,
      notes=["25 branches marchandes + non-marchand, tableau entrées-sorties de 64 produits, équations estimées 1996-2019.",
             "Ménages : OpenFisca (revenus 2024) pour les mesures fiscales et sociales, M16 pour les effets macroéconomiques, M43 pour les services publics."],
      src="src/m8_modele.py, m10, m16, m43"),
 dict(t="Cartographie : ce qui est modélisé, imposé ou absent",
      m="Le cœur demande-offre-prix-salaires-finances publiques est endogène ; la productivité, la démographie et l'environnement international sont exogènes ; le change, l'immobilier et les crises financières sont absents.",
      table=(["Statut", "Mécanismes"],
             [["1 endogène", "consommation, investissement, emploi par branche, salaires (WS), prix, marges, commerce (exportations, importations), recettes, pensions, chômage indemnisé, intérêts, dette"],
              ["2 paramétrique", "fermeture Z (ρ), u* (coin, SMIC), prime souveraine, règle BCE, effets de richesse, capital public / R&D / éducation, migrations, participation, 37 h, comportements des hauts revenus, distribution dynamique"],
              ["3 exogène", "progrès technique (0,7 %/an), population (Insee), demande et prix mondiaux, énergie, consommation publique en volume"],
              ["4 absent", "taux de change, prix immobiliers, défaillances et crises financières, contagion en zone euro, climat, confiance"]]),
      src="CARTOGRAPHIE_MECANISMES.md (52 mécanismes, emplacement dans le code)"),
 dict(t="Demande : le bouclage revenu-dépense",
      m="Une hausse de la dépense publique de 1 point de PIB relève le PIB de 0,6 % à 10 et 20 ans, mais coûte 18 points de dette en 2046 : le multiplicateur est inférieur à 1 et s'use.",
      chaine=["Dépense publique ou transfert", "Production et emploi", "Revenu disponible", "Consommation, investissement (accélérateur)", "Importations (fuite), prix, taux"],
      blocs=[("Rétroactions", ["Hausse des prix → pouvoir d'achat et compétitivité en baisse", "Dette → prime souveraine → coût d'usage → investissement",
                               "Chômage → retour vers u* par la fermeture Z (ρ)"]),
             ("Choc standard (pG2, R2)", ["Consommation publique +1 pt de PIB : PIB +0,58 % (2036), +0,65 % (2046)",
                                          "Emploi +337 000 (2036), prix +0,65 %, dette +4,0 puis +18,3 points"])],
      cats=[(1, "consommation, investissement, importations"), (2, "fermeture Z, effets de richesse")],
      lim="Pas d'anticipations rationnelles (révision adaptative du revenu permanent, θ) ; politique monétaire de la zone euro peu réactive à la France.",
      src="eP_variantes.csv (choc conso_publique_+1ptPIB)"),
 dict(t="Offre : capital, travail et croissance potentielle",
      m="Le PIB potentiel combine capital et heures structurelles (CES) ; le progrès technique est exogène. Un choc de productivité de +1 % relève le PIB de 0,9 % et réduit la dette de 4,4 points en 2046.",
      chaine=["Investissement", "Stock de capital", "PIB potentiel (CES)", "Écart de production", "Prix, salaires, emploi"],
      blocs=[("Endogène", ["Capital marchand (accumulation)", "Heures structurelles : population active × (1 − u*)"]),
             ("Paramétrique ou exogène", ["Efficience du travail : tendance 0,7 %/an (COR) [exogène]",
                                          "Capital public, R&D, éducation → productivité (M44, élasticités de la littérature)",
                                          "Population active −1 % : PIB −1,4 % (2036), dette +8,9 points (2046)"])],
      cats=[(1, "capital, potentiel"), (2, "M44, composition"), (3, "progrès technique")],
      lim="La productivité ne réagit pas à la demande, à l'innovation ou à la concurrence au-delà de M44 ; aucun effet d'hystérèse.",
      src="eP_variantes.csv (chocs productivite_+1%, population_active_-1%)"),
 dict(t="Marché du travail : salaires et chômage structurel",
      m="Les salaires suivent une courbe WS : le chômage les modère, le coin socio-fiscal et le SMIC relatif déplacent le chômage d'équilibre. Le calibrage de sa pente (β) change d'un facteur 2,4 l'effet emploi des baisses de prélèvements.",
      chaine=["Baisse de cotisations employeurs", "Coût du travail −1 %", "Coin socio-fiscal −0,9 %", "u* −0,5 pt (β Mésange)", "Emploi +164 000 (2046)"],
      blocs=[("Exemple : cotisations employeurs −10 Md€", ["Emploi +77 000 (2030), +202 000 (2036), +164 000 (2046)",
                                                          "La baisse revient aux salariés à long terme (salaire brut ≈ +0,75 %)",
                                                          "Autofinancement 72 % (β = 0,018), 54 % (β = 0,044) ; littérature 40-60 %"]),
             ("Délais", ["Choc de coût immédiat, effet emploi maximal à 8-10 ans, vitesse fixée par ρ"])],
      cats=[(1, "salaires, emploi par branche"), (2, "u*, pente β, Σ, ρ")],
      lim="Un seul marché du travail agrégé (les inadéquations par métier n'agissent que par u*) ; baisses non ciblées sur les bas salaires.",
      src="RAPPORT_lot6 (L6-01), audit_travail.csv"),
 dict(t="Prix, marges et indexations",
      m="Les prix suivent les coûts salariaux unitaires, les prix d'importation et les marges ; les dépenses indexées suivent les prix. Le programme Mélenchon relève les prix de 3,8 % en 2036, ce qui gonfle la dépense indexée de 28 points de dette en 2046.",
      chaine=["Salaires, SMIC, fiscalité indirecte", "Coût salarial unitaire", "Prix de valeur ajoutée (marges, capacités)", "Prix à la consommation", "Prestations et pensions indexées, compétitivité"],
      blocs=[("Endogène", ["Prix par branche, marges, tensions sur les capacités", "Indexation des pensions (M9)"]),
             ("Paramétrique", ["Prestations indexées sur les prix ; paie publique sur le salaire brut privé", "Répercussion de la TVA (taux calibrés)"])],
      cats=[(1, "prix, marges"), (2, "indexations"), (3, "prix mondiaux, énergie")],
      lim="Pas de dynamique propre de l'inflation zone euro en réaction à la France ; marges sans comportement stratégique.",
      src="programmes_trajectoires.csv, dette_decomposition.csv"),
 dict(t="Finances publiques : bases, taux et dépenses",
      m="Les recettes résultent des bases macroéconomiques et des taux, les mesures des ménages sont microsimulées ; les dépenses sont fixées en volume, sauf pensions et chômage, endogènes.",
      chaine=["Mesure (taux, barème, dépense)", "Effet direct (microsimulation, chiffrage)", "Activité, prix, emploi", "Recettes et dépenses induites", "Solde, dette"],
      blocs=[("Endogène", ["Impôts et cotisations sur bases macroéconomiques", "IR, CSG, prestations sous condition de ressources : OpenFisca, ménage par ménage",
                           "Pensions (règles d'âge et de durée), allocations chômage"]),
             ("Conventions", ["Consommation publique : part constante du PIB potentiel", "Postes publics annoncés en effectifs, achats maintenus",
                              "Économies non ventilées au prorata de la dépense"])],
      cats=[(1, "recettes, pensions, chômage"), (2, "règle R2, prestations"), (3, "volume de dépense")],
      lim="Dépense par fonction (éducation, santé) sans effet propre ; réactions comportementales des hauts revenus paramétriques.",
      src="CARTOGRAPHIE_MECANISMES.md"),
 dict(t="Démographie, migrations et population active",
      m="La population suit la projection de l'Insee ; les politiques migratoires et de retraite modifient la population active. Le programme Le Pen réduit la population de 1,37 million et la population active de 0,5 million en 2046.",
      chaine=["Âge de départ, immigration, participation", "Population active (M30)", "Heures structurelles", "PIB potentiel, emploi", "PIB par habitant, pensions, dépenses"],
      blocs=[("Paramétrique", ["Cohortes migratoires : taux d'emploi par durée de séjour (M29)", "Retraites : maintien en emploi des seniors (part estimée)",
                               "Participation : élasticités de la littérature"]),
             ("Exogène", ["Fécondité, mortalité, solde migratoire de référence (Insee, scénario central)"])],
      cats=[(2, "M29, M30, M15"), (3, "projection Insee")],
      lim="Pas d'effet de la politique économique sur la natalité ou l'émigration (hors départs de hauts revenus).",
      src="par_habitant.csv, l803_par_habitant.py"),
 dict(t="Commerce extérieur et compétitivité",
      m="Exportations et importations répondent à la demande et aux prix relatifs ; en change fixe, la compétitivité passe par l'inflation relative. La référence repose sur une dévaluation interne qui rend son solde très sensible aux élasticités.",
      chaine=["Coûts et prix français", "Prix relatifs (export / mondiaux, import / domestiques)", "Parts de marché, pénétration des importations", "Solde extérieur, PIB", "Revenus, emplois"],
      blocs=[("Référence 2025-2046", ["Prix relatif à l'export −7,6 %, prix relatif des importations ≈ +17 %",
                                      "Solde 2046 : −12,2 % (élasticités basses), −7,6 % (centrales), +4,4 % (hautes) ; plage centrale −10 à −2 % [H]"]),
             ("Programmes, écart 2046", ["Solde : +1,0 (Mélenchon), +1,7 (Le Pen), −1,3 (Philippe) point de PIB",
                                         "Dette Mélenchon +17 à +31 points selon les élasticités (prix plus élevés)"])],
      cats=[(1, "exportations, importations"), (3, "demande et prix mondiaux"), (4, "taux de change")],
      fig="programmes_solde_ext_pt.png",
      lim="Élasticités calibrées (Mésange, FR-BDF) : non identifiées sur données annuelles ; pas de compétitivité hors prix endogène.",
      src="commerce_sensibilite.csv, sensibilites_dette_2046.csv"),
 dict(t="Taux d'intérêt et dynamique de la dette",
      m="La dette suit exactement D = D(−1) − solde ; le taux apparent rejoint progressivement le taux de marché (BCE + prime). Dans la référence, r − g ≈ +2,4 points en 2046 : la dette atteint 203 % du PIB.",
      chaine=["Déficit", "Dette / PIB", "Prime souveraine (+3,1 pb/point au-delà de 90 %)", "Taux de marché → taux apparent (cohortes)", "Charge d'intérêts → déficit"],
      blocs=[("Référence R2", ["Dette 116 % (2025), 155 % (2036), 203 % (2046) ; taux apparent 4,6 % ; croissance nominale 2,2 %",
                               "Plus dégradée que les projections publiques (≈ 125-130 % vers 2035) : déficit primaire structurel"]),
             ("Ce qui résiste", ["Productivité 1 % ou sans prime : dette 2046 191-204 %, écarts entre programmes ±5 points"])],
      cats=[(1, "dette, intérêts"), (2, "prime, règle BCE"), (4, "risque de défaut, contagion")],
      lim="Prime estimée hors crise : pas de seuil de rupture ni de crise de financement.",
      src="reference.csv, reference_alternative.csv"),
 dict(t="Traduire un programme en chocs",
      m="Chaque mesure du corpus est traduite en chocs sur les variables du modèle, avec les mêmes conventions pour les trois programmes.",
      table=(["Programme", "Mesures principales → canaux"],
             [["Mélenchon", "fiscalité du capital et des hauts revenus (microsimulation) ; dépenses sociales et publiques (+20 000 postes) ; SMIC, point d'indice ; retraite à 60 ans → prix, salaires, recettes, population active"],
              ["Le Pen", "retraite à 62 ans ; restriction de l'immigration (M29) ; TVA énergie ; économies non ventilées (20,7 Md€) → population active, dépenses, prix"],
              ["Philippe", "âge 65 ans, 37 heures ; −250 000 postes publics ; RSA −30 % des effectifs ; cotisations +25 Md€ contre impôts de production −25 Md€ → offre de travail, dépenses, coûts"]]),
      notes=["Résidu comptable des variantes < 0,4 point de PIB ; règle R2 : effort de la référence imposé à chaque programme."],
      src="src/m27_corpus.py, src/m25_programmes.py"),
 dict(t="Croissance et emploi : offre de travail contre demande",
      m="Philippe gagne en PIB par l'offre de travail (âge, durée) ; Le Pen perd par la baisse de la population active ; Mélenchon perd par les coûts et la compétitivité, malgré un soutien initial de la demande.",
      fig="programmes_PIB_pct.png", fig2="programmes_emploi_k.png",
      notes=["PIB 2030 / 2036 / 2046 : Mélenchon −0,5 / −4,3 / −3,7 % ; Le Pen −2,0 / −3,3 / −4,6 % ; Philippe −0,1 / +1,6 / +2,4 %.",
             "Chômage 2046 : +1,8 (Mélenchon), −0,5 (Le Pen : moins d'actifs), +1,0 point (Philippe)."],
      src="programmes_trajectoires.csv"),
 dict(t="Par habitant : production et démographie",
      m="Le PIB par habitant sépare la production de la démographie. Chez Le Pen, la baisse du PIB (−4,6 %) se répartit entre la production par habitant (−2,6 %) et la population (−2,0 %).",
      table=(["2046, écart (%)", "PIB", "Population", "PIB par habitant", "Revenu disponible réel par habitant"],
             [["Mélenchon", "−3,7", "0", "−3,7", "−0,1"], ["Le Pen", "−4,6", "−2,0", "−2,6", "0,0"], ["Philippe", "+2,4", "0", "+2,4", "+0,5"]]),
      notes=["Le PIB par habitant n'est pas le pouvoir d'achat : le niveau de vie par unité de consommation (M16) baisse dans tous les déciles chez Le Pen.",
             "Population : projection Insee ; écart Le Pen issu de M29 (restriction de l'immigration)."],
      src="par_habitant.csv"),
 dict(t="Dette : deux écarts de +22 points aux causes opposées",
      m="Mélenchon : dépenses et indexation sur des prix plus élevés (+67 points) au-delà des recettes (−45). Le Pen : perte d'activité, donc de recettes et de PIB nominal (+45). Philippe : économies de dépenses.",
      fig="dette_decomposition_2046.png",
      notes=["Décomposition exacte (résidu 10⁻¹³) : recettes induites / taux de prélèvement, dépenses directes / indexation / chômage, intérêts stock / taux, dénominateur.",
             "Niveaux de dette (≈ 225 % en 2046 pour Mélenchon et Le Pen) conditionnels à la référence R2."],
      src="dette_decomposition.csv, l802_decomposition_dette.py"),
 dict(t="Distribution et services publics",
      m="Mélenchon redistribue vers les déciles 1 à 9 au détriment du 10e ; Le Pen réduit le niveau de vie de tous ; Philippe réduit celui des déciles 1 à 9 et augmente celui du 10e.",
      fig="distribution_2036.png",
      notes=["Niveau de vie élargi 2036 = direct (microsimulation) + indirect (M16) + services publics (au coût).",
             "Services publics : +721, −460, −324 €/UC en moyenne ; cohérence micro-macro ≤ 0,8 point."],
      src="distribution.csv"),
 dict(t="Sensibilités et incertitude conditionnelle",
      m="La vitesse de retour à l'équilibre (ρ), la pente salariale (β) et la compétitivité-prix dominent l'incertitude. Philippe est toujours le plus bas ; l'ordre Mélenchon / Le Pen n'est pas tranché (≈ 50/45 selon les pondérations).",
      fig="sensibilites_dette_2046.png", fig2="incertitude_dette_2046.png",
      table=(["Dette 2046 (points)", "central", "p10", "médiane", "p90"],
             [["Mélenchon", "+22", "+3", "+22", "+41"], ["Le Pen", "+22", "+16", "+21", "+28"], ["Philippe", "−10", "−32", "−19", "−8"]]),
      notes=["Probabilités conditionnelles aux pondérations retenues (216 états) : pas des probabilités objectives.",
             "Philippe : l'état central ne pèse que 2,5 % ; médiane −19 points contre −10 au central (β, ρ, φ)."],
      src="sensibilites_dette_2046.csv, incertitude_emulateur.csv, incertitude_decomposition_central.csv"),
 dict(t="Évaluer les mesures : MVPF et arbitrages",
      m="Le MVPF rapporte le bénéfice des ménages au coût net pour les finances publiques ; le PIB et les économies ne sont pas des bénéfices. SMIC +5 %, baisses d'IS et d'impôts de production sont peu efficaces ; les baisses de prélèvements sur le travail le sont si β est celui de Mésange.",
      fig="mesures_cout_benefice.png",
      notes=["Noyau du front de Pareto (quel que soit β) : âge légal, 37 h, successions, allocations chômage, formation.",
             "Combinaisons simulées conjointement : +0,7 à +1,4 point de dette par rapport à l'additivité."],
      src="mesures_mvpf.csv, pareto_frequence_front.csv, pareto_combinaisons_jointes.csv"),
 dict(t="Ce qui est robuste, conditionnel ou absent",
      m="Le sens des effets sur le PIB, la dette de Philippe et de Le Pen et la distribution est robuste ; l'ampleur des dettes, l'ordre Mélenchon / Le Pen et l'efficacité des baisses de prélèvements sont conditionnels.",
      table=(["", "Contenu"],
             [["Robuste", "PIB et PIB par habitant 2046 (signes) ; Philippe dette la plus basse ; Le Pen dette en hausse dans tous les états ; profils par décile ; faible efficacité du SMIC +5 %, de l'IS et des impôts de production"],
              ["Conditionnel", "ampleur des dettes (ρ, β, compétitivité) ; ordre Mélenchon / Le Pen ; MVPF des baisses de prélèvements (β) ; niveaux absolus (référence R2)"],
              ["Absent ou non résolu", "change, immobilier, crises financières ; déficit primaire structurel de la référence ; dépenses par fonction ; valeur du temps libre ; non-additivité des combinaisons"]]),
      src="RAPPORT_v2 §12, registre_lacunes.yaml"),
]


def img(nom):
    f = FIG / nom
    return f"data:image/png;base64,{base64.b64encode(f.read_bytes()).decode()}" if f.exists() else ""


def tableau(t):
    h, rows = t
    return "<table><tr>" + "".join(f"<th>{html.escape(x)}</th>" for x in h) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


ARCHI = """<div class="archi">
<div class="bx m">Ménages<br><small>consommation, logement, épargne, revenu disponible</small></div>
<div class="bx e">Entreprises (25 branches)<br><small>production, emploi, investissement, prix, marges</small></div>
<div class="bx a">Administrations publiques<br><small>recettes, dépenses, pensions, dette</small></div>
<div class="bx r">Reste du monde<br><small>exportations, importations, prix et demande mondiaux</small></div>
<div class="bx t">Marché du travail<br><small>salaires WS, u*, population active</small></div>
<div class="bx f">Taux et financement<br><small>BCE, prime souveraine, crédit</small></div>
<div class="bx dm">Ménages microsimulés<br><small>OpenFisca, M16, M43 : déciles</small></div>
<div class="bx p">Long terme<br><small>capital, potentiel CES, M44, démographie</small></div>
</div>"""


def page(i, s):
    H = [f'<section><div class="hd"><span class="no">{i}</span><h1>{html.escape(s["t"])}</h1></div>',
         f'<div class="msg">{html.escape(s["m"])}</div><div class="corps">']
    gauche = []
    if s.get("archi"):
        gauche.append(ARCHI)
    if s.get("chaine"):
        gauche.append('<div class="ch">' + '<span class="fl">→</span>'.join(f'<span class="et">{html.escape(x)}</span>' for x in s["chaine"]) + "</div>")
    if s.get("table"):
        gauche.append(tableau(s["table"]))
    for titre, puces in s.get("blocs", []):
        gauche.append(f'<div class="bl"><h3>{html.escape(titre)}</h3><ul>' + "".join(f"<li>{html.escape(p)}</li>" for p in puces) + "</ul></div>")
    for n in s.get("notes", []):
        gauche.append(f'<p class="nt">{html.escape(n)}</p>')
    figs = [f for f in (s.get("fig"), s.get("fig2")) if f]
    if figs:
        H.append('<div class="g">' + "".join(gauche) + '</div><div class="d">' + "".join(f'<img src="{img(f)}">' for f in figs) + "</div>")
    else:
        H.append('<div class="plein">' + "".join(gauche) + "</div>")
    H.append("</div>")
    pied = []
    if s.get("cats"):
        pied.append(" · ".join(f'<b class="c{c}">{CAT[c]}</b> {html.escape(x)}' for c, x in s["cats"]))
    if s.get("lim"):
        pied.append(f"<b>Limite :</b> {html.escape(s['lim'])}")
    pied.append(f"Source : livrables/base/pG2/ — {html.escape(s['src'])}")
    H.append('<div class="pd">' + "<br>".join(pied) + f'<span class="pg">{i} / {len(P)}</span></div></section>')
    return "".join(H)


CSS = """@page{size:1280px 720px;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'DejaVu Sans',Arial,sans-serif;color:#1d2433}
section{width:1280px;height:720px;padding:30px 44px 0 44px;page-break-after:always;position:relative;overflow:hidden}
.hd{display:flex;align-items:center;gap:14px;border-bottom:3px solid #1f3a93;padding-bottom:8px}.no{background:#1f3a93;color:#fff;font-weight:700;border-radius:6px;padding:3px 10px;font-size:18px}
h1{font-size:30px;margin:0;color:#1f3a93}.msg{background:#eef2fb;border-left:6px solid #1f3a93;padding:12px 16px;margin:14px 0;font-size:20px;line-height:1.35}
.corps{display:flex;gap:24px;height:470px}.g{flex:1.05;overflow:hidden}.d{flex:1;display:flex;flex-direction:column;gap:6px;align-items:center}.d img{max-width:100%;max-height:232px}
.d img:only-child{max-height:465px}.plein{width:100%}
table{border-collapse:collapse;font-size:17px;width:100%;margin:6px 0}th{background:#1f3a93;color:#fff;padding:7px 10px;text-align:left}td{border-bottom:1px solid #d6dbe6;padding:7px 10px;vertical-align:top}
.ch{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin:6px 0 10px 0}.et{background:#fff4d6;border:1px solid #e6a700;border-radius:6px;padding:8px 10px;font-size:16px;max-width:230px}.fl{color:#e6a700;font-weight:700;font-size:24px}
.bl h3{font-size:18.5px;margin:8px 0 2px 0;color:#1f3a93}.bl ul{margin:3px 0 6px 22px;padding:0;font-size:17px;line-height:1.4}.nt{font-size:17px;margin:6px 0;color:#333}
.pd{position:absolute;bottom:10px;left:44px;right:44px;font-size:12.5px;color:#555;border-top:1px solid #ccc;padding-top:5px;line-height:1.4}.pg{position:absolute;right:0;bottom:0;font-weight:700}
.c1{color:#1e8449}.c2{color:#b9770e}.c3{color:#566573}.c4{color:#c0392b}
.archi{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0}.bx{border-radius:8px;padding:14px;font-weight:700;font-size:19px;color:#fff;min-height:120px}.bx small{font-weight:400;font-size:15px;display:block;margin-top:4px}
.m{background:#2e86c1}.e{background:#1f3a93}.a{background:#7d3c98}.r{background:#117a65}.t{background:#b9770e}.f{background:#922b21}.dm{background:#5d6d7e}.p{background:#1e8449}"""

doc = f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head><body>" + "".join(page(i + 1, s) for i, s in enumerate(P)) + "</body></html>"
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "planches_v3.html").write_text(doc)
pdf = OUT / "Presentation_simulateur_v3.pdf"
subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", str(OUT / "planches_v3.html")], check=True, capture_output=True)
# Markdown (même source)
md = ["# Présentation v3 — mécanismes et résultats (20 planches, configuration pG2)", "",
      "Source unique : `labo/fiches/L7/l703_planches.py` (génère ce fichier, `planches_v3.html` et le PDF). Chiffres : `livrables/base/pG2/` ; statuts des mécanismes : `CARTOGRAPHIE_MECANISMES.md`.", ""]
for i, s in enumerate(P, 1):
    md += [f"## {i}. {s['t']}", "", f"**Message.** {s['m']}", ""]
    if s.get("chaine"):
        md += ["Chaîne causale : " + " → ".join(s["chaine"]), ""]
    if s.get("table"):
        h, rows = s["table"]; md += ["| " + " | ".join(h) + " |", "|" + "---|" * len(h)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]
    for t_, pu in s.get("blocs", []):
        md += [f"*{t_}* :"] + [f"- {p}" for p in pu] + [""]
    md += [f"- {n}" for n in s.get("notes", [])]
    if s.get("cats"):
        md.append("Statut : " + " ; ".join(f"{CAT[c]} ({x})" for c, x in s["cats"]))
    if s.get("lim"):
        md.append(f"Limite : {s['lim']}")
    for f in (s.get("fig"), s.get("fig2")):
        if f:
            md.append(f"Figure : `figures/pG2/{f}`")
    md += [f"Source : {s['src']}", ""]
(OUT / "PLANCHES_v3.md").write_text("\n".join(md))
print(pdf, pdf.stat().st_size // 1024, "ko")
