# Mandat Z3 bis — règles d'indexation des finances publiques (14 déc. 2026)

Aucun changement du central publié : non-régression p5 = 0,0 ; central et écarts publiés reproduits avec l'ancrage (assertions dans z312). Règles alternatives en options, désactivées par défaut, définies **en écart à une trajectoire d'ancrage** (la référence centrale A0) : le central est identique par construction.
Scripts : z311 (audit, données), z312 (simulations A et B × 7 jeux de règles × référence et 3 programmes). Architecture B : paramètres de Z2 (γ −0,66, κ 0,10, β fixé, ν = 0).

## Erratum Z3
1. Les rémunérations publiques ne suivent **pas** le salaire privé : en pG2 (`salaire_public = "instrument"`), le salaire public par tête suit les prix à la consommation de t−1 plus une dérive réelle (moyenne des 8 années avant l'origine). Le « +7,3 » de Z3 chez Mélenchon venait de ses mesures (postes et paie publics).
2. L'option de test d'indexation des prestations (T4 de Z3) n'agissait que sur le revenu des ménages, pas sur la dépense publique : le calcul de l'indice des prestations était dupliqué. Il est désormais factorisé (`_prest_idx`, commun aux deux comptes) et T4 a été refait : k = 1 / 0,5 / 0 → dette −7,3 / −7,4 / −7,5 (au lieu de −7,3 / −5,5 / −3,9). La désindexation n'a pratiquement pas d'effet net : l'économie de dépense est compensée par la baisse de la demande et des recettes.

## 1. Audit (base 2025, comptes des APU du modèle ; histoire 1997-2019)

| Poste | Poids dans les dépenses | pts de PIB | Règle du code | Ce que montrent les données | Règle institutionnelle |
|---|---|---|---|---|---|
| Rémunérations publiques | 21,4 % | 12,5 | salaire par tête : prix t−1 × dérive réelle tendancielle ; × emploi non marchand | élasticité aux prix t−1 : 0,18 ± 0,18 ; au salaire privé de l'année : 0,53 ± 0,17 (R² 0,33) ; mal identifié (composition, cotisations employeurs) | point d'indice discrétionnaire, sans indexation légale ; glissement vieillesse-technicité |
| Achats et consommation hors rémunérations (y compris transferts en nature) | 20,8 % | 12,1 | volume exogène × prix à la consommation de l'année | élasticité aux prix t−1 : 0,74 ± 0,34 ; au PIB nominal : 0,02 ± 0,24 | contrats, Ondam en valeur |
| Prestations en espèces (pensions comprises) | 32,9 % | 19,2 | volume exogène (démographie) × prix t−1 ; chômage endogène à part | élasticité aux prix t−1 : 0,66 ± 0,19 (R² 0,36) ; au PIB nominal : 0,00 ± 0,15 | pensions de base : inflation moyenne des 12 derniers mois, au 1er janvier (+0,9 % en 2026, gel écarté par le Parlement) ; prestations familiales et minima : même logique, au 1er avril ; complémentaires : accords paritaires |
| dont vieillesse (COFOG 2023) | 369 Md€ sur 658 Md€ de protection sociale | | non séparée | | |
| Investissement public | 7,1 % | 4,2 | ratio au PIB × PIB nominal (« autres dépenses ») | élasticité au PIB nominal 0,73 ± 0,54 ; ratio stable (écart-type 0,27 pt) | décisions de programmation |
| Subventions, autres transferts | 14,6 % | 8,5 | idem | élasticité au PIB nominal −0,02 ± 0,58 ; ratio en hausse de 0,08 pt/an | discrétionnaire |
| Intérêts | 3,3 % | 1,9 | cohortes (Z3) | | |

Contrôle : la somme des postes retrouve exactement la dépense agrégée (écart 0,00 dans toutes les simulations).
Lecture : à court terme, aucun poste de dépense ne suit le PIB nominal (élasticité du total : 0,20 ± 0,17). La règle « ratio × PIB nominal » pour l'investissement et les autres dépenses n'est défendable qu'en tendance longue (ratio à peu près stable), pas comme réponse à un écart de PIB réel créé par un programme.

## 2. Règles alternatives testées (en écart à l'ancrage)

| Code | Règle | Justification |
|---|---|---|
| R1 | autres dépenses : base nominale d'ancrage × prix du PIB (pas de réaction au PIB réel ; le ratio, porteur des mesures, est conservé) | données : pas d'élasticité au PIB nominal ; dépenses décidées en volume |
| R2 | idem, prix à la consommation | variante de prix |
| R3 | achats : prix du PIB au lieu des prix à la consommation | **non soutenu** (les données préfèrent les prix à la consommation) ; sensibilité |
| R4 | salaire public : + 0,5 × écart de salaire réel privé de t−1 | corrélation 0,53 au salaire privé, mal identifiée |
| R5 | prestations : prix de l'année au lieu de t−1 | **non soutenu** (règle légale à 12 mois) ; sensibilité |
| RC | R1 + R4 | règles les mieux documentées |

## 3. Résultats (2046)

**Références** : en A, identiques par construction (dette 202,8). En B (sans Z), la dette de référence passe de 261,3 (R0) à 265,2 (R1), 269,7 (R2), 256,9 (R3), 255,8 (R4), 260,9 (R5), 259,7 (RC) : la référence B a un PIB nominal plus bas que l'ancrage, et chaque règle répartit différemment cet écart.

**Programmes** (écarts de dette à la référence de la même configuration, pts de PIB) :

| Règles | A : Mélenchon | A : Le Pen | A : Philippe | B : Mélenchon | B : Le Pen | B : Philippe |
|---|---|---|---|---|---|---|
| R0 actuelles | +22,2 | +22,3 | −9,8 | −82,0 | +3,4 | +28,5 |
| R1 autres dépenses aux prix du PIB | **+33,5** | **+34,8** | **−14,6** | −81,0 | +14,8 | +27,0 |
| R2 autres dépenses aux prix à la consommation | +23,7 | +34,0 | −13,0 | −98,9 | +13,1 | +32,3 |
| R3 achats aux prix du PIB | +32,0 | +23,0 | −11,3 | −64,2 | +5,2 | +23,4 |
| R4 salaire public partiellement lié au privé | +27,9 | +22,7 | **−3,9** | −65,8 | +5,1 | +32,1 |
| R5 prestations sans retard | +23,1 | +22,2 | −9,9 | −81,4 | +3,4 | +28,2 |
| **RC (R1 + R4)** | **+39,3** | **+35,2** | **−8,8** | −64,7 | +16,4 | +30,6 |

Effets sur le PIB réel : très faibles (moins de 0,1 % d'écart entre jeux de règles) ; les effets de second tour sur la demande sont négligeables à cet horizon.

**Lecture** :
- **R1 est la modification la plus importante** : avec la règle actuelle, les « autres dépenses » (12,7 % des dépenses) baissent automatiquement quand un programme réduit le PIB réel, et montent quand il l'augmente. C'est un stabilisateur caché de la dette : environ 12 points de dette pour Mélenchon et Le Pen (PIB −3,7 et −4,6 %), et environ 5 points en faveur de Philippe (PIB +2,4 %), qui disparaissent quand ces dépenses sont décidées en volume.
- **R4** compte surtout pour Philippe (+5,9) : son programme relève le salaire réel privé (+1,8 %) ; si une partie est transmise aux agents publics, la dépense augmente.
- **R3** joue chez Mélenchon (+9,8 en A, +18 en B) : son déflateur du PIB monte plus que les prix à la consommation ; non retenu car non soutenu par les données.
- **R5** : négligeable (≤ 0,8 point).
- Décomposition (z312_dette) : en A avec RC, l'écart de Mélenchon passe de +22,2 à +39,3 par les dépenses (+46 → +56) et les intérêts (−1 → +7) ; recettes inchangées.

## 4. Réponses

1. **Défendables** : prestations aux prix de t−1 (règle légale et données) ; achats en volume × prix à la consommation (données) ; intérêts par cohortes.
2. **Conventions** : « autres dépenses ∝ PIB nominal » (aucune base empirique à court terme ; stabilisateur implicite) ; salaire public = prix t−1 + dérive (point d'indice discrétionnaire ; la corrélation au privé suggère une transmission partielle, mal identifiée).
3. **Modifications qui changent la dette** : R1 (+11 à +12 points pour Mélenchon et Le Pen en A, −5 pour Philippe) et R4 (+6 pour Philippe) ; RC cumule : Mélenchon +39, Le Pen +35, Philippe −9 en A. Classement de la dette en A inchangé (Le Pen et Mélenchon au-dessus, Philippe en dessous), mais écarts nettement plus grands pour les deux premiers.
4. **Conclusions de Z3** : la transmission nominale reste sans anomalie comptable et la décomposition reste exacte. Mais une partie des gains de « prix relatifs » de Mélenchon en B dépend des règles d'indexation (dépenses réel/relatif : +5,9 → +17 avec RC ; écart total −82 → −65). Deux corrections : l'erratum ci-dessus, et le fait que la désindexation des prestations n'a pas d'effet net.
5. **Référence de travail proposée** : RC (autres dépenses en volume aux prix du PIB ; salaire public avec transmission de 0,5 de l'écart de salaire réel privé), en architecture A, comme configuration expérimentale à valider. À publier comme incertitudes : R0 contre R1 (±12 points sur les écarts de Mélenchon et Le Pen) ; θ du salaire public entre 0 et 0,5 (±6 points pour Philippe) ; R3 en sensibilité. Le central publié reste inchangé jusqu'à votre décision.
