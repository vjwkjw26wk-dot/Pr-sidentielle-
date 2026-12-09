# Guide de lecture {-}

**Écarts à une référence.** Les résultats sont des **écarts** entre un monde « avec programme » et un monde de référence
construit avec les mêmes hypothèses. Le niveau de la référence (croissance, dette) n'est pas une prévision : il sert
d'étalon commun (chapitre \ref{ch:reference}).

**Statut des nombres.**

| Étiquette | Signification | Exemple |
|---|---|---|
| **[OBS]** donnée observée | statistique publiée | déficit public 2025 : 5,1 % du PIB |
| **[L]** littérature | valeur reprise d'une étude publiée | élasticité de la production au capital public |
| **[EST]** paramètre estimé | économétrie sur données ouvertes | élasticité des exportations −0,59 |
| **[CAL]** paramètre calibré | choisi pour reproduire une grandeur | part des départs avec décote |
| **[HYP]** hypothèse | convention ou jugement | OAT maintenue à 4,89 % |
| **[SIM]** résultat simulé | produit par le modèle | effet d'un programme sur la dette |
| **[INT]** interprétation | lecture économique d'un résultat | « la baisse de dette vient surtout des prix » |

Une calibration n'est **jamais** une validation : un paramètre calibré reproduit sa cible par construction.

**Horizons.** Les programmes entrent en vigueur en 2027 (2028 pour certaines mesures). « 5 ans » désigne 2031,
« 10 ans » 2036 et « 20 ans » 2046. La microsimulation des ménages s'arrête en 2036 : à 20 ans, seuls les résultats
macroéconomiques sont disponibles.

**Indicateurs : ne pas les confondre.**

- **Revenu disponible brut (RDB) réel** : agrégat des comptes nationaux (tous les ménages, y compris les revenus du
  patrimoine imputés), déflaté par les prix à la consommation. Il est produit par le modèle macroéconomique.
- **Niveau de vie réel** : revenu disponible de chaque ménage simulé par UC, déflaté par les prix de son monde. Il est
  produit par la microsimulation et porte sur les ménages ordinaires présents dans les deux mondes.
  - Sa **moyenne** pèse davantage les ménages aisés.
  - Sa **médiane** décrit le ménage du milieu.
  - Les deux diffèrent du RDB par le champ (ménages ordinaires, revenus fiscaux), par la pondération et par certaines
    conventions (les transmissions de patrimoine n'en font pas partie).
- **Bien-être** : il inclut la valeur des services publics, du temps libre, de la santé. **Aucun indicateur du rapport
  ne le mesure.**
- **Dette** : en points de PIB (ratio), en euros courants, en euros de 2024. Le ratio baisse quand les prix montent ;
  la dette en euros, non. Le rapport donne les deux quand ils divergent.

**Lectures du niveau de vie.**

- **S, statique** : mesures appliquées aux ménages de 2024, sans effet macroéconomique.
- **H, hybride** : ménages de 2024 figés, effets macroéconomiques reportés.
- **D, dynamique** : ménages suivis douze ans, boucle de consommation. C'est la lecture centrale.

**Configurations du modèle.**

- **Centrale (p5, règle budgétaire figée R2, avec boucle de consommation)** : chapitres 5 à 9 et 12.
- **Macroéconomique sans boucle** : blocs, mesures isolées, sensibilités, règle d'or. Les écarts avec la lecture
  centrale sont de quelques dixièmes de point. L'annexe \ref{ann:reconciliation} les réconcilie.
- **Règle d'or D** : chapitre \ref{ch:regle}.
