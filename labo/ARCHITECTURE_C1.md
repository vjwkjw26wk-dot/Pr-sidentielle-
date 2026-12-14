# Architecture de référence de travail C1 (configuration « pAC1 ») — 14 déc. 2026

**Statut** : architecture de référence pour les travaux à venir (décision de Jean, 14 déc. 2026). Le central historique publié (pG2) est inchangé ; toutes les configurations antérieures restent reproductibles.

**Définition** (`src/m23_regimes.py`, `CONFIGURATIONS["pAC1"]`) : pG2 + `SPEC["regle_autres_depenses"] = "prix_pib"`.
- Autres dépenses publiques (investissement, subventions, autres transferts courants et en capital ; 11,5 pts de PIB) : dans toute variante, volumes de **sa propre référence** revalorisés par les prix du PIB (ancrage automatique `ex._ancrage_fp = ref_traj` dans `_simuler`) ; la référence elle-même est identique à celle de pG2.
- Mesures discrétionnaires des programmes sur ces postes : conservées en volume (le ratio qui les porte s'applique à la base d'ancrage), sans double indexation.
- Rémunérations publiques : règle pG2 (prix t−1 × dérive réelle +0,09 %/an ; effectifs séparés). Le lien salaires publics – privés est une sensibilité séparée (`regle_salaire_public_theta`), non intégrée.
- Nom : « pC1 » désigne une configuration historique (p13 + intérêts), conservée telle quelle.

**Validation** (z401, F0) : référence 202,77 % ; écarts de dette 2046 Mélenchon +33,50, Le Pen +34,75, Philippe −14,57 = résultats de Z3b (C1) ; non-régression p5 = 0,0.

**Limites connues** :
1. volumes calés sur la trajectoire de la référence (la règle gouverne la réponse aux écarts, pas le niveau de référence) ;
2. indice de prix commun (prix du PIB) : les données ne départagent pas prix du PIB et prix de la FBCF ; sensibilités par sous-poste ±3,5 pts ;
3. interaction C1 / architectures sans Z : testée seulement en exploration (z401 F6, F7) ; non validée.
