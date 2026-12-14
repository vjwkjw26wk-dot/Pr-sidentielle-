# Mandat complémentaire Z — séparation des paramètres salariaux, identification, architectures A et B (14 déc. 2026)

Aucun changement du central ni des résultats publiés. Non-régression p5 : 0,0. Contrôle pG2 : architecture A0 reproduit les écarts publiés (Mélenchon +22,24, Le Pen +22,33, Philippe −9,82 ; assertion dans z105).
Scripts : z104 (salaires trimestriels), z105 (architectures, programmes), z106 (décompositions), z107 (rétrosimulation). Données ajoutées : `data/raw/z1/` (DBnomics : ACEMO SMB, IPC, inflation sous-jacente, chômage BIT).

## 1. Séparation des paramètres

- **Paramètre A** (γ, sensibilité conjoncturelle des salaires) : E.PHILLIPS, surchargé par configuration.
- **Paramètre B** (β, conversion des déplacements de la courbe de salaire en déplacement de u* des programmes) : nouveau drapeau `SPEC["beta_ws_fixe"]` (défaut inactif ; `m8_modele.beta_ws`). Dans toutes les variantes de ce rapport, β est fixé à sa valeur actuelle 0,01829 : seule la réaction conjoncturelle change.
- **Méthode indépendante proposée pour B** (non développée, mandat suivant) : u* d'un programme = somme d'effets directs par mesure, chacun avec sa source et son incertitude : (i) coût du travail au voisinage du SMIC → emploi peu qualifié (élasticités de demande de travail, déjà dans M31 « composition ») ; (ii) coin socio-fiscal → u* (élasticités tirées des panels OCDE, à sourcer) ; (iii) assurance chômage → durée et taux de chômage (déjà EFFET_AC) ; (iv) appariement et formation (M47) ; (v) incitations (RSA, déjà présent). Le terme actuel Σ/β serait remplacé par (ii) ; le canal « cible WS du SMIC » ne serait conservé que s'il n'est pas déjà couvert par (i) (cf. AUD-13).
- **Interaction** : γ et β restent liés en théorie (pente de la courbe de salaire), mais β est identifié par des effets structurels de long terme, γ par la dynamique conjoncturelle ; les estimer séparément évite d'importer l'imprécision de l'un dans l'autre.

## 2. Identification du paramètre A

**Homogénéisation des unités.** Le γ du modèle est un effet sur la croissance **annuelle** du salaire par tête marchand (pt par point de chômage), dans une équation à correction d'erreur (rappel λ_w = −0,137) : un écart de chômage persistant y produit un effet de niveau borné γ/λ_w (−1,8 % par point pour γ = −0,25 ; −4,8 % pour −0,66). Les courbes de Phillips sans correction d'erreur (Insee, estimations ci-dessous) mesurent un effet sur la croissance : seul le coefficient d'impact est comparable, pas l'effet de long terme.

| Source, mesure de salaire | Fréquence | Coefficient brut | Équivalent annuel | Période |
|---|---|---|---|---|
| Insee DT2024-20, salaire par EQTP | trimestrielle (q/q) | −0,246 | ≈ −1,0 (×4) | 1975-2018 |
| idem, sous-périodes | q/q | −0,21 | ≈ −0,85 | 1994-2018 |
| SMB Acemo (structure constante), chômage t−1 | q/q | −0,113 (t = −4,4) | −0,45 | 1999T2-2019T4 |
| SMB, écart au NAWRU | q/q | −0,117 | −0,47 | 1999-2019 |
| SMB, écart au NAWRU retardé d'un an | q/q | −0,094 | −0,38 | 1999-2019 |
| SMB, glissement annuel | annuelle | −0,34 (chômage) ; −0,40 (écart) | idem | 2000-2019 |
| SMB, glissement annuel, avec 2020-2025 | annuelle | −0,24 | idem | 2000-2025 |
| SMB, sous-périodes | q/q | −0,05 (n.s.) / −0,09 | −0,20 / −0,35 | 1999-2008 / 2009-2019 |
| Comparaison annuelle 2001-2019 : SMB / salaire par tête / CSU | annuelle | −0,41 / −0,71 / −0,66 | idem | |
| Modèle actuel | annuelle | −0,25 | | calibré |

Fenêtres glissantes de 10 ans (SMB) : de −0,15 à −0,47 en équivalent annuel, plus forte depuis 2015 (pas d'aplatissement sur cette mesure, à l'inverse de l'Insee sur une période plus ancienne).
Lecture : le salaire de base, à structure constante, réagit d'environ −0,4 ; le salaire moyen par tête (primes, heures, composition) d'environ −0,7. Le salaire du modèle étant un salaire moyen par tête, la valeur pertinente se situe entre les deux. La valeur −1,0 repose sur une période ancienne (avant 1992) et une annualisation simple.

**Rétrosimulation dynamique du bloc prix-salaires** (z107 ; formes et pentes du modèle, constantes estimées 1997-2019, chômage, NAWRU, productivité et prix d'importation observés) — erreur quadratique moyenne (pts de %), κ = 0,10 :

| γ | Salaire nominal 2000-2019 | Salaire réel 2000-2019 | Inflation 2008-2014 (simulée / observée) | Salaire réel 2008-2014 | Inflation 2013-2019 |
|---|---|---|---|---|---|
| −0,25 | 1,79 | 1,67 | 1,36 / 0,56 | 1,67 | 0,36 |
| −0,40 | **1,32** | 1,80 | 1,37 / 0,56 | 1,53 | 0,31 |
| −0,66 | 1,55 | 2,18 | 1,38 / 0,56 | 1,38 | **0,28** |
| −1,00 | 3,06 | 2,83 | 1,39 / 0,56 | 1,38 | 0,34 |

Toutes les spécifications surestiment l'inflation de 2008-2014 (aucune ne reproduit la désinflation : marges et prix d'importation non expliqués par le bloc). La valeur −1,0 dégrade nettement les salaires ; −0,40 reproduit le mieux les salaires nominaux, −0,66 la désinflation de 2013-2019.
Limite : le moteur M8 démarre en 2023 ; une rétrosimulation intégrale (PIB, consommation, chômage) n'est pas possible sans reconstruire un point de départ historique.

**Conclusion sur A** : fourchette **−0,40 à −0,66** (annuel, forme à correction d'erreur du modèle) ; −1,0 n'est pas soutenu dans cette forme ; −0,25 (actuel) est la borne basse, sous-estimée au regard des données à structure constante. Une valeur unique serait une précision artificielle.

## 3. Pourquoi plus de réaction salariale fait baisser le chômage, les salaires réels, et monter la dette (R2, sans Z, γ −0,66 contre −0,25, 2046)

| Étape | Effet |
|---|---|
| 1. Salaires nominaux | −9,2 % |
| 2. Prix à la consommation / déflateur du PIB | −3,3 % / −5,3 % |
| 3. Salaire réel / masse salariale réelle / RDB réel | −6,0 % / −4,4 % / −1,3 % |
| 4. Consommation | −1,2 % |
| 5. Emploi / chômage | +451 000 / −1,3 pt |
| 6. Exportations / importations / PIB réel / PIB nominal | +2,4 % / −0,3 % / +1,0 % / −4,4 % |
| Solde extérieur | −1,6 pt de PIB |
| 7. Recettes : TVA, cotisations, impôts des ménages, IS | −4,4 %, −6,0 %, −4,8 %, −1,5 % (total −4,7 %, soit −0,2 pt de PIB) |
| 8. Dépenses primaires : prestations, allocations chômage ; intérêts | −4,5 %, −40 % ; intérêts +8,7 % |
| Dette | +20,2 pts (261 contre 241) |

Décomposition exacte de l'écart de dette (+20,2 ; résidu −0,1) : recettes induites par le PIB nominal **+23,3** ; dénominateur **+10,8** ; intérêts +4,7 ; taux de prélèvement +1,9 ; indexation des dépenses **−17,5** ; allocations chômage −2,6 ; dépenses directes −0,3.

Lecture [D] :
- **Pourquoi l'emploi ne compense pas** : le salaire réel par tête baisse de 6 % quand l'emploi monte de 1,5 % ; et les prix baissent moins que les salaires, car ils intègrent des prix d'importation inchangés, le coût du capital et des marges qui s'ajustent lentement. Le déflateur du PIB (−5,3 %) baisse plus que les prix à la consommation (−3,3 %) : une partie de la baisse des coûts profite aux acheteurs étrangers (pertes de termes de l'échange). En volume, les exportations montent ; en valeur, le solde extérieur se dégrade.
- **Pourquoi la dette monte** : en flux, la désinflation réduit recettes et dépenses presque à l'identique (+23,3 contre −20,1). Mais la dette existante est nominale : rapportée à un PIB nominal plus faible, elle pèse plus (+10,8), et ses intérêts ne baissent pas (+4,7). C'est le mécanisme de la dévaluation interne en union monétaire, documenté pour la zone euro après 2010 [E].
- Pas d'incohérence comptable : variation du résidu S12 ≤ 0,1 pt de PIB.

## 4. Architectures A et B (R2, effort budgétaire central imposé, 2046)

| Configuration | Z % PIB | écart de production | chômage | inflation moyenne 2027-46 | épargne | dette 2036 | dette 2046 |
|---|---|---|---|---|---|---|---|
| A0 (central publié) | 4,06 | −1,60 | 9,8 | 1,88 | 8,9 | 155 | **203** |
| A1 (γ −0,66) | 3,48 | −1,26 | 9,1 | 1,76 | 9,8 | 159 | 218 |
| A2 (γ −0,66, κ 0,2) | 3,15 | −1,09 | 9,2 | 1,71 | 10,3 | 160 | 223 |
| B0 (sans Z, paramètres actuels) | 0 | −3,39 | 11,8 | 1,79 | 16,0 | 161 | 241 |
| B bas (γ −0,40) | 0 | −3,02 | 11,3 | 1,72 | 15,9 | 163 | 249 |
| B1 (γ −0,66) | 0 | −2,48 | 10,5 | 1,62 | 15,9 | 166 | **261** |
| B2 (γ −0,66, κ 0,2) | 0 | −2,00 | 10,5 | 1,55 | 15,8 | 167 | 265 |
| B haut (γ −1,0) | 0 | −1,96 | 9,7 | 1,53 | 15,9 | 170 | 272 |

Passage de 203 à 261 (+58,5) = suppression de Z (+38,3 : recettes induites +22,5, dénominateur +11,3, intérêts +7,8, chômage +3,5, taux de prélèvement +2,7, indexation −5,2, dépenses directes −4,2) + paramètre A (+20,2, §3). Ces niveaux sont **conditionnels** à la spécification : 203 suppose que Z maintient demande et prix sans contrepartie ; 261 suppose un retour partiel à l'équilibre par la seule désinflation, avec un résidu d'activité (−2,5 pts d'écart en 2046) laissé non expliqué.

**Programmes (β fixé ; écarts de dette 2046 à la référence de la même configuration)** :

| Configuration | Mélenchon | Le Pen | Philippe |
|---|---|---|---|
| A0 | +22,2 | +22,3 | −9,8 |
| A1 (γ −0,66) | −1,6 | +20,6 | −2,7 |
| B0 complet (ni Z de référence, ni fermeture en écart) | −55,2 | +8,7 | +16,3 |
| B1 complet | −82,0 | +3,4 | +28,5 |
| B2 complet | −84,8 | +3,8 | +29,1 |

- Avec la fermeture conservée (A1), la seule réaction salariale plus forte suffit à annuler l'écart de dette de Mélenchon (+22 → −2) : son u* monte, le chômage effectif monte moins, l'écart u − u* négatif pousse salaires et prix à la hausse (+3,3 %), ce qui gonfle le PIB nominal.
- Sans aucune fermeture (B complet), les classements s'inversent comme dans le test « Z figé » : chez Mélenchon, la hausse de u* se traduit en inflation (+5 à +8 % de prix) plutôt qu'en chômage ; chez Philippe, la baisse de u* se traduit en désinflation. **Le mécanisme qui ramène le chômage effectif vers u* chez les programmes (aujourd'hui Zdev) est aussi absent que celui qui ramène la référence vers son potentiel** ; la désinflation compétitive ne suffit pas à le remplacer en 20 ans. Les résultats B complets ne sont donc pas une estimation crédible, mais une borne.
- Incident de méthode : charger les traductions (environnement p5) après l'environnement pG2 écrase des globaux et fausse les programmes (+44 pour Mélenchon). Corrigé par l'ordre de chargement et une assertion de contrôle ; aucune publication antérieure n'est concernée (z102 et z106 ne simulent pas de programmes).

## 5. Réponses aux questions du mandat

1. **Part du rôle de Z remplacée par les prix et salaires** (référence R2, écart de production 2046 fermé par Z : 1,79 pt) : 21 % (γ −0,40) à 51 % (γ −0,66) ; 78 % en ajoutant κ = 0,2. Fourchette défendable : **20 à 75 %**. Avec la fermeture maintenue, Z ne baisse que de 4,1 à 3,2-3,5 % du PIB.
2. **Part inexpliquée** : 25 à 80 % de l'écart ; et, pour les programmes, la convergence du chômage effectif vers u* n'est pas assurée par les prix et salaires.
3. **Mécanismes supplémentaires nécessaires** : (a) hystérésis (le potentiel s'abaisse et l'écart se ferme par le bas) ; (b) taux d'intérêt réel (la règle BCE avec poids 0,2 répond peu à un choc français) ; (c) élasticités-prix du commerce et termes de l'échange à vérifier (la désinflation réduit la valeur des exportations) ; (d) comportement d'épargne et de crédit en désinflation ; (e) pour les programmes, une dynamique d'ajustement du chômage vers u* explicite (demande de travail, ajustement des marges).
4. **Incertitudes (R2, 2046)** : dette 203-223 (A) ; 241-272 (B) ; chômage 9,1-11,8 % ; PIB réel −2,8 % à −1,2 % par rapport au central en B. Pour les programmes, l'écart de dette de Mélenchon va de −85 à +22 selon l'architecture : ce résultat n'est pas robuste.
5. **Hypothèses assez solides pour le central** : la séparation de A et B (drapeau neutre), et un γ dans la fourchette −0,40 à −0,66, au minimum comme sensibilité publiée. **Pas encore** : la suppression de Z (architecture B) et un niveau de dette de référence unique.

## 6. Recommandation
- Intégrer au central, après votre accord : la séparation de A et B (sans effet sur les résultats tant que β est fixé à sa valeur actuelle).
- Publier comme variante : γ = −0,40 et −0,66 en architecture A (référence 203 → 209-218 ; Mélenchon de +22 à environ −2).
- Ne pas encore retenir B : il exige un mécanisme d'ajustement du chômage vers u* et un traitement du résidu.
- Prochain chantier proposé (à arbitrer) : la convergence chômage effectif → u* (programmes) et l'hystérésis, avant toute règle comptable résiduelle.
