# P0 — 37 heures (Philippe) : cohérence macro-micro (13 déc. 2026)

## Problème
La traduction macroéconomique (simulateur/executer.py, `temps_travail`) suppose qu'une part C = 0,5 de l'emploi passe de
35 à 37 heures payées (+5,7 % pour les couverts, +2,86 % en moyenne), avec exonération de cotisations (programme H06) et
une élasticité de la production aux heures de 0,7. La distribution dynamique (M16) appliquait la hausse moyenne de
salaire à TOUS les salariés, cadres au forfait compris : gain surestimé pour le haut de la distribution.

## Population couverte (M48, microsimulation M10, revenus 2024)
- Variables disponibles : salarié (STAT), temps complet / partiel (TP), catégorie (GS), contrat (EMPL). Absentes :
  heures habituelles, régime de décompte (forfait jours), secteur public / privé.
- Forfait jours : 15,1 % des salariés à temps complet du privé, dont 84,2 % de cadres (Dares, 2024) ⇒ probabilité de
  forfait d'un cadre à temps complet 58,5 %, d'un non-cadre 3,0 % ; les cadres décomptés en heures restent couverts.
- Salariés à temps complet hors forfait : 62,3 % de l'emploi ; part δ déjà durablement au-delà de 37 h payées non
  observée, déduite de la couverture retenue (C = 0,5 ⇒ δ = 0,20 ; C = 0,35 ⇒ δ = 0,44 ; C = 0,65 impossible : plafond 0,62).
- Couverture en masse salariale ω = 0,491 pour C = 0,5 : la hausse moyenne de la traduction (+2,86 %) est cohérente avec
  la microsimulation (5,7 % × 0,491 = 2,8 %) : pas de correction macroéconomique justifiée.

## Correction
M16 : la part du salaire par tête imputable aux 37 heures (log Philippe − log Philippe sans 37 h, même configuration)
est attribuée aux seuls salariés couverts, à masse constante (pas de double compte) ; le reste de la variation des
salaires reste réparti uniformément. Appliquée à pG2 (l403).

## Effets mesurés (pG2, R2)
Contribution macroéconomique des 37 heures en 2046 (Philippe − Philippe sans 37 h) : PIB +1,6 %, emploi +32 000,
salaire réel +2,0 %, dette −2,2 points. Sensibilité : couverture 0,35 / 0,65 → PIB +1,1 / +2,1 %, dette −1,7 / −2,7 ;
élasticité production-heures 0,5 / 0,9 → dette +0,2 / −4,6 points.
Niveau de vie élargi de Philippe 2036 (€/UC), avant → après : D1 −659 → −677 ; D2 −668 → −711 ; D5 −404 → −346 ;
D9 −218 → −162 ; D10 +549 → +318. Contribution des 37 heures (2036, couverture 0,5) : D1 +28, D5 +303, D10 +1 180 €/UC
(répartition uniforme : D10 +1 411).

## Non représenté
Heures effectives et forfaits non observés individuellement (probabilités) ; fonction publique non distinguée ;
salariés déjà au-delà de 37 heures qui perdraient des majorations d'heures supplémentaires ; accords d'entreprise ;
intensification du travail ; offre de travail des couverts (refus d'heures) ; effets sur la santé et les temps partiels.

## Erreur de méthode corrigée en cours de travail
Une première traduction « sans 37 h » avait été produite sans charger l'environnement p5 (spécification du marché du
travail antérieure) : elle donnait à tort une contribution des 37 heures de +28 points de dette et −728 000 emplois.
Contrôle désormais obligatoire : la traduction centrale refaite doit reproduire exactement celle en cache (vérifié).
