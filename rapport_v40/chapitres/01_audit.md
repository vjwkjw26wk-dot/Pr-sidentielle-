# Audit contradictoire et corrections apportées depuis la version 3.0
\label{ch:audit}

## Démarche

L'audit avait un seul mandat : **chercher ce qui pourrait invalider les résultats** plutôt que les défendre. Il a été
conduit en quatre volets confiés à des auditeurs distincts (agents spécialisés) :

- le pouvoir d'achat et l'inflation ;
- la dette et les finances publiques ;
- l'efficacité des mesures et les combinaisons ;
- la traduction des programmes.

Chaque auditeur a reproduit les résultats publiés, testé des contre-hypothèses par des simulations ciblées et inscrit
chaque anomalie au registre du projet. Une anomalie y est décrite par :

- le résultat ou le mécanisme concerné ;
- le problème et son niveau de certitude ;
- sa cause probable ;
- son incidence chiffrée ;
- la correction proposée.

Le cycle a suivi la séquence suivante :

1. audit ;
2. classement des anomalies ;
3. corrections ciblées, chacune signalée dans le code par son identifiant ;
4. tests de non-régression et simulations ciblées ;
5. recalibrage de la référence ;
6. nouvelle campagne complète ;
7. audit de cohérence des nouveaux résultats.

La version 3.0 est conservée (résultats archivés et rapport) pour la traçabilité.

## Ce qui a été trouvé

L'audit a relevé **45 anomalies**. Elles sont classées en quatre catégories :

- **A, erreur avérée** : à corriger impérativement ;
- **B, mécanisme insuffisamment modélisé** : à améliorer ;
- **C, hypothèse incertaine** : à traiter par sensibilité ;
- **D, limite ou défaut de présentation** : à documenter.

Le registre complet figure en annexe \ref{ann:registre}. Les plus importantes sont résumées ci-dessous.

**Erreurs avérées corrigées (A).**

| Anomalie | Effet sur la v3.0 | Correction |
|---|---|---|
| Microsimulation : les agents publics recevaient la hausse du salaire marchand **et** le point d'indice (double compte) | niveau de vie Mélenchon 2036 surestimé d'environ 0,7 point | salaires alignés sur la masse salariale totale (marchande et publique) |
| Microsimulation : l'écart de pensions dû à l'âge de départ était appliqué à tous les nouveaux retraités, de façon cumulative | perte des retraités Mélenchon (−1,4 %) attribuée à tort au retard de revalorisation | écart porté par les seules personnes qui partent à une autre date que dans la référence |
| Chômage structurel incohérent avec l'équation de salaire (asymétrie) | effets d'emploi des mesures salariales sous-estimés (Mélenchon : −170 000 emplois de plus) | pente effective cohérente |
| Impôts sur les produits (TVA, accises) proportionnels à la consommation au taux de 32 % au lieu d'environ 13 % | toute hausse de consommation rapportait 2,5 fois trop d'impôts indirects : coût des transferts sous-estimé, rendement des économies sous-estimé | seule la part assise sur la consommation des ménages la suit |
| Point d'indice absent du PIB nominal | dette Mélenchon favorable d'environ 1 à 1,7 point | inclus |
| « Coût de l'immigration » (Le Pen) : 15 Md€ sans démographie, au-delà du maximum atteignable | dette Le Pen favorable d'environ 1,8 point en 2036 | paquet migratoire explicite (chapitre \ref{ch:traduction}) |
| Composantes de la population active effacées quand deux traductions se cumulent | variante démographique de la v3.0 non interprétable | transmission par composantes |
| Blocs de mesures : montant microsimulé du programme complet attaché à chaque bloc | bloc « TVA » de Le Pen faux (signe de l'effet sur l'emploi) | montants par mesure |
| Impôts de production : effet transitoire sur les prix, sans retour d'IS | effet d'une baisse sous-estimé | effet permanent et IS |
| Logements sociaux 100 % additionnels | une dépense réduisait la dette | additionnalité 0,5 |
| Coût de la consommation publique sous-estimé de 8 % | — | rapporté au bon agrégat |
| Productivité transmise en niveau (cause du défaut de la v3.0 sur les sensibilités) | — | transmise en écart |

**Mécanismes améliorés (B).**

- **Diffusion du SMIC par niveau de salaire** dans la microsimulation : la v3.0 appliquait la même hausse à tous les
  salariés.
- **37 heures** : couverture partielle et heures payées.

**Hypothèses fragiles requalifiées (C).**

- **Droits de succession** : l'érosion centrale passe de 10 à 25 % (10-40 %), pour tenir compte de l'assurance vie, des
  donations anticipées et du démembrement.
- **Emploi des seniors** : il fonde l'effet du retour à 62 ans.
- **Investissement « hors administrations publiques »** du programme Mélenchon : il porte 41 % de sa baisse de dette.
- **Loyers** : ils restent indexés sur les prix passés.

Ces trois dernières hypothèses sont publiées en fourchettes.

**Limites documentées (D).**

- La valeur des services publics n'entre pas dans le niveau de vie monétaire.
- Le modèle ne contient pas de durée du travail.
- L'échantillon ne permet pas de cibler une mesure par nationalité.
- Les chocs d'offre sont absorbés lentement (encadré du chapitre \ref{ch:efficacite}).

## Effet des corrections sur les résultats

{{TRACE}}

## Ce que l'audit n'a pas pu invalider

{{ROBUSTE}}
