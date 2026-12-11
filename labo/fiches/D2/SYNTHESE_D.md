# Consolidation D — premiers résultats (11 décembre 2026)

Configurations expérimentales (p13 et pC5 inchangées) : pD1_p13, pD1_ecart, pD1_aucune (règle de rigidité salariale,
`SPEC["travail_regle"]`), pD2 (fermeture limitée à l'emploi marchand, `SPEC["fermeture_perimetre"]`). Résultats :
`labo/fiches/D2/resultats/d1_d2*.csv|md` (R2 centrale, effort de la référence imposé ; règle d'or D pour la référence).

## D1 — Rigidité salariale (2046, dette en points de PIB)

| Règle | u* | Pression salariale | Mélenchon | Le Pen | Philippe | Conso. publique +1 pt | Réf. RD : dette / chômage |
|---|---|---|---|---|---|---|---|
| p13 (cœur) | asymétrique (×1/ASYM si Σ>0) | demi-pente si u > u_b | +25,7 | +17,6 | +13,0 | +17,8 | 163 / 13,9 % |
| écart | symétrique | demi-pente si u > u* | +9,9 | +17,6 | +1,5 | +17,8 | 163 / 13,9 % |
| nominale (pC5) | symétrique | demi-pente si le salaire nominal notionnel baisse | +4,8 | +17,5 | +5,4 | +15,1 | 174 / 13,4 % |
| aucune | symétrique | symétrique | +4,8 | +17,5 | +5,4 | +15,1 | 174 / 13,4 % |

Lecture :
- **Rigidité nominale à la baisse** : « nominale » = « aucune » au bit près : dans aucune simulation le salaire nominal
  notionnel ne baisse (inflation ≈ 1,7-2 %). Cohérent avec les données françaises (salaire moyen par tête marchand en
  baisse seulement en 2020 sur 1996-2024) ; la contrainte ne mord pas.
- **Ajustement réel par l'inflation** : c'est le canal effectif dans toutes les règles (salaire réel ajusté par les prix).
- **Réaction aux tensions** : la pente de Phillips n'est pas identifiée sur 1997-2024 (signe faux, non significatif) ;
  l'asymétrie autour de u* (« écart ») n'est ni confirmée ni infirmée par les données françaises.
- **Correction de u*** (p13 → écart) : correction d'erreur, retenue (−1,46 pt contre −1,51 dans Mésange pour −1 pt de
  PIB de cotisations ; le cœur donnait −2,93) : Mélenchon −15,8 pts, Philippe −11,5 pts.
- **Pente autour de u*** (écart → nominale) : Mélenchon −5,1, Philippe +3,9 : l'ordre Mélenchon / Philippe s'inverse.
  Deux conventions défendables → arbitrage demandé ; défaut conservé : « nominale » (fondement dans la littérature sur
  les rigidités nominales ; pas d'estimation française de l'asymétrie autour de u*).

## D2 — Périmètre de Z (fermeture sur l'emploi marchand)

| 2046 | pC5 (total) | pD2 (marchand) |
|---|---|---|
| Conso. publique +1 pt PIB : PIB / chômage / dette | −0,52 % / −0,06 / +15,1 | +0,42 % / −0,83 / −0,6 |
| emploi marchand / public (k) | −284 / +303 | −58 / +336 |
| Le Pen : PIB / chômage / dette | −3,36 % / −0,69 / +17,5 | −5,60 % / +1,04 / +48,3 |
| Mélenchon : dette | +4,8 | +7,4 |
| Philippe : dette | +5,4 | +3,7 |

- La correction supprime bien l'éviction des emplois publics par Z (choc de dépense publique).
- Mais elle est symétrique : une suppression d'emplois publics (Le Pen −390 k) laisse alors un chômage durablement plus
  élevé (+1 pt) que Z ne corrige plus ; Z retire même de la demande (−3,8 % du PIB) parce que l'écart « marchand »
  paraît négatif (immigration réduite, population active plus faible).
- Pas de double compte avec les mécanismes de demande (C2-C4 n'agissent pas sur la fermeture), mais la convention
  revient à supposer que l'emploi public modifie durablement le chômage d'équilibre.
- **Deux conventions défendables, conclusions différentes (Le Pen +17,5 contre +48,3)** → arbitrage demandé. Pistes :
  (A) périmètre total (chômage d'équilibre inchangé, éviction à long terme par les salaires, pas par Z) ; (B) périmètre
  marchand ; (C) effet partiel des emplois publics sur u* (appariement), à estimer.

## D6 — Programme Philippe : coût du travail +2,2 %

Mesure responsable : H11 (`src/m27_corpus.py`) « Baisse de 50 Md€ des impôts de production financée par 50 Md€ de
baisse des aides aux entreprises ». La composition des aides n'étant pas publiée, la traduction centrale [H] suppose
moitié aides assimilables à des subventions (effet nul face aux impôts de production) et moitié suppression
d'allègements de cotisations (+25 Md€ de cotisations employeurs) → coin socio-fiscal +2,2 % → u* +2,1 pts. Variantes
documentées dans le corpus : (a) aucune hausse de cotisations (mesure neutre) ; (b) +50 Md€ (coin ≈ +4,4 %). Le texte
du programme ne mentionne pas les allègements : la traduction centrale est une hypothèse de modélisation, non une
mesure annoncée ; elle porte l'essentiel de la hausse du chômage du programme (+2,3 pts en p13).

## D3 — Vitesse de rappel (début)
Écart de chômage historique (Eurostat trimestriel 2003-2026, chômage structurel approché par filtre) : demi-vie
0,3 à 1,3 an selon le filtre (`labo/fiches/D3/resultats`), contre ≈ 4 ans dans Mésange. Non identifié de façon
robuste : plusieurs scénarios de ρ à conserver. Étude à poursuivre (série Insee depuis 1975).

## Non traités à ce stade
D4 (demande mondiale, compétitivité hors prix), D5 (position extérieure nette, cohérence stocks-flux, intérêts aux
banques et assureurs) : à faire.

## Arbitrages de Jean (11 déc., 8 h 38) et résultats associés

- Rigidité salariale : règle pC5 centrale ; variante de sensibilité `pD1_ecart` (freinage quand u > u*).
- Emploi public : option C, coefficient φ à estimer empiriquement (substitution public/privé, retour à l'emploi des
  agents, sorties d'activité, délais, effets indirects, participation). **Estimation non réalisée à ce stade**
  (limite d'utilisation) : scénarios documentés φ = 0 (pC5), 0,25 (pD3_25), 0,5 (pD3_50), 1 (pD2). Repères de
  littérature à vérifier [NV] : éviction de l'emploi privé par l'emploi public proche de 1 à long terme dans les panels
  OCDE (Algan, Cahuc, Zylberberg 2002), plus faible à court terme ; à confronter aux données françaises (emploi public
  par versant, DGAFP ; emplois aidés, Dares ; panels régionaux).
- Philippe : deux traductions — « annoncée + hypothèse centrale » (H11 : 25 Md€ d'allègements supprimés, [H]) et
  « alternative » (aides supprimées non assimilées à des allègements : H11 neutre). Mesure annoncée : baisse de 50 Md€
  des impôts de production financée par 50 Md€ de baisse des aides ; composition des aides non publiée (hypothèse).

### Résultats 2046 (R2 centrale) — `resultats/d3_scenarios.csv|md`

| Dette (pts de PIB) | φ = 0 (pC5) | φ = 0,25 | φ = 0,5 | φ = 1 (pD2) | pC5 + freinage (pD1_ecart) |
|---|---|---|---|---|---|
| Mélenchon | +4,8 | +5,4 | +6,1 | +7,4 | +9,9 |
| Le Pen | +17,5 | +23,9 | +31,3 | +48,3 | +17,6 |
| Philippe (hypothèse centrale) | +5,4 | +5,0 | +4,6 | +3,7 | +1,5 |
| Philippe (alternative) | −9,6 | −10,3 | −10,9 | −12,3 | −14,3 |
| Conso. publique +1 pt PIB | +15,1 | +11,2 | +7,3 | −0,6 | — |

Le Pen (φ 0 → 1) : emploi public −316 → −389 k, emploi marchand −788 → −1 275 k, chômage −0,7 → +1,0 pt.
Philippe : l'hypothèse de traduction H11 pèse 15 pts de dette et 1,1 pt de chômage ; c'est la première incertitude
du programme, devant la règle salariale (4 pts) et φ (2 pts).

## État de reprise (11 déc., 9 h 10)
Fait : D1 (règles salariales), D2/D3 scénarios φ, Philippe à deux traductions, vitesse historique (début),
D4 estimation empirique de φ (labo/fiches/D4 : φ = 1 rejeté, 0,2-0,6 en panel, 0 à −0,33 dans la littérature ;
scénarios 0 / 0,25 / 0,5 conservés, central à arbitrer par Jean).
Fait aussi (consolidation E) : φ documenté et décomposé (participation p), vitesse de Z (D5), commerce (D6),
candidate pE3 et comparatif (labo/fiches/D4/SYNTHESE_E.md). Ancien « à faire » : recalibrage de Z (scénarios de ρ, série Insee depuis 1975) ; demande mondiale
et compétitivité hors prix ; position extérieure nette, cohérence stocks-flux, intérêts aux banques et assureurs ;
configuration candidate pD (pC5 + scénarios φ + corrections D4-D5) et comparatif complet.
