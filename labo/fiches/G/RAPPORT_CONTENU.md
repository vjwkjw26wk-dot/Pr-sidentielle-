# Rapport principal — storyboard final et contenu des diapositives (projet, non figé)

Configuration A1, lecture A, branche `simulation-globale`. Données : `labo/fiches/G/rapport_materiaux/*.csv`, produites par `g09_materiaux.py`. Contrôles préalables : `CONTROLES_G.md`.

**Conventions de rédaction**
- Tous les chiffres sont des écarts à une référence commune, en points de PIB ou en %.
- **Pastilles de statut**, sur les 11 variantes de lecture A (u\* bas, haut, historique ; ρ 0,10 et 0,35 ; γ −0,66 et −0,25 ; sans Z ; sans prime souveraine ; référence sans règle budgétaire) :
  - **R** : robuste aux variantes ;
  - **C(x)** : conditionnel à l’hypothèse x ;
  - **NC** : non concluant.
- Tous les résultats restent conditionnels à la maquette elle-même (A1).
- **Les fourchettes sont des plages de sensibilité entre variantes, jamais des intervalles de confiance**. Le mot « intervalle » est proscrit ; on écrit « plage entre variantes ».
- Aucun résultat du rapport v40 n’est repris dans les conclusions. Le v40 n’apparaît qu’en diapositive 18.

---

## Partie 1 — Cadre

### 1. Trois programmes passés au même modèle : ce qu’ils changent pour l’activité, l’emploi, les prix et les finances publiques (2027-2036)
- Les programmes Mélenchon (LFI), Le Pen (RN) et Philippe (Horizons) sont simulés avec les mêmes conventions.
- Encadré : « Ce rapport compare des écarts à une référence commune ; ce ne sont pas des prévisions. Il ne classe pas les programmes. »

### 2. Méthode : des mesures annoncées aux écarts macroéconomiques
- Schéma : mesures du corpus (66) → traduction (canaux, hypothèses [H]) → modèle (branches, prix et salaires, marché du travail, finances publiques, dette) → écarts à la référence.
- Lecture A : les mesures telles qu’annoncées, avec la règle budgétaire de la référence figée. Il n’y a pas de réaction budgétaire au déficit créé par le programme.
- Retour progressif au chômage structurel (fermeture ρ = 0,20, demi-vie d’environ 5 ans) : principale convention, examinée en diapositive 17.
- Statut : méthode. Annexes A et I.

### 3. La référence est une trajectoire de dérive, pas une prévision
- Visuel : dette de référence 120 % (2027) → 134 % (2031) → 157 % (2036) ; chômage 8,3 → 8,9 % ; intérêts 3,0 → 5,9 % du PIB.
- C’est plus que les projections externes. Oxford Economics (octobre 2025) prévoit environ 125 % en 2035 en scénario central, environ 145 % en cas de blocage politique.
- Ce qui ne dépend pas de la référence : les écarts de PIB, d’emploi, de prix et de solde en 2031 et 2036. Ils sont identiques avec une référence sans règle budgétaire ou sans prime de risque.
- Ce qui en dépend : l’ampleur des écarts de dette. Environ la moitié de l’écart de 2036 vient d’un effet de dénominateur (variation du PIB × dette de référence).
- Source : s03_references.csv. Annexe J.

### 4. Ce qui est modélisé et ce qui ne l’est pas
- Visuel : barres empilées par candidat (modélisée, simplifiée, partielle, non modélisée) : Mélenchon 15/14/1/6, Le Pen 2/7/1/6, Philippe 2/2/2/8, objectifs inclus dans les non modélisées.
- Messages :
  - Philippe est le programme le moins chiffré : la moitié de ses mesures ne sont pas modélisables.
  - Les absences chiffrables ne changent aucun signe. Le Pen sans ses 17,5 Md€ d’économies de retraite non détaillées : dette +2,2 pts en 2036. Philippe sans les +20 % pour les enseignants : dette −0,8 pt en 2036.
- Source : s04_couverture.csv, s04_omissions_quantifiees.csv. Annexe B.

## Partie 2 — Résultats économiques (2031 et 2036 au premier plan)

### 5. Vue d’ensemble à 5 et 10 ans
Tableau de bord : 3 programmes × 2 horizons × 8 indicateurs, valeur A1, plage entre variantes et pastille. Source : s05_tableau_de_bord_2031_2036.csv.

| 2031 / 2036 | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| PIB réel | −0,5 % NC / −3,0 % C(Z) | −2,3 % R / −3,4 % R | +0,3 % NC / +2,5 % R |
| Emploi | −49 k NC / −667 k C(Z) | −727 k R / −1 022 k R | −574 k R / −107 k NC |
| Chômage | −0,9 pt R / +0,6 pt NC | −0,3 pt R / −0,3 pt R | +1,9 pt R / +1,2 pt R |
| Prix à la consommation | +3,5 % R / +4,0 % R | −0,5 % R / −0,4 % R | −0,1 % NC / −1,3 % R |
| Salaire réel | +3,6 % R / +3,6 % R | +0,1 % NC / +0,4 % R | +3,4 % R / +2,4 % R |
| Pouvoir d’achat (RDB réel) | +1,4 % R / +0,6 % C(ρ) | −0,8 % R / −1,2 % R | 0,0 NC / +0,4 % NC |
| Solde public | +1,5 pt R / +0,1 pt NC | −0,7 pt R / −1,4 pt R | −0,3 pt C(ρ) / +0,6 pt NC |
| Dette publique | −13,3 pts R* / −12,8 pts R* | +5,1 pts R* / +11,3 pts R* | +1,6 pt R* / +0,4 pt NC |

\* R* : signe robuste ; ampleur conditionnelle au niveau de la référence (diapositive 3).

### 6. Activité : Le Pen recule nettement, Philippe progresse ; Mélenchon recule à 10 ans si l’économie converge vers son potentiel
- Visuel : courbes annuelles de l’écart de PIB réel 2027-2036, valeur A1 et enveloppe des variantes.
- Le Pen : −2,3 % (2031) et −3,4 % (2036), **R**.
- Philippe : +2,5 % (2036), **R**.
- Mélenchon : −3,0 % en 2036, **C(Z)**. Sans fermeture, l’écart est nul. L’écart mesure la baisse du potentiel (coût du travail, 62 ans).
- Ordre du PIB : Philippe > Mélenchon > Le Pen en 2046 dans toutes les variantes. En 2036, l’ordre change dans 3 variantes sur 11 (Le Pen et Mélenchon s’échangent).
- Source : s06_s13_series_annuelles_enveloppes.csv.

### 7. Emploi : trois mécanismes différents
- Visuel : barres de l’emploi en 2036, décomposées par groupe de canaux.
- **Le Pen** : −1,0 M d’emplois (R), surtout parce que la population active est réduite (62 ans, immigration : −0,84 M). Le chômage baisse légèrement (−0,3 pt, R).
- **Mélenchon** : −0,67 M (C(Z)). L’emploi public et les dépenses ajoutent +0,46 M ; le coût du travail (SMIC, cotisations) retire −0,50 M ; la retraite à 62 ans et la population active retirent −0,62 M.
- **Philippe** : chômage +1,9 pt en 2031 et +1,2 en 2036 (R), à cause des 37 heures et de la baisse de l’emploi public. Le relèvement à 65 ans soutient l’emploi (+0,37 M).
- Source : s14_canaux_2031_2036.csv.

### 8. Prix et salaires
- Mélenchon : salaires réels +3,6 % et prix +4,0 % en 2036 (R). SMIC +15 %, cotisations et point d’indice.
- Philippe : prix −1,3 % en 2036 (R), salaires réels +2,4 % (R).
- Le Pen : prix −0,4 % (R, baisse de la TVA sur l’énergie).
- Mention : le niveau des prix dépend de la réaction salariale (γ). Les signes ne changent pas.

### 9. Pouvoir d’achat : des effets moyens modestes, des effets redistributifs nets
- Moyenne macroéconomique (RDB réel) en 2036 :
  - Mélenchon +0,6 % (C(ρ), plage entre variantes 0 à +2,4) ;
  - Le Pen −1,2 % (R) ;
  - Philippe +0,4 % (NC).
- Distribution, recalculée sous A1 :
  - **Le Pen** : 1er décile −6,5 %, dernier décile −1,6 %, déciles intermédiaires proches de 0 (2036 ; fiabilité vérifiée).
  - **Philippe** : 1er décile −5,9 % (baisse des effectifs du RSA, R) ; moyenne non concluante.
  - **Mélenchon** : profil fortement progressif. L’écart entre 1er et dernier décile est de +10 pts en 2036 (plage +9,9 à +11,5) : **C**, profil relatif seulement. Les niveaux par décile ne sont **pas publiés**, car la microsimulation et le compte macroéconomique s’écartent de 2,3 pts.
- Source : s09b_deciles_publiables.csv, s09b_profil_D1_moins_D10.csv.

### 10. Consommation et investissement
- Mélenchon : investissement +10,6 % (2031) et +8,9 % (2036), R, porté par le pôle public bancaire (100 Md€ par an hors administrations, hypothèse [H] de montée en charge). Consommation +1,1 % en 2031 (R), puis NC.
- Le Pen : consommation −0,9 % puis −1,5 % (R) ; investissement −0,5 à −0,7 % (R).
- Philippe : investissement +0,6 % puis +1,4 % (R) ; consommation +1,1 % en 2036 (C(Z)).

## Partie 3 — Finances publiques

### 11. Recettes et dépenses : trois stratégies budgétaires
- Écarts de recettes et de dépenses en points de PIB, en 2031 et 2036 :
  - Mélenchon : recettes +2,1 et +2,2 (R) ; dépenses +0,7 et +2,1 (C(Z)) ;
  - Le Pen : recettes +0,3 et +0,4 (R) ; dépenses +1,0 et +1,8 (R) ;
  - Philippe : recettes −0,5 et −0,7 (R) ; dépenses −0,1 (NC) et −1,3 (C(Z)).

### 12. Dette à 5 et 10 ans : Mélenchon la réduit, Le Pen l’augmente, l’effet de Philippe est indéterminé
- Mélenchon : −13,3 pts en 2031, −12,8 en 2036 ; signe R (plages −17 à −10 et −32 à −4).
- Le Pen : +5,1 et +11,3 ; signe R (plage +9 à +13 en 2036).
- Philippe : +1,6 en 2031 (R), +0,4 en 2036 (NC, plage −5 à +11).
- Ordre en 2031 : Mélenchon < Philippe < Le Pen, identique dans toutes les variantes.
- Encadré : environ la moitié de l’ampleur vient de l’effet de dénominateur, sur une référence très endettée (C, référence).

### 13. À 20 ans : un éventail de scénarios, pas une prévision
- Visuel : éventail 2027-2046 par programme (valeur A1 et enveloppe des variantes), sans aucune densité ni probabilité.
- Dette 2046 :

| Programme | Plage entre variantes | Valeur A1 | Statut |
|---|---|---|---|
| Le Pen | +17 à +38 | +32 | signe R, ampleur C |
| Mélenchon | −64 à +12 | −4 | NC |
| Philippe | −24 à +22 | −15 | C(Z) : négatif dans toutes les variantes avec fermeture |

- Restent robustes en 2046 : le PIB (Philippe > Mélenchon > Le Pen) et l’emploi de Le Pen et de Mélenchon (en baisse).
- Message : au-delà de 10 ans, la dette dépend de la vitesse du retour au plein emploi, de la prime de risque et du niveau de la référence.
- Source : s13_eventail_2046.csv.

### 14. D’où viennent les écarts de dette à 10 ans
- Visuel : barres par groupe de canaux en 2036, avec une barre « interaction » visible.
- Mélenchon : prélèvements −20 et dépenses −10 (dynamique nominale) ; population active +5 ; interaction +13.
- Le Pen : population active et seniors +11,5 (62 ans, immigration) ; niveaux et TVA +4,4 ; prestations +2,5.
- Philippe : bascule fiscale +10,7, compensée par la population active (−6,3), le coût et la durée du travail (−8,8) et les prestations (−3,7).
- Mention obligatoire : décomposition non additive, à lire comme des ordres de grandeur.

### 15. Tenir les objectifs annoncés : l’effort budgétaire nécessaire (lecture B)
- Diapositive unique. **Ce n’est pas une trajectoire économique réalisable** : c’est l’effort qu’il faudrait ajouter aux mesures pour suivre les cibles. Effort supplémentaire cumulé en 2032, en points de PIB :
  - Le Pen : 10 pts (cible de déficit de 3 % en 2030) ;
  - Philippe : 9,3 pts (2,5 % en 2032) ;
  - Mélenchon : 5 pts (stabilisation de la dette en 2032).
- Même au rythme d’ajustement maximal de la lecture B (2 pts de PIB par an), les cibles de Le Pen et de Philippe ne sont pas atteintes à la date annoncée : déficit de 5,3 % en 2030 pour Le Pen et de 3,2 % en 2032 pour Philippe.
- Statut : C (référence). L’effort requis est d’autant plus grand que la référence dérive.
- Source : s15_lecture_B_effort.csv. Annexe G.

## Partie 4 — Robustesse et limites

### 16. Ce qui tient et ce qui dépend des hypothèses
- Visuel : matrice résultats × familles de variantes (u\*, ρ, γ, sans Z, référence), avec pastilles.
- Robustes :
  - Le Pen : activité, emploi, consommation et pouvoir d’achat en baisse, dette en hausse ;
  - Mélenchon : prix, salaires réels, investissement et recettes en hausse, dette en baisse jusqu’en 2036 ;
  - Philippe : PIB, investissement et salaire réel en hausse, chômage en hausse jusqu’en 2036.
- Conditionnels : le PIB et l’emploi de Mélenchon en 2036 (Z), le pouvoir d’achat de Mélenchon (ρ), l’ampleur des écarts de dette (référence).
- Non concluants : la dette de Philippe en 2036, la dette de Mélenchon en 2046, le pouvoir d’achat de Philippe.
- Source : g03_robustesse.csv. Annexe E.

### 17. La principale incertitude : comment l’économie revient au plein emploi
- Explication pédagogique : le modèle de demande ne ramène pas seul l’économie vers son chômage structurel. Une fermeture (Z) le fait, à une vitesse ρ que les données ne permettent pas d’identifier : demi-vie de 4 à 7 ans entre ρ 0,10 et 0,35.
- Illustration : dette de Mélenchon en 2046 de −24 (ρ 0,10) à +10 (ρ 0,35), et −64 sans fermeture.
- Le chômage structurel (u\*) propre à chaque programme n’agit sur les résultats que par cette fermeture.
- Annexe I.

### 18. Ce que cette version change par rapport au rapport v40
- Pont v40 → A1, cinq étapes cumulatives : dette 2036 / 2046 en points, valeur v40 recalculée → A1 :
  - Mélenchon : −16,6 / −23,3 → −12,8 / −3,8 ;
  - Le Pen : +8,8 / +19,1 → +11,3 / +32,4 ;
  - Philippe : +11,9 / +29,7 → +0,4 / −14,8.
- Les causes sont des corrections du socle, pas un recalibrage :
  - (i) **socle v2** : fermeture et transmission prix-salaires reconstruites, fermeture des variantes sur le chômage structurel. C’est l’étape principale : la dette de Philippe passe de +12 à 0 en 2036, et le pouvoir d’achat de Mélenchon de +2,2 % à 0 ;
  - (ii) **autres dépenses** indexées sur les prix et non plus sur le PIB nominal : +11 à +12 pts en 2046 pour Mélenchon et Le Pen ;
  - (iii) **demande résiduelle** (Z) non imputée aux ménages ;
  - (iv) **réaction salariale** révisée ;
  - (v) **chômage structurel** recalculé mesure par mesure : suppression d’un double compte sur le SMIC, cotisations recalées sur l’évaluation du CICE.
- Conclusions du v40 abandonnées :
  - le gain de pouvoir d’achat d’environ 2 % pour Mélenchon, présenté comme robuste ;
  - la hausse de la dette de Philippe à 10 ans.
- Source : s18_pont_v40_A1.csv. Annexe H.

### 19. Limites du modèle
- La fermeture (Z) est une demande résiduelle sans agent identifié. Dans la référence, cette demande résiduelle vaut 1,6 % du PIB en 2036 et 3,8 % en 2046 ; l’identité emplois-ressources n’est bouclée que par ce résidu explicite.
- Une partie des mesures n’est pas chiffrée par les candidats (diapositive 4).
- La prime de risque souveraine dépend d’une estimation sur données historiques ; il n’y a ni effet de confiance ni crise de financement.
- La distribution est partielle : pas de niveaux par décile pour Mélenchon.
- Mécanismes manquants avant de pouvoir retirer Z : rappel monétaire, compétitivité-prix, épargne des ménages, investissement lié au potentiel, estimation conjointe des salaires et du chômage structurel.

## Partie 5 — Conclusion

### 20. Cinq enseignements, sans classement unique
1. **Le Pen** : moins d’activité (−3,4 % en 2036), moins d’emplois (−1 M) et plus de dette (+11 pts en 2036), sous toutes les hypothèses testées. Le recul de la population active en est le moteur principal.
2. **Mélenchon** : une dette plus faible à 5 et 10 ans (−13 pts), des prix et des salaires réels plus élevés, un profil redistributif marqué. L’activité recule à 10 ans si l’économie converge vers son potentiel ; le pouvoir d’achat moyen change peu.
3. **Philippe** : davantage d’activité (+2,5 % en 2036) mais plus de chômage à moyen terme (37 heures) ; un effet sur la dette indéterminé à 10 ans ; le premier décile recule (RSA). C’est le programme le moins chiffré.
4. **Au-delà de 10 ans**, les écarts de dette dépendent d’hypothèses non identifiables (retour au plein emploi, prime de risque, niveau de la référence) : ils sont présentés en éventail, sans probabilité.
5. **Tenir les cibles de déficit annoncées** exigerait un effort supplémentaire de 5 à 10 pts de PIB d’ici 2032.

---

## Annexes (hors décompte)
| Annexe | Contenu | Données |
|---|---|---|
| A | Configuration A1 : paramètres, statuts, différences avec p5 ; empreinte et tests | CONFIGURATION_A1.md, empreinte_A1.json |
| B | Les 66 mesures : classe, canal, hypothèse [H], commentaire ; effets des omissions | g02_couverture.csv, g08_omissions.csv |
| C | Chômage structurel par mesure (révision Z6), sources (CICE, Sénat 2025, Kramarz-Philippon, Le Barbanchon et al.) | DOSSIER_Z6 §1 |
| D | Trajectoires annuelles 2026-2047 : 22 indicateurs, référence et 3 programmes | g01_A1_annuel.csv |
| E | Robustesse : 11 variantes, tableau complet, classements par indicateur | g03_*.csv |
| F | Décomposition par canaux, 2031-2046, avec interactions | g04_canaux_*.csv |
| G | Lecture B : cibles, efforts annuels, dépassement après 2032 | g01_V_B_annuel.csv, s15 |
| H | Pont v40 → A1 par étape | g06_pont_*.csv |
| I | Fermeture Z : comptabilité, ρ et demi-vies, rôle de u\*, sans Z | DOSSIER_Z5, DOSSIER_Z6 |
| J | Audit : identités, référence et comparaison externe, portée des écarts (dénominateur, prime, position cyclique) | CONTROLES_G.md, DOSSIER_G §5 |
| K | Distribution : méthode M16, contrôle micro/macro, résultats publiés et écartés | g07_*.csv, CONTROLES_G.md |
| L | Sources et registre des incertitudes (G-01 à G-08, Z, A2) | registre_lacunes.yaml |
