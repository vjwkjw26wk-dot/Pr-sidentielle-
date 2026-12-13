# 29 — Audit scientifique et version 1.1 (25 novembre 2026)

Branche locale `audit-v1.1` (issue de `8a0baf4`), dernier commit `ddb8497` — non poussée (dépôt hors de la session) : bundle git fourni (`git fetch audit-v1.1b.bundle audit-v1.1:audit-v1.1`).

## Corrections (réversibles par `simulateur/executer.py: AUDIT`)
- A-01 Investissement hors APU LFI (100 Md€) : additionnalité 50 % (25/100), montée 3 ans (5/immédiate), effet d'offre 0 (0,08 en haute).
- A-02 Recettes « neutres » → canal `recette_ciblee` par assiette : patrimoine (érosion ISF M13), entreprises 15 % + incidence profits, finance 30 %, fraude 25 % + montée 3 ans, UE 0 %.
- A-07 Horizons 37 h : heures rémunérées (salaire par tête = production par tête), exonération de cotisations comptée.
- Audit B (v1.1b) : la requalification ne porte plus que sur l'investissement additionnel des emprunteurs classés dans les APU (double compte corrigé) ; scénarios ajoutés : collecte effective (`hors_apu_mobilisation`), coût bonifications/pertes (`hors_apu_cout_encours`), classement du pôle dans les APU (encours des prêts ajouté à la dette brute, amortissement 20 ans). Central inchangé.

## Audit B — chiffres clés (programme LFI, lecture A, dette à 20 ans)
Central −45 pt ; sans L33 −29 ; additionnalité 25/75/100 % : −37/−54/−62 ; 50 % des emprunteurs en APU −26 ; reclassement intégral (opérations + organisme) +24 (dont +31 d'encours). Contribution L33 à la dette à 20 ans : de −33 à +53 pt. 100 Md€/an ≈ 80 % du flux net de placements financiers des ménages (128,4 Md€ en 2025, BdF). Résultats : `phase8b/resultats/hors_apu_synthese.csv`.

## Documenté, non corrigé
OAT 4,89 % maintenue (variantes 3,82 % et 4 % en 2036) ; règle R2 absorbée par ses effets récessifs (effort 6,5 pt → solde primaire +2,5) ; effet d'inflation sur la dette avec taux exogènes ; ajustement lent emploi/population active ; autofinancement ≈ 70 % de la consommation publique ; lecture B = mesure d'effort (composition dominante) ; couverture asymétrique de la lecture A ; investissement SNF ; distribution partielle.

## Résultats clés v1.1 (lecture A, 5/10/20 ans)
- LFI : PIB +1,0 / −0,8 / −1,4 % ; chômage −3,7 / −2,4 / −1,1 ; dette −14 / −25 / −45 pt (v1.0 : −20 / −38 / −74).
- RN : inchangé (PIB −2,0 / −2,9 / −3,6 %).
- Horizons : PIB +1,0 / +2,5 / +4,1 % ; chômage +2,7 / +2,7 / +2,0 ; dette +4,6 / +9,0 / +16,9.

## Reproduction
`phase8/campagne_v11.py <candidat>` ; `phase8b/audit_hors_apu.py` puis `phase8b/tableaux.py` ; `rapport_v11/generer.py` ; `rapport_v11/assembler.py rapport audit guide` ; tests `tests/test_audit_v11.py` (10/10). La campagne reproduit exactement la v1.0 avec les drapeaux 1.0.
