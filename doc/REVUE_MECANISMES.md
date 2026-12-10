# Revue transversale des mécanismes manquants ou simplifiés (10 décembre 2026)

Notation de 1 (faible) à 5 (fort) : **P** pertinence pour l'évaluation des programmes, **D** disponibilité de données
ouvertes, **F** faisabilité de modélisation dans l'architecture actuelle, **I** impact attendu sur les résultats
(ordre de grandeur des écarts constatés ou probables). Priorité = I × P × (D + F) / 10, arrondie. État : ✅ traité,
🔧 en cours (chantier), ⏳ planifié, ❌ non traité.

| # | Mécanisme | État actuel dans le modèle | P | D | F | I | Prio | État / chantier |
|---|---|---|---|---|---|---|---|---|
| 1 | Investissement, capacités, potentiel (ancrage de l'investissement sur la production anticipée) | accélérateur sur production effective ; les chocs d'offre ne sont pas absorbés (L2-02 : −1,05 pt d'écart en 2046) | 5 | 4 | 4 | 5 | **20** | 🔧 A |
| 2 | Consommation et revenu permanent | ECM sur revenu courant ; anticipations absentes | 5 | 4 | 4 | 4 | **16** | 🔧 A |
| 3 | Taux, inflation, refinancement (charge d'intérêts) | M17 par cohortes, prime à seuil estimé ; niveau 2025 à 2,8 % du PIB contre 2,3 % | 5 | 5 | 5 | 4 | **20** | 🔧 B |
| 4 | Vieillissement (pensions, santé, dépendance) | âge dans la référence (p7) ; pensions M9 au-dessus du COR (écart de solde primaire +6,9 pts de dette) | 5 | 5 | 4 | 4 | **18** | 🔧 B |
| 5 | Interactions dépenses-croissance-recettes (élasticités des recettes au cycle et à la composition) | taux apparents constants, IR progressif (élasticité 1,8) | 5 | 4 | 4 | 4 | **16** | ⏳ B (suite) |
| 6 | Participation et inadéquation des qualifications (appariement) | population active exogène par âge ; chômage structurel agrégé (M31) | 5 | 3 | 3 | 4 | **12** | 🔧 C |
| 7 | Capital humain, éducation, orientation | M36 : composition + rendement ; non branché au cœur | 5 | 4 | 4 | 3 | **12** | 🔧 C (+ A) |
| 8 | PGF et diffusion technologique | PGF exogène (tendance) ; aucune diffusion, R&D, numérique | 4 | 3 | 2 | 4 | **8** | ⏳ |
| 9 | Coût du capital et anticipations | coût d'usage avec IS ; pas de canal financier des sociétés au-delà de M21 | 4 | 4 | 4 | 3 | **10** | ⏳ A (suite) |
| 10 | Délais d'investissement (time-to-build) | ajustement partiel annuel | 3 | 3 | 4 | 3 | 6 | ⏳ A |
| 11 | Dépendance énergétique, prix et disponibilité | prix du pétrole dans l'environnement, branches énergo-intensives (délocalisation) ; pas de bilan physique | 5 | 5 | 4 | 4 | **18** | 🔧 D |
| 12 | Intensité énergétique et substitution | absente (coefficients techniques fixes) | 4 | 4 | 3 | 3 | 8 | 🔧 D |
| 13 | Capacités industrielles, dépendances d'intrants, logistique | parts importées fixes ; aucune contrainte de capacité | 4 | 3 | 3 | 3 | 7 | 🔧 D |
| 14 | Souveraineté (indicateurs) | absente | 4 | 3 | 4 | 2 | 6 | 🔧 D |
| 15 | Immigration (qualification, intégration, finances publiques) | M29 laboratoire, branché à M30 | 4 | 3 | 4 | 3 | 8 | ✅ partiel ; C (qualifications) |
| 16 | Mobilité professionnelle et géographique | absente (agrégat national) | 3 | 2 | 2 | 2 | 3 | ❌ (après lot 3) |
| 17 | Effets de composition des finances publiques (assiettes : salaires vs profits vs consommation) | partiellement (taux apparents par assiette) | 4 | 4 | 4 | 3 | 10 | ⏳ B |
| 18 | Élasticités fiscales et bases (comportements) | M13 (hauts revenus), IR, IS dans le coût d'usage | 4 | 3 | 4 | 3 | 8 | ⏳ |
| 19 | Contraintes de financement (ménages, entreprises, crédit) | absente ; seul le taux souverain est endogène | 3 | 3 | 3 | 3 | 5 | ❌ |
| 20 | Logement (prix, construction, loyers, patrimoine) | FBCF logement exogène | 4 | 4 | 3 | 3 | 8 | ⏳ lot 4 |
| 21 | Patrimoine par décile et génération | absent du cœur (M16 revenus seulement) | 4 | 3 | 3 | 2 | 5 | ⏳ lot 4 |

## Ordre de traitement retenu

1. **En cours, priorité maximale** : L2-02 absorption (A), charge d'intérêts et pensions (B), énergie (D), métiers (C).
   Ces quatre chantiers couvrent 8 des 10 mécanismes de priorité ≥ 10.
2. **Ensuite** : élasticités des recettes et composition des assiettes (#5, #17), coût du capital et délais (#9, #10),
   PGF et diffusion (#8 : nécessite une revue de littérature — R&D, numérique, diffusion entre pays de la frontière).
3. **Lot 4 ménages** : logement, patrimoine, mobilité.

## Règles de cohérence vérifiées à chaque intégration

- **Offre, demande, capacités** : un choc de potentiel doit être absorbé par la demande (≥ 80 % à 15 ans) ; un choc de
  demande ne doit pas élever durablement le potentiel sans investissement.
- **Emploi, qualifications, salaires, productivité** : la productivité issue du capital humain ne doit pas être comptée
  deux fois (tendance de référence `PRODUCTIVITE_LT` déjà nette de l'effet de composition passé ? — question posée à
  l'audit E).
- **Investissement, capital, potentiel, demande** : toute FBCF supplémentaire augmente K et donc Y* avec retard.
- **Énergie, industrie, commerce, production** : une relocalisation passe par FBCF, emploi, importations (baisse),
  consommation d'énergie (hausse), production, recettes, dette — chaîne testée par le chantier D.
- **Activité, inflation, taux, finances publiques** : l'inflation réduit le ratio de dette par le dénominateur mais
  augmente la charge d'intérêts avec le délai de refinancement (M17).
- **Temporalité** : aucun effet avant l'année d'entrée en vigueur (test E).
- **Doubles comptes** : un même canal (ex. productivité de l'éducation) ne doit transiter que par une seule variable.
