# Cartographie des mécanismes du simulateur (configuration pG2, 13 déc. 2026)

Catégories : **1** endogène et explicitement modélisé (équation estimée ou relation comptable résolue dans la boucle) ;
**2** simplifié ou paramétrique (relation imposée par un paramètre calibré, sans estimation propre ou par règle) ;
**3** exogène (trajectoire donnée, non affectée par les mesures sauf choc explicite) ; **4** absent.
Emplacement vérifié dans le code (branche `lot0`, commit de la présente version).

| Domaine | Mécanisme | Cat. | Où (code) | Remarque |
|---|---|---|---|---|
| Demande | Consommation des ménages : revenu disponible réel (correction d'erreur), chômage (précaution), taux réel | 1 | `m8_modele.py` (dC), estimée 1996-2019 | |
| Demande | Effet de richesse financière et immobilière sur la consommation | 2 | `m42_finance.py` (_dC, pmc_fin 0,02) | propension calibrée [E/L] |
| Demande | Propensions à consommer différentes par décile | 2 | `m14_heterogeneite.py`, `m8_modele._conso_effectif` | profils par décile [L] |
| Demande | Investissement des entreprises : accélérateur, coût d'usage du capital (taux, IS) | 1 | `m8_modele.py` (di, cout_usage) | |
| Demande | Investissement logement des ménages : revenu, taux réel | 1 | `m8_modele.py` (dIm), `m42` | |
| Demande | Consommation et investissement publics | 3 | exogènes de M8 (volume, part constante du PIB) | modifiés par les mesures |
| Demande | Fermeture de moyen terme Z (demande supplémentaire qui ramène le chômage vers u*) | 2 | `m8_modele.py` (fermeture_ecart, ρ) | vitesse ρ calibrée [E/H] |
| Offre | PIB potentiel : CES capital / heures structurelles | 1 | `m8_modele.ln_potentiel_ces` | σ calibré |
| Offre | Accumulation du capital marchand (investissement − dépréciation) | 1 | `m8_modele.py` | |
| Offre | Progrès technique (efficience du travail) | 3 | tendance g_E, COR 0,7 % | |
| Offre | Productivité du capital public, de la R&D, de l'éducation | 2 | `m44_capital.py` (élasticités [L/H]) | incréments de productivité |
| Offre | Composition de la main-d'œuvre (âge, diplôme) | 2 | `m36_competences.py` (pF1_hc) | |
| Travail | Emploi par branche : production, coût réel du travail | 1 | `m8_modele.py` (dn) | |
| Travail | Salaires : courbe WS (chômage, coin socio-fiscal, SMIC relatif), indexation | 1/2 | `m8_modele.py` (dlw, _deplacement_ws), `m41_travail.py` | pente β et Σ calibrées (Mésange) |
| Travail | Chômage structurel u* endogène (coin, SMIC, inadéquations) | 2 | `m8_modele.py`, `m45_metiers_coeur.py` | |
| Travail | Population active : démographie, retraites, participation, migrations | 2 | `m30_population_active.py`, `m15_offre_travail.py` | élasticités de participation [L] |
| Travail | Durée du travail (37 h) | 2 | `simulateur/executer.py` (temps_travail) | effet heures/productivité imposé |
| Travail | Leviers de compétences (apprentissage, formation, reconversion) | 2 | `m47_competences.py` | paramètres [L/H] |
| Prix | Prix de valeur ajoutée par branche : coûts salariaux unitaires, marges, capacités | 1 | `m8_modele.py` (dp, _tuc) | |
| Prix | Prix à la consommation (entrées-sorties, prix d'importation, fiscalité indirecte) | 1 | `m8_modele._prix` | |
| Prix | Prix d'importation, prix mondiaux, prix de l'énergie | 3 | exogènes (zone euro) | |
| Entreprises | Compte des sociétés : marges, IS, intérêts, dividendes, épargne | 1 | `m21_societes.py` | |
| Commerce | Exportations : demande adressée, compétitivité-prix (correction d'erreur) | 1 | `m40_commerce.py` | élasticités η calibrées (Mésange) |
| Commerce | Importations : demande intérieure, prix relatifs | 1 | `m40_commerce.py` | |
| Commerce | Demande mondiale adressée | 3 | exogène (FMI, zone euro) | |
| Commerce | Taux de change | 4 | — | change fixe (euro) |
| Monnaie | Taux directeur : règle de la BCE (zone euro) | 2 | `m24_monetaire.py` | France = part de la zone |
| Finances | Prime souveraine fonction de la dette et du solde | 2 | `m24_monetaire.py` | +3,1 pb/point au-delà de 90 % [E] |
| Finances | Charge d'intérêts par cohortes de dette, taux apparent | 1 | `m8_modele._charge_cohortes` | |
| Finances | Taux du crédit aux ménages et aux entreprises (écarts au taux souverain) | 2 | `m42_finance.py` | |
| APU | Recettes : bases macroéconomiques × taux apparents ; mesures microsimulées | 1 | `m8_modele.py` (bloc APU), `m10_couplage.py` | |
| APU | Pensions : règles (âge, durée, indexation) | 1 | `m9_retraites.py` | |
| APU | Allocations chômage ∝ chômeurs indemnisés | 1 | `m8_modele._are` | |
| APU | Prestations : indexation sur les prix, volume exogène | 2 | `m8_modele.py` | |
| APU | Paie publique indexée sur le salaire brut privé ; emploi public ∝ VA non marchande | 2 | `m8_modele.py`, `m25_programmes.paie_publique_brut` | |
| Dette | Dynamique D_t = D_{t−1} − solde_t | 1 | `m8_modele.py` | identité exacte |
| Dette | Règle budgétaire (R2 : effort imposé ; RD : règle d'or) | 2 | `m23_regimes.py` | |
| Démographie | Population par âge (fécondité, mortalité, solde migratoire) | 3 | projection Insee centrale | |
| Démographie | Effets d'une politique migratoire (cohortes, emploi, dépenses) | 2 | `m29_migrations.py` | taux d'emploi par durée de séjour [D/L] |
| Ménages | Distribution statique (impôts, prestations, ménage par ménage) | 1 | `m10_couplage.py` (OpenFisca) | revenus 2024 |
| Ménages | Distribution dynamique des effets macro (salaires, emploi, prix, patrimoine) | 2 | `m16_distribution_dynamique.py` | clés de répartition |
| Ménages | Services publics par décile | 2 | `m43_niveau_vie_elargi.py` | au coût (convention Insee) |
| Comportements | Réactions des hauts revenus (assiette IR, départs) | 2 | `m13_comportements.py` | élasticités [L] |
| Comportements | Anticipations | 2 | θ (révision du revenu permanent) | pas d'anticipations rationnelles |
| — | Prix immobiliers, bulle, crédit immobilier en quantité | 4 | — | |
| — | Défaillances d'entreprises, crises financières, risque de défaut | 4 | — | |
| — | Réaction de la BCE spécifique à la France, contagion zone euro | 4 | — | (France = part de la zone dans la règle) |
| — | Climat, transition énergétique (hors prix de l'énergie et taxe carbone) | 4 | — | |
| — | Effets de confiance, incertitude politique | 4 | — | |
| — | Délocalisations et localisation des entreprises (hors relocalisation imposée) | 4 | — | |
