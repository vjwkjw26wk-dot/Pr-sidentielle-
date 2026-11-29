# V2-02 — Âge légal à 65 ans : pourquoi la dette augmentait (29/11/2026)

Script : `v202_decomposition.py` ; résultats : `resultats/v202_decomposition.csv`. Mesure : âge légal porté
progressivement à 65 ans dès 2028 (catalogue, curseur `age_legal`). Écarts à la référence, R2 figé, taux exogènes.

## 1. Décomposition (2046, Md€ courants)

| Poste | v1.2 (p4) | p5 sans maintien (p5abs) | p5 avec maintien (central) |
|---|---|---|---|
| Emploi (milliers) | +332 | +270 | +559 |
| Chômage (points) | +0,67 | +0,85 | +0,01 |
| Pensions (M9, ajustement) | −8,2 | −8,4 | −8,1 |
| Prestations hors ajustement (effet prix) | −7,7 | −6,5 | −4,3 |
| Allocations chômage | **+7,4** | **+9,8** | +1,7 |
| Cotisations | −6,3 | −3,4 | **+11,0** |
| TVA et impôts sur la production | −5,9 | −3,3 | −0,2 |
| Impôts des ménages | −3,9 | −4,4 | +0,7 |
| Intérêts | +0,2 | +2,9 | −19,7 |
| Solde | 0,0 | −3,2 | +46,2 (+0,90 pt) |
| Dette (points de PIB) | +1,2 | +1,8 | −8,0 |
| Prix à la consommation | −0,84 % | −0,70 % | −0,49 % |

## 2. Cause identifiée : un mécanisme documenté mais désactivé

M9 estime sur le relèvement de 2010 (2010-2019) que 89 % des actifs seniors supplémentaires restent en emploi (k = 0,89).
La traduction le transmet (`emploi_additionnel`). Mais `Modele._extra` l'annule dès qu'une fermeture d'offre est active :
c'est le cas de toutes les configurations depuis la v0.7. Les actifs supplémentaires devaient alors être « absorbés par
la production », c'est-à-dire par le supplément de demande Z. Conséquences :
- en v1.2, avec une fermeture rapide (ρ = 0,2 et anticipation θ), le chômage augmente de 0,67 à 0,85 point ;
- en p5, avec une fermeture plus lente et sans θ, il augmente de 0,85 point ;
- dans les deux cas, 7 à 10 Md€ d'allocations chômage par an et une baisse des salaires et des prix effacent l'économie
  sur les pensions.

Ce résultat contredit l'estimation empirique que le modèle utilise lui-même : en 2010-2019, il n'y a pas eu de hausse
durable du chômage de cet ordre. Il s'agit donc d'une **incohérence interne**, pas d'un effet économique.

**Correction (p5 uniquement ; v1.2 inchangée) :** `Exogenes.retention_seniors = True`. La part k est comptée en emploi et
en masse salariale. La fermeture ne porte que sur la part restante. Variante sans maintien : `p5abs` (script).

## 3. Vérifications

- **Doubles comptes :** l'économie sur les pensions (M9) n'est comptée qu'une fois (`ajust_prestations`). Les prestations
  hors ajustement ne bougent que par l'indexation sur les prix. Les allocations chômage dépendent du nombre de chômeurs
  (population active − emploi, y compris les seniors maintenus). Aucun double compte trouvé.
- **Calendrier :** montée en charge de 2028 à 2034 (M9). Les écarts de 2030-2032 sont faibles dans les trois cas.
- **Effet de dénominateur :** la baisse des prix réduit le PIB nominal et augmente mécaniquement le ratio de dette (+0,3 à
  +0,9 point en 2046). C'est un effet réel du modèle, pas une erreur.

## 4. Limites restantes

- **PIB sous-estimé avec maintien :** la valeur ajoutée des seniors maintenus n'est pas ajoutée au PIB (+0,25 % en 2046
  au lieu de ≈ +1,5 %). Leur rémunération l'est, ce qui rompt partiellement l'égalité revenu = production.
- **Économie sur les pensions** (coefficient marginal de 0,55 de M9) : 0,17 point de PIB. C'est le bas de la fourchette
  des chiffrages publiés pour une année d'âge (COR : environ 0,25 à 0,4 point). À confronter (RET-01).
- **Effet boule de neige :** l'effet sur les intérêts (−19,7 Md€ en 2046) vient du niveau très élevé de la dette de
  référence (≈ 216 % du PIB en 2046 avec la convention R2 figée). Il amplifie toute amélioration du solde primaire.
- **Le résultat dépend fortement de k** (0,89, estimé sur une seule réforme) : sans maintien, la dette augmente de
  1,8 point ; avec maintien, elle baisse de 8 points. C'est un paramètre décisif, à publier avec la variante.
