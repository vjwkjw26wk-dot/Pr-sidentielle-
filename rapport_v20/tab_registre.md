| id        | titre                                                                                                               | gravité   |   priorité | statut   |
|:----------|:--------------------------------------------------------------------------------------------------------------------|:----------|-----------:|:---------|
| IMM-01    | Population active endogène à la démographie simulée (canal migratoire)                                              | majeure   |          1 | en_etude |
| IMM-02    | Module de migrations (flux par motif, stock, départs, composition, intégration, finances publiques)                 | majeure   |          1 | en_etude |
| IMM-RT-05 | Départs « irréguliers » — ame_Meur devient NaN et contamine la consommation publique transmise à M8                 | majeure   |          1 | teste    |
| IMM-RT-06 | Levier « stock » (départs) — profils incohérents, pas de borne par le stock, coûts et effets de demande omis        | majeure   |          1 | teste    |
| IMM-RT-07 | Horizon 2047 et cycle de vie — un flux permanent jugé sur sa phase d'activité ; descendants sans emploi             | majeure   |          1 | en_etude |
| IMM-RT-11 | « Priorité nationale » — part juridiquement protégée de 35 % non défendable ; restriction statique                  | majeure   |          1 | teste    |
| IMM-RT-14 | Asile et levier « humanitaire » — coût lié aux protégés et non aux demandeurs ; mécanisme de la politique ignoré    | majeure   |          1 | teste    |
| MAC-03    | Absorption lente et incomplète des chocs d'offre de travail dans M8 (PIB trop rapide, chômage trop durable)         | majeure   |          1 | ouverte  |
| MAC-04    | Baisses du coût du travail sans effet durable sur l'activité (écart majeur à Mésange)                               | majeure   |          1 | ouverte  |
| V12-01    | Réintégrer les versions 1.1 et 1.2 (audits des 25-26/11) absentes du dépôt                                          | majeure   |          1 | bloque   |
| IMM-03    | Dépenses publiques par usager liées à la structure par âge de la population                                         | moderee   |          2 | ouverte  |
| IMM-RT-01 | Variante solde_total — unités incohérentes entre docstring, projeter() et programme_demographique()                 | moderee   |          2 | teste    |
| IMM-RT-02 | economies_prestations — délai non borné et champ « étrangers » incluant les ressortissants de l'UE                  | moderee   |          2 | teste    |
| IMM-RT-03 | Transmission à M8 — le chômage structurel de composition n'est appliqué qu'aux hausses d'actifs                     | moderee   |          2 | teste    |
| IMM-RT-04 | Effet de composition sur la productivité transmis comme une PGF (amplification 1/(1−α) à long terme)                | moderee   |          2 | teste    |
| IMM-RT-08 | Profil de santé non normalisé (dépense par personne surestimée de 18 %)                                             | moderee   |          2 | teste    |
| IMM-RT-09 | Combinaison de leviers — doubles comptes entre conditions (prestations, AME) et flux ou stock                       | moderee   |          2 | teste    |
| IMM-RT-10 | Levier « intégration » — effet limité aux 5 dernières cohortes, base brute, actifs sans composition                 | moderee   |          2 | teste    |
| IMM-RT-13 | Allocations chômage (M8) attribuées aux chômeurs ajoutés par m29 au montant moyen, sans droits acquis               | moderee   |          2 | teste    |
| IMM-RT-15 | Vitesse d'intégration (τ = 7,3 ans calé en coupe) plus lente que le panel ELIPA 2                                   | moderee   |          2 | ouverte  |
| IMM-RT-16 | Impôts et cotisations des nouveaux emplois aux taux apparents moyens (allègements et progressivité ignorés)         | moderee   |          2 | ouverte  |
| IMM-RT-17 | Mécanismes absents susceptibles de changer l'ordre de grandeur (réseaux, logement, mineurs non accompagnés, natifs) | moderee   |          2 | ouverte  |
| IMM-RT-18 | Levier « entrées familiales » — sous-motifs juridiquement atteignables non distingués                               | moderee   |          2 | ouverte  |
| LAB-01    | Cibles externes chiffrées (Mésange, COR, OCDE) pour la confrontation systématique                                   | moderee   |          2 | en_etude |
| RET-01    | Hétérogénéité des carrières dans M9 (pension moyenne par génération)                                                | majeure   |          2 | ouverte  |
| RET-02    | Interaction retraites × démographie × immigration                                                                   | moderee   |          2 | ouverte  |
| IMM-RT-12 | Minima sociaux des cohortes — condition de 5 ans appliquée deux fois ; surreprésentation ignorée                    | mineure   |          3 | teste    |
| MAC-01    | Dette en points de PIB favorable aux programmes inflationnistes sous taux exogènes (A-05)                           | moderee   |          3 | ouverte  |
| MAC-02    | Référence à politique inchangée explosive à 20 ans                                                                  | moderee   |          3 | ouverte  |