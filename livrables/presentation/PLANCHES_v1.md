# Présentation — version 1 (20 planches hors annexes, 13 déc. 2026)

Chaque planche : message (une phrase), visuel, source dans `livrables/` (base, figures) ; statut [M] modèle, [C] calibrage,
[R2] conditionnel à la référence, [L] limite. Configuration pG2, régime R2 sauf mention.

| # | Titre | Message | Visuel | Source |
|---|---|---|---|---|
| 1 | Trois programmes, trois profils | Philippe : PIB plus haut et dette plus basse en 2046 ; Mélenchon et Le Pen : PIB plus bas et dette plus haute, pour des raisons différentes [M] | tableau 2046 (PIB, emploi, dette, D1, D10) | base/pG2/programmes_synthese.csv, distribution.csv |
| 2 | Ce que mesure le simulateur | Écarts à une référence à législation inchangée, pas des prévisions ; pas de note globale | schéma de lecture | RAPPORT_v1 §1 |
| 3 | Architecture | Modèle bouclé 25 branches + ménages microsimulés + dette endogène + mécanismes de long terme | schéma | RAPPORT_v1 §2 |
| 4 | Référence | Dette 155 % en 2036, 203 % en 2046 : plus dégradée que les projections publiques ; déficit primaire structurel [R2][L] | courbe dette, solde, chômage | base/pG2/reference.csv |
| 5 | La référence change les niveaux, pas les écarts | Productivité 1 % ou sans prime : écarts entre programmes inchangés à ±5 points de dette [M] | barres d'écarts de dette par référence | L8/resultats/l801_reference_alternative.csv |
| 6 | Dette : trajectoires | Mélenchon baisse puis remonte après 2036 ; Le Pen monte continûment ; Philippe baisse à long terme [M] | figures/pG2/programmes_dette_pt.png | programmes_trajectoires.csv |
| 7 | PIB et emploi | Mélenchon −3,7 %, Le Pen −4,6 %, Philippe +2,4 % de PIB en 2046 ; Le Pen −1,4 million d'emplois (population active) [M] | programmes_PIB_pct.png, programmes_emploi_k.png | programmes_trajectoires.csv |
| 8 | Pourquoi la dette diverge | Recettes, dépenses primaires, intérêts, dénominateur (PIB) [M] | barres de décomposition | D7/D8 (décomposition à régénérer sur pG2) |
| 9 | Prix et pouvoir d'achat | Mélenchon +3,8 % de prix en 2036 ; salaires réels +2 % (Mélenchon, Philippe) ; RDB réel ≈ 0 à −2 % [M] | programmes_rdb_reel_pct.png | programmes_trajectoires.csv |
| 10 | Distribution | Mélenchon : +1 000 à +1 400 €/UC pour D1-D9, −4 400 pour D10 ; Le Pen : perte partout ; Philippe : perte D1-D9, gain D10 [M] | distribution_2036.png | distribution.csv |
| 11 | Services publics | Niveau de vie élargi : +721 €/UC (Mélenchon), −460 (Le Pen), −324 (Philippe) [M][C : services au coût] | barres | distribution.csv (services_publics) |
| 12 | Comptes extérieurs | Solde extérieur : +1 à +1,7 point (Mélenchon, Le Pen), −1,3 (Philippe) ; la référence n'est pas robuste aux élasticités [M][L] | programmes_solde_ext_pt.png | programmes_trajectoires.csv, eR |
| 13 | Ce qui fait varier les résultats | ρ, compétitivité-prix, β, φ : plages par programme [C] | barres de sensibilité | L5/resultats/l5_v3_effets_dette2046.txt |
| 14 | Incertitude conditionnelle | Dette 2046 p10-p90 : Mélenchon +3/+41, Le Pen +16/+28, Philippe −32/−8 ; probabilités conventionnelles, pas objectives [C] | intervalles | base/pG2/incertitude_emulateur.csv |
| 15 | Philippe : un central pessimiste | Le cas central pèse 2,5 % de la grille ; β, ρ, φ lui sont favorables [C] | décomposition | L5/resultats/l5_v3_decomposition.csv |
| 16 | Évaluer une mesure : le MVPF | Bénéfice des ménages / coût net ; PIB et économies ne sont pas des bénéfices | schéma + exemple | L6/NOTE_MVPF.md |
| 17 | Carte des mesures | Coût net et bénéfice des 23 mesures ; SMIC, IS, impôts de production peu efficaces ; baisses de prélèvements sur le travail efficaces si β Mésange [M][C] | mesures_cout_benefice.png | mesures_mvpf.csv (pG2, pG2b) |
| 18 | Arbitrages : fronts de Pareto | Combinaisons efficaces contre la dette ; noyau stable : âge légal, 37 h, successions, allocations chômage, formation [M][C] | pareto_fronts.png | pareto_fronts.csv, pareto_frequence_front.csv |
| 19 | Combinaisons vérifiées | 12 combinaisons simulées conjointement : +0,7 à +1,4 point de dette par rapport à la somme [M] | tableau | pareto_combinaisons_jointes.csv |
| 20 | Conclusions | Robuste / conditionnel / exploratoire ; limites ouvertes | tableau | RAPPORT_v1 §11 |

Annexes : conventions MVPF ; immigration (deux périmètres) ; corrections de la semaine (pG1 → pG2) ; paramètres clés ;
traçabilité (`figures/MANIFESTE.csv`).

À produire avant la mise en forme : décomposition de la dette sur pG2 (planche 8), figure de sensibilités (13),
intervalles (14). PIB par habitant non disponible (planche 7 : emploi et population active à la place).
