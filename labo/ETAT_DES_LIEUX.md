# État des lieux du modèle à l'ouverture du laboratoire (29 novembre 2026)

Audit d'entrée réalisé sur le code effectivement exécuté (branche `phase43`, commit `8a0baf4`, gel v1.0), les
documents 00 à 30 et les résultats enregistrés. Statut des informations : voir `REGLES.md` §1.

## 0. Référence : v1.2 (mise à jour du 29/11/2026, 13 h)

Les branches `audit-v1.1` et `audit-v1.2` ont été poussées sur le dépôt et fusionnées dans `labo`. La campagne v1.2
et, avec les drapeaux AUDIT désactivés, la campagne v1.0 sont reproduites à l'identique. La référence du laboratoire
est désormais la **v1.2** (`labo/reference/REFERENCE.md`). Le constat initial est conservé ci-dessous.

### Constat initial (29/11/2026, matin)

Les audits des 25 et 26 novembre (docs 29 et 30, versions 1.1 et 1.2) ont été réalisés dans des sessions qui ne
pouvaient pas pousser sur GitHub ; leur code (dossiers `phase8/`, `phase9/`, `rapport_v11/`, `rapport_v12/`,
`tests/test_audit_v11.py`, `tests/test_v12.py`, `src/m28_cas_types.py`) n'existe que dans des *bundles* git remis à
Jean. **La seule version reconstructible à l'identique depuis le dépôt est la v1.0.** Conséquences :

- la référence du laboratoire est provisoirement **v1.0** (`labo/reference/`), reconstruite et vérifiée ;
- les corrections A-01, A-02, A-07 (v1.1) et C-01, C-03, C-05 (v1.2) sont inscrites au registre (`V12-*`) : à
  réintégrer depuis les bundles si Jean les fournit (reproduction exacte exigée), sinon à réimplémenter depuis les
  docs 29-30 puis revalider au banc d'essai ;
- les résultats publiés dans le rapport v1.2 restent la dernière publication ; les comparaisons avant/après du
  laboratoire se font contre v1.0 tant que v1.2 n'est pas reconstruite, et contre v1.2 ensuite.

## 1. Architecture

Toute simulation = **Environnement × Régime × Programme** (M23).

| Couche | Contenu | Modules |
|---|---|---|
| Données | sources ouvertes uniquement, 121 fichiers, empreintes SHA-256 (`data/raw/_registre.json`) ; 64 sources re-téléchargeables | `telechargement.py`, `phase34/recuperer_donnees.py` |
| Démographie | cohortes par âge et sexe, projections Insee 2026 (central + 26 variantes), générateur paramétrique (fécondité, mortalité, solde migratoire) | M1, `insee_projections.py` |
| Comptabilité | TEE 2022, matrice des transactions par secteur | M3 |
| Ménages (micro) | recensement 2022 (fichier détail) + OpenFisca-France 177 ; IR, prestations ; incidence statique par décile | M4, M10, M14, M16 |
| Production | TES symétrique A64, prix et quantités par branche, capacités | M5, M18 |
| Comportements | équations MCE estimées 1996-2019 (consommation, investissement, emploi, commerce, logement), salaires (indexation, SMIC), prix | lot 7 (`m7_*`), M19, M20 |
| Bouclage macro | modèle annuel 2023-2047 ; offre (PGF, capital, CES σ), fermeture sur l'écart de production (ρ, θ estimés AMECO/FMI) ; APU ; sociétés (M21) ; dette par cohortes (M17) | M8, M21, M17 |
| Retraites | âge d'ouverture des droits par génération, durée d'assurance, carrières longues, activité des seniors, masse des pensions par génération | M9 |
| Europe / monnaie | règle de la BCE, Bund, prime souveraine, contraintes européennes | M11, M24, M26 |
| Référence | « politique inchangée » : conso publique et prestations hors pensions à part constante du PIB potentiel ; R2 figé | `m8_reference.py`, M23 |
| Programmes | corpus 2027 (66 mesures sourcées), traduction en curseurs, lectures A (mesures) et B (objectifs de solde) | M25, M27, `simulateur/` |
| Incertitude | Monte-Carlo, 10 régimes de robustesse, 17 paramètres structurels | M12, M23 |

## 2. Mécanismes : représentés, simplifiés, absents

### 2.1 Correctement représentés (estimés ou calibrés sur données françaises, testés)
- Demande : consommation (revenu, patrimoine, taux réel), investissement (accélérateur, coût d'usage), commerce
  extérieur (demande mondiale, compétitivité-prix), logement.
- Offre de moyen terme : PIB potentiel (PGF, capital, emploi structurel), fermeture estimée ; capacités industrielles.
- Prix et salaires : boucle prix-salaires trimestrielle estimée, indexation retardée, canal du SMIC ; prix de
  production et marges par branche.
- Finances publiques : recettes par assiette, dépenses par fonction, charge d'intérêts par cohortes ; identité
  dette-solde vérifiée à 1e-16.
- Microsimulation statique de l'IR et des principales prestations (OpenFisca) ; incidence par décile.
- Démographie : reproduction exacte des projections Insee ; activité des seniors selon l'âge légal (validée hors
  échantillon 2020-2025).

### 2.2 Simplifiés (à connaître pour lire les résultats)
| Mécanisme | Simplification | Conséquence |
|---|---|---|
| **Population active** | exogène : population Insee **centrale** × taux d'activité par âge (observés < 55 ans, modèle M9 au-delà) | aucun canal migratoire : un changement de solde migratoire ne passe par aucun curseur ; les grands chocs d'offre de travail sont mal mesurés (doc 28) |
| Chômage | un seul marché du travail (SMIC segmenté en v1.2 seulement, non reconstruit) | effets de composition (qualification, origine) absents |
| Pensions | modèle par génération, pension moyenne × effectifs ; réforme d'âge : écart de masse × 0,55 (calage sur deux chiffrages) | pas de carrières hétérogènes, pas de régimes en points, minimum contributif ni réversion endogène |
| Dépenses publiques « à politique inchangée » | part constante du PIB potentiel | elles suivent mécaniquement la population active, pas la population totale ni sa structure par âge |
| Taux d'intérêt | exogènes dans le régime principal (BCE + prime en variante) | la dette en points de PIB baisse avec l'inflation (anomalie A-05, doc 30) |
| Recettes sans assiette propre | recettes « neutres » sans effet de demande (corrigé en v1.1, non reconstruit) | bornes hautes de rendement |
| Ménages | microsimulation statique (revenus 2024 indexés), sans dynamique individuelle ni territoires | pas de trajectoires individuelles, pas d'effets locaux |

### 2.3 Absents
- **Migrations comme variable de politique** : flux par motif, stock, départs, composition, intégration, accès aux
  prestations. La mesure RN P03 (« coût de l'immigration », 15 Md€) est traduite en baisse de transferts non ciblée
  ; la priorité nationale (P16) n'est pas représentée.
- Logement et territoires : prix et loyers par zone, occupation, logement social.
- Services publics par usager (éducation, santé) liés à la structure par âge de la population.
- Capitalisation (RN, Horizons), durée d'indemnisation du chômage, énergie distincte dans la TVA, crédibilité et
  confiance, contrôle des capitaux.
- Effets de long terme sur la productivité (capital humain, innovation) autres que par le capital physique.

## 3. Calibrations

- **Estimées sur données françaises** : équations du lot 7, boucle prix-salaires (M20), fermeture (ρ, θ), règle de
  la BCE, activité des seniors (M9), compte des sociétés (M21).
- **Calées** : 7 itérations sur la trajectoire observée 2023-2025 et le FMI 2026-2031 (`m8_reference.caler`) ;
  empreinte des paramètres vérifiée à chaque chargement (~70 séries de contrôle).
- **Littérature / hypothèses** : 17 paramètres structurels avec fourchettes (`G.STRUCTURELS`), élasticités des
  hauts revenus (M13), coefficient de pension marginale 0,55, report de l'âge effectif par année de durée (Bozio).
- Aucune calibration n'est modifiée par le laboratoire sans justification de `REGLES.md` §3.

## 4. Cohérence vérifiée à l'ouverture

| Contrôle | Résultat |
|---|---|
| Données : empreintes des 120 fichiers re-téléchargés contre le registre gelé | **identiques** (fichier détail du recensement en cours de téléchargement) |
| Environnements p4 reconstruits contre le cache gelé (empreinte, trajectoire de contrôle) | voir `labo/reference/REFERENCE.md` |
| Campagne v1.0 réévaluée depuis les traductions enregistrées | voir `labo/reference/REFERENCE.md` |
| Suites de tests du gel | voir `labo/reference/REFERENCE.md` |

## 5. Points de vigilance hérités (non bloquants, doc 28-30)
1. Référence à politique inchangée explosive (dette > 200 % du PIB en 2046) : les niveaux à 20 ans sont conditionnels.
2. Dette en points de PIB favorable aux programmes inflationnistes sous taux exogènes (A-05).
3. Effets sur l'emploi et le chômage moins robustes que ceux sur le PIB et la dette (C6).
4. Population active exogène : **bloquant pour le chantier immigration**, qui doit d'abord la rendre endogène à la
   démographie simulée (lacune `IMM-01`).
