# 39 — Audit complet du modèle (9 décembre 2026)

Document complet : https://claude.ai/artifact/DMDt789nZTgxVmCyhpCc51

Version auditée : branche `moteur-dynamique`, commit `cf2b18b` (rapport v3.0), configuration p5.

## Verdict
Prototype avancé, fiable à 1-3 ans, pas encore capable de désigner un programme optimal.

## Constats d'infrastructure
- La v4.0 (doc 38, commits 6093b15, c276473, f338c43) n'existe pas sur GitHub : non reconstructible.
- `requirements.txt` sans versions : une installation neuve prend pandas 3.0.5 ; le calage de p5 dépasse 35 min et la sémantique des copies change (risque de résultats différents sans erreur). Figer les versions.
- État global mutable (`SPEC`) ; plus de 10 min de calage par environnement.

## Cinq faiblesses majeures
1. Taux exogènes : dette sans coût, inflation favorable (Fisher : Mélenchon −16,2 → −10,4 pts).
2. Productivité exogène : ni éducation, ni R&D, ni capital humain.
3. Un seul marché du travail : ni diplômes, ni métiers, ni filières.
4. Niveau de vie monétaire : services publics ignorés par l'optimiseur.
5. Incertitude non probabiliste (M12 périmé), optimisation obsolète (v0.7).
Aussi : référence à 154 % du PIB en 2036 (Oxford Economics : ≈125 % en 2035 au central, ≈145 % en blocage) ; énergie, industrie hors prix, logement absents.

## Feuille de route
Lot 0 socle technique → lots 1 (dette, taux, référence), 2 (croissance : capital humain, R&D, énergie, industrie), 3 (métiers, qualifications, système éducatif), 4 (ménages : bien-être élargi, patrimoine, logement) en parallèle → lot 5 (incertitude : émulateur, bayésien, Sobol) → lot 6 (MVPF, Pareto, mesures nouvelles) → lot 7 (rapport 200 p, interface).

## Rapport de 200 pages
Parties 1-5 et 10 (~110 p.) rédigeables maintenant ; parties 6-9 après les lots 2 à 6.

## Diagnostic non exécuté
Script `diag.py` (référence r/g, productivité +0,1 pt/an, inflation mondiale +1 pt/an) : calage non terminé dans la session.
