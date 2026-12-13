# Présentation — version 2 (20 planches hors annexes, 13 déc. 2026)

Configuration pG2, régime R2 sauf mention. Chaque message renvoie à la section du rapport `RAPPORT_v2.md` (§), à une
figure de `livrables/figures/pG2/` et à sa source dans `livrables/base/pG2/` (correspondance dans
`figures/MANIFESTE.csv`). Statut : [M] modèle, [C] calibrage, [R2] conditionnel à la référence, [L] limite.

| # | Titre | Message | Figure | Source | § |
|---|---|---|---|---|---|
| 1 | En bref | PIB 2046 : −3,7 % (Mélenchon), −4,6 % (Le Pen), +2,4 % (Philippe) ; écarts de dette +22 / +22 / −10 points ; Mélenchon et Le Pen non départagés sur la dette [M][C] | tableau | programmes_trajectoires.csv, incertitude_emulateur.csv | Résumé |
| 2 | Comment lire les résultats | Écarts à une référence à législation inchangée ; pas de prévision, pas de note globale ; robuste, conditionnel, exploratoire | schéma | — | 1 |
| 3 | Le simulateur | Modèle bouclé à 25 branches, ménages microsimulés, dette et taux endogènes, mécanismes de long terme | schéma | — | 2 |
| 4 | La référence | Dette 155 % en 2036, 203 % en 2046 : bien au-dessus des projections publiques ; les niveaux sont conditionnels [R2][L] | courbe tirée de reference.csv | reference.csv | 4 |
| 5 | Les écarts résistent à la référence | Productivité 1 % ou sans prime : PIB et emploi identiques, dette ±5 points [M] | tableau | reference_alternative.csv | 4 |
| 6 | Croissance | PIB et PIB par habitant : Philippe au-dessus, Mélenchon et Le Pen en dessous, dans toutes les variantes [M] | programmes_PIB_pct.png | programmes_trajectoires.csv, par_habitant.csv | 6 |
| 7 | Emploi et démographie | Le Pen : −1,4 million d'emplois, dont une population active plus faible (62 ans, immigration : −1,37 million d'habitants) ; PIB par habitant −2,6 % [M] | programmes_emploi_k.png | programmes_trajectoires.csv, par_habitant.csv | 6 |
| 8 | Dette : trajectoires | Mélenchon sous la référence jusqu'en 2036 puis au-dessus ; Le Pen en hausse continue ; Philippe en dessous après 2036 [M] | programmes_dette_pt.png | programmes_trajectoires.csv | 7 |
| 9 | Pourquoi la dette diverge | Deux écarts de +22 aux causes opposées : dépenses et indexation (Mélenchon), perte d'activité (Le Pen) ; économies (Philippe) [M] | dette_decomposition_2046.png | dette_decomposition.csv | 7 |
| 10 | Prix et pouvoir d'achat | Prix +3,8 % (Mélenchon, 2036) ; salaires réels +2 à +2,6 % (Mélenchon, Philippe) ; revenu réel par habitant ≈ 0 [M] | programmes_rdb_reel_pct.png | programmes_trajectoires.csv, par_habitant.csv | 6 |
| 11 | Distribution | Mélenchon : déciles 1-9 gagnants, D10 −4 400 €/UC ; Le Pen : tous perdants ; Philippe : déciles 1-9 perdants, D10 gagnant [M] | distribution_2036.png | distribution.csv | 8 |
| 12 | Services publics | Niveau de vie élargi : +721 / −460 / −324 €/UC en moyenne par décile [M][C : au coût] | distribution_2036.png (services) | distribution.csv | 8 |
| 13 | Comptes extérieurs | Écarts +1,0 / +1,7 / −1,3 point ; la référence repose sur une dévaluation interne, solde très sensible aux élasticités [M][L] | programmes_solde_ext_pt.png | programmes_trajectoires.csv, commerce_sensibilite.csv | 9 |
| 14 | Ce qui fait varier la dette | ρ (Mélenchon −26 à +19), β (−11 à −12), commerce (Mélenchon −5 à +9), φ [C] | sensibilites_dette_2046.png | sensibilites_dette_2046.csv | 10 |
| 15 | Intervalles conditionnels | Dette 2046 p10-p90 : +3/+41, +16/+28, −32/−8 ; probabilités dépendantes des pondérations [C] | incertitude_dette_2046.png | incertitude_emulateur.csv | 10 |
| 16 | Philippe : un cas central défavorable | État central = 2,5 % de la grille ; médiane −19 contre −10 au central (β, ρ, φ) [C] | tableau | incertitude_decomposition_central.csv | 10 |
| 17 | Évaluer une mesure | MVPF = bénéfice des ménages / coût net ; ni le PIB ni les économies ne sont des bénéfices | schéma | NOTE_MVPF.md | 11 |
| 18 | Carte des mesures | SMIC, IS, impôts de production : MVPF faibles ; baisses de prélèvements sur le travail : élevés si β Mésange, divisés par 3 sinon [M][C] | mesures_cout_benefice.png | mesures_mvpf.csv | 11 |
| 19 | Arbitrages | Noyau du front de Pareto : âge légal, 37 h, successions, allocations chômage, formation ; combinaisons vérifiées : +0,7 à +1,4 point par rapport à l'additivité [M][C] | pareto_fronts.png | pareto_fronts.csv, pareto_combinaisons_jointes.csv | 11 |
| 20 | Conclusions | Robuste / conditionnel / exploratoire ; limites ouvertes | tableau | RAPPORT_v2 §12 | 12 |

Annexes : conventions MVPF ; immigration (deux périmètres) ; corrections de la semaine ; paramètres ; traçabilité ;
interface `livrables/interface/index.html`.
