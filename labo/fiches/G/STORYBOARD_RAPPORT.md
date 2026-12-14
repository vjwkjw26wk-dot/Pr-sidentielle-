# Storyboard du rapport principal (environ 20 diapositives, hors annexes) — à valider

Ce storyboard est soumis à validation : aucun PDF ni PowerPoint ne sera produit avant l’accord sur les résultats et le plan.
Données : `labo/fiches/G/resultats` (configuration A1). Chaque diapositive porte un message-titre, un visuel, sa source et un statut :
- **R** : robuste ;
- **C** : conditionnel à une hypothèse ;
- **NC** : non concluant.

## Partie 1 — Cadre (diapositives 1 à 4)
1. **Titre et question.** « Trois programmes, une même maquette : ce qu’ils changent pour l’activité, l’emploi, les prix et les finances publiques, 2027-2047. » Encadré : écarts à une référence commune, pas des prévisions.
2. **Méthode en une page.** Schéma : mesures → traduction → modèle (branches, prix-salaires, finances publiques) → écarts à la référence. Lecture A (mesures annoncées, règle budgétaire figée) ; lecture B en annexe.
3. **La référence commune est un scénario de dérive, pas une prévision.** Graphique : dette de référence 120 → 157 → 216 %, chômage 8,3 → 9,5 %. Message : les niveaux ne sont pas commentés, seuls les écarts le sont ; les écarts à 20 ans sont amplifiés par la boule de neige.
4. **Ce qui est modélisé et ce qui ne l’est pas.** Barres empilées (traduites, simplifiées, objectifs, non modélisées) par candidat, avec la liste des omissions qui comptent : 17,5 Md€ de retraites pour Le Pen, enseignants et famille pour Philippe, exonérations au-delà de 2 SMIC pour Mélenchon.

## Partie 2 — Résultats comparés (diapositives 5 à 10)
5. **Vue d’ensemble.** Tableau de bord en 3 colonnes × 6 indicateurs (PIB, emploi, prix, pouvoir d’achat, solde, dette) en 2031 et 2036, avec la pastille R/C/NC sur chaque cellule.
6. **Activité : Philippe en hausse, Mélenchon et Le Pen en baisse ; l’ordre est stable dans toutes les variantes.** Courbes annuelles du PIB réel (écart en %). Statut R.
7. **Emploi et chômage : trois mécanismes différents.** Mélenchon par le coût du travail, Le Pen par la population active, Philippe par la durée du travail et la population active. Barres emploi / population active / chômage. Statut R en 2036 sauf Philippe en 2046.
8. **Prix et salaires : Mélenchon relève salaires réels et prix ; Philippe et Le Pen baissent légèrement les prix.** Statut R.
9. **Pouvoir d’achat moyen : effets modestes, de −1,8 % (Le Pen, 2046) à +1,4 % (Mélenchon, 2031) ; le gain de Mélenchon s’efface avec le temps.** Fourchettes par variante. Statut : C ou NC pour Mélenchon. Encadré : révision du +2,2 % du rapport v40.
10. **Consommation et investissement.** Investissement de Mélenchon +9 à +11 % (pôle public) ; consommation de Le Pen −1,5 à −2,3 %. Statut R.

## Partie 3 — Finances publiques (diapositives 11 à 15)
11. **Recettes et dépenses : trois stratégies.** Mélenchon : +2 pts de recettes et +2 de dépenses ; Philippe : −0,7 de recettes et −1,3 à −2,6 de dépenses ; Le Pen : +1,8 à +3,7 de dépenses. Barres empilées.
12. **Dette à 5 et 10 ans : Mélenchon la réduit, Le Pen l’augmente, Philippe est neutre.** −13 / +11 / 0 pts en 2036 ; ordre stable dans 9 variantes sur 9 en 2031. Statut R (Mélenchon, Le Pen) ; NC (Philippe).
13. **Dette à 20 ans : seule la hausse Le Pen est robuste.** Éventail par variante (+17 à +38 pour Le Pen ; −64 à +12 pour Mélenchon ; −24 à +22 pour Philippe). Message : au-delà de 10 ans, le résultat dépend du mode de retour au plein emploi (Z, ρ).
14. **D’où viennent les écarts de dette.** Barres par groupe de canaux en 2036 : recettes pour Mélenchon, dépenses et population active pour Le Pen, bascule fiscale contre population active pour Philippe. Mention : non additif en 2046.
15. **Tenir les objectifs annoncés coûterait 7 à 14 points de PIB d’effort supplémentaire au milieu des années 2030** (lecture B). Message : les cibles de déficit sont hors de portée sans effort massif dans une référence qui dérive. Statut C (référence).

## Partie 4 — Robustesse et limites (diapositives 16 à 19)
16. **Ce qui tient, ce qui dépend des hypothèses.** Matrice résultats × variantes (u\*, ρ, γ, sans Z), avec pastilles.
17. **La principale incertitude : comment l’économie revient au plein emploi.** Explication pédagogique de la fermeture Z et de ρ (demi-vie de 4 à 7 ans) ; effet sur la dette de Mélenchon et de Philippe.
18. **Ce que cette version change par rapport au rapport v40.** Pont v40 → A1 : la dette de Philippe passe de +11 à 0 en 2036, le pouvoir d’achat de Mélenchon de +2,2 à +0,6 %, la dette de Le Pen en 2046 de +21 à +32. Les causes sont des corrections du socle (audits), sans recalibrage.
19. **Limites du modèle.** Identité emplois-ressources bouclée par un résidu, mesures non chiffrées, absence de rétroaction des marchés financiers sur les taux, pas d’effet de confiance. Liste courte des cinq mécanismes manquants.

## Partie 5 — Conclusion (diapositive 20)
20. **Cinq enseignements, sans classement unique.**
    - Le Pen : moins d’activité et plus de dette, quelles que soient les hypothèses.
    - Mélenchon : moins de dette à 10 ans, au prix de l’activité et de l’emploi ; un pouvoir d’achat peu changé.
    - Philippe : plus d’activité, un effet sur la dette indéterminé à 10 ans.
    - Les résultats au-delà de 10 ans sont conditionnels.
    - Ce qui reste à mesurer.

## Annexes (hors décompte)
| Annexe | Contenu | Source |
|---|---|---|
| A | Configuration A1 : paramètres, statuts, différences avec p5 | labo/CONFIGURATION_A1.md |
| B | Traduction mesure par mesure, couverture, hypothèses [H] | g02_couverture.csv, m27 |
| C | u\* par mesure (révision Z6) | DOSSIER_Z6 §1 |
| D | Trajectoires annuelles complètes, 22 indicateurs × 4 scénarios | g01_A1_annuel.csv |
| E | Robustesse : tableau complet, classements | g03_*.csv |
| F | Décomposition par canaux (2031, 2036, 2046) | g04_canaux_*.csv |
| G | Lecture B : cibles, efforts, dépassement | g01_V_B_annuel.csv |
| H | Pont v40 → A1 | g06_pont_*.csv |
| I | Fermeture Z : comptabilité, ρ, demi-vies, sans Z | DOSSIER_Z5, DOSSIER_Z6 |
| J | Audit : identités, référence, ordres de grandeur, comparaison externe | DOSSIER_G §5 |
| K | Sources et registre des incertitudes | sources.yaml, registre_lacunes.yaml |

## Points à valider avant la production
1. La lecture A comme lecture principale, la lecture B en diapositive unique (15) et en annexe.
2. Les horizons commentés : 2031 et 2036 au premier plan ; 2046 présenté en éventail seulement.
3. La présentation explicite des révisions par rapport au v40 (diapositive 18).
4. Pas de distribution par décile dans cette version : la microsimulation n’a pas été refaite sous A1. À arbitrer : la refaire, ou reprendre le v40 en le signalant.
