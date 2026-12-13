# Lot 3 — calibrage du lien entre les déséquilibres par métier (M37) et le cœur (veille du 13 déc. 2026)

Objet : relier l'inadéquation entre métiers projetée par M37 au chômage structurel u*, aux salaires, aux capacités et à
la productivité, et calibrer les leviers (apprentissage, reconversion, immigration de travail). Paramètres :
`parametres_lot3.yaml`. Références complètes : `labo/sources.yaml` (clés entre crochets ci-dessous). Calcul de l'indice :
`l302_indice_inadequation.py` → `resultats/l302_indice.csv|md`. Aucune simulation du cœur M8 n'a été lancée.

Étiquettes : [D] donnée, [E] estimation publiée ou du laboratoire, [L] littérature transposée, [H] hypothèse.

## 1. Inadéquation → chômage structurel

**Littérature.**
- Şahin, Song, Topa et Violante (2014) [sahin_song_topa_violante_2014, A]. Aux États-Unis, la hausse du chômage
  entre 2006 et octobre 2009 est de 5,4 points. L'inadéquation en explique :
  - entre branches : 0,59 à 0,75 pt ;
  - entre professions à 2 chiffres : 0,60 à 1,15 pt ;
  - entre professions à 3 chiffres : 0,94 à 1,58 pt ;
  - soit au plus un tiers de la hausse [E].

  L'indice par branche passe d'environ 2-3 % à 7-8 %, et la part des emplois vacants dans l'appariement vaut α = 0,5.
  L'inadéquation géographique est négligeable. Rapport observé : environ 0,15 pt de chômage par point d'indice.
- Commission européenne, Kiss, Turrini et Vandeplas (2022) [B]. Dans des courbes de Beveridge en panel (zone euro),
  l'inadéquation des qualifications relève le chômage à pénuries données. Le coefficient vaut 0,45-0,57 en MCO et
  0,04-0,08 en MCG. Les unités ne sont pas précisées dans le texte lu : ce résultat sert de contrôle de signe [E].
- France :
  - La Banque de France (2026) [B] attribue −1,3 pt de baisse de u* sur 2015-2025 aux facteurs suivants : réformes
    « pro-emploi » −0,4, assurance chômage −0,6, apprentissage −0,1, vieillissement −0,1. Elle note un déplacement
    de la courbe de Beveridge vers l'intérieur depuis 2022 [E].
  - Le Trésor (2026) [B] situe u* en 2025 à 7,4 % (CE) et 7,8 % (BdF) [E].
  - Un billet BdF de 2018 lisait le déplacement vers l'extérieur de 2013-2017 comme une détérioration de
    l'appariement [O/E qualitatif].
  - **Aucune estimation française d'un indice de type Şahin ou Jackman-Roper relié au chômage n'a été trouvée.**

**Dérivation de κ** [L]. En état stationnaire, u = s/(s+f) et f = (1−I)·f*. On en tire
du/dI = u(1−u)/(1−I). À u = 7,5 % et I = 3 %, κ ≈ 0,07 pt de chômage par point d'indice. La fourchette va de
0,05 à 0,15 : la borne haute est le rapport observé aux États-Unis en 2009, qui inclut la dynamique et la réponse des
emplois vacants.

**Transposition à M37** [H]. L'indice est calculé sur les **flux** de M37 : postes à pourvoir contre débutants,
immigrés récents et reconversions. Il ne porte pas sur le stock de chômeurs et d'emplois vacants. Seule une part ω
de cette inadéquation se reporte sur les demandeurs d'emploi ; les autres chômeurs viennent de l'emploi existant.
On retient ω = 0,5 [0,25 ; 1] [H], d'où κ_eff = 0,035 [0,0125 ; 0,15] [H].

**Indice calculé sur la référence** (p8 R2, profil de sortie M36 [H]) [E] :

| | 2027 | 2030 | 2036 | 2046 |
|---|---|---|---|---|
| Indice de Şahin I_S | 0,053 | 0,028 | 0,023 | 0,016 |
| Indice de Jackman-Roper I_JR | 0,20 | 0,17 | 0,14 | 0,10 |

Les années 2023-2026 sont instables (postes à pourvoir entre 425 et 900 milliers par an). Variante illustrative :
20 000 reconversions par an vers les cinq domaines au plus fort déséquilibre.
- 2027-2031 : I_S baisse de 0,2 à 0,5 point, soit Δu* ≈ −0,02 pt avec κ_eff central.
- Après 2035 : I_S **remonte** de 0,4 point, car un flux fixe finit par dépasser le besoin.
- Trois des domaines retenus sont non salariés (agriculteurs, professions libérales, clergé) : le ciblage doit être
  restreint aux domaines salariés.
- Un levier doit donc répondre au déséquilibre, et non être un volume fixe.

## 2. Tensions par famille professionnelle (Dares-France Travail)

**Niveaux observés** [D] :
- 2024 [dares_tensions_2024, A] : 6 métiers sur 10 en tension forte ou très forte (7 sur 10 en 2023), soit 55 % des
  salariés. 2023 est le maximum depuis 2011. L'intensité d'embauche passe de 0,35 à 0,18.
- 2025 [dares_tensions_2025, lu par la presse, C] : 53 % des métiers (64 % en 2024 révisé) et 46 % de l'emploi salarié.
  C'est le niveau le plus bas depuis 2017 hors crise sanitaire.

**Séries 2011-2024 par FAP** : non obtenues. Le site de la Dares est protégé par un captcha et le site
statistiques.francetravail.org est resté inaccessible. Rien n'a été téléchargé dans `data/raw/`. Substituts déjà
présents dans le dépôt :
- BMO 2025-2026 et enquête Emploi (`labo/fiches/C/c2_tensions.py`, non encore exécuté : pas de résultats) ;
- pénuries Eurostat par secteur 2005-2024 (C4).

**Lien avec salaires et emploi** :
- Insee (2019) [B] : coefficient positif des difficultés de recrutement sur le salaire moyen par tête (0,009-0,015),
  qui s'affaiblit après 2015. Les difficultés n'apportent rien au-delà du chômage [E].
- Panel C4 du laboratoire [E] : salaire relatif de branche +0,0002 log par an et par point de pénurie, non
  significatif ; aucune perte de production détectable.
- Dokmeci [C] : pas d'effet direct de la tension sur le salaire par métier × département. La tension accroît la
  transmission de la productivité au salaire (+13 % par écart type) et pèse sur les salaires d'embauche.
- Dares 2024 : 23 des 30 métiers les plus tendus ont des salaires relativement attractifs. Les tensions y tiennent
  plutôt au manque de main-d'œuvre formée.
- **Consensus** : effet salarial des tensions faible au-delà de u − u*. Aucune élasticité française publiée par FAP
  n'a été trouvée.

## 3. Apprentissage et formation continue

**Apprentissage.**
- Volumes et coût [D] : 879 000 contrats en 2024 ; coût public de 14 700 € par apprenti (Trésor 2025) ou 23 830 € en
  coût complet (IGAS-IGF 2024).
- Insertion à 24 mois des sortants 2023 (DEPP 2026) [D, descriptif] :

  | Diplôme | Apprentis | Voie scolaire |
  |---|---|---|
  | Ensemble | 73 % | 59 % |
  | CAP | 70 % | 41 % |
  | Bac pro | 78 % | 57 % |
  | BTS | 77 % | 70 % |

- Effet causal plus faible que l'écart brut. Selon Cahuc et Hervelin [B] : écart d'emploi d'environ +15 pts à 2 ans,
  dû à la rétention par l'entreprise formatrice, sans avantage au testing. +10 pts de part d'apprentis feraient
  baisser le chômage des jeunes de 0,7 pt [E].
- Réponse aux aides [E] : +7 % d'entrées pour 1 000 € d'aide (IPP, cité par l'Insee). 80 500 embauches de 2020 sont
  attribuées à l'aide, soit 56 % de la hausse, sans substitution aux CDD.
- Baisse des aides de 2025 : −85 000 alternants prévus (Insee).
- **Effet d'aubaine / part d'emplois nets : aucune estimation trouvée** → paramètre [H] à 0,5 [0,25 ; 0,8].

**Formation des demandeurs d'emploi** (BdF WP 985 [B], identification jugée fragile par les auteurs) :
- reprise d'emploi : −0,03 à 3 mois (verrouillage), +0,09 à 12 mois, +0,06 à 24 mois ; formations certifiantes :
  +0,10 et +0,08 ;
- changements vers un métier éloigné : +0,05 à +0,06 ;
- **pas de réorientation systématique vers les marchés tendus**.

**CPF et PTP** :
- PTP : 61 % en emploi en lien avec la formation à 6 mois ; coût de 29 716 € par reconversion.
- CPF : 27 % des demandeurs d'emploi déclarent avoir été aidés.
- Ces chiffres sont descriptifs ou déclaratifs [D]. **Effet causal du CPF : aucune estimation trouvée.**

## 4. Migrations de travail

**Entrées** [D] :
- premiers titres au motif économique : 55 600 en 2024, 13,5 % des 384 230 premiers titres en 2025 (DGEF) ;
- liste des métiers en tension : arrêté du 21 mai 2025, environ 80 métiers par région (BTP, agriculture, aide à
  domicile, cuisine, hôtellerie). Elle ouvre aussi une admission exceptionnelle au séjour.
- Nombre de titres délivrés au titre de cette liste : non trouvé.

**Effets** :
- Signorelli (JHR 2025) [A], ouverture de 2008 de 30 métiers en tension :
  - emploi : embauches d'étrangers +50 % ou plus, embauches de Français inchangées, emploi des métiers ciblés
    +1,4 %, tension −4 % ;
  - salaires : salaire moyen des Français inchangé, salaires d'embauche des Français ≈ −7 % ;
  - entreprises : gains dissipés en deux ans environ.
- **Désaccord sur les salaires** :
  - Borjas et Edo (JOLE 2026) [A] : élasticité de −0,7 à −1,0 par cellule ;
  - Ortega et Verdugo (2014) [A] : +3,3 % pour +10 pts de part d'immigrés.
- Valeur centrale retenue pour le levier ciblé : 0 sur le salaire relatif des natifs, fourchette [−1,0 ; +0,33].

## 5. Spécification proposée pour le cœur (option désactivée par défaut, neutre sur la référence)

1. **Indice.** I_t = 1 − Σ_d p_d^½ s_d^½, en moyenne mobile sur 3 ans, calculé par M37 sur la trajectoire du
   scénario. I_ref,t est le même indice calculé sur la référence. Une option équivalente est donc nulle par
   construction sur la référence.
2. **Chômage structurel.** u*_t = u*_coeur,t + clip(κ_eff·100·(I_t − I_ref,t), ±0,5 pt), avec
   κ_eff = ω·u(1−u)/(1−I) ≈ 0,035 [0,0125 ; 0,15] [H, ancré L]. Il passe par le crochet `decalage_ustar` de
   `travail_v1` (somme avec Σ/β).
3. **Leviers → I** (dans M37). Les apprentis supplémentaires, les reconvertis et les immigrés ciblés s'ajoutent à
   l'offre s_d du domaine visé :
   - reconversions : fraction effective 0,6 [0,4 ; 0,8] [H], ciblage restreint aux domaines salariés ;
   - immigrés ciblés : répartis selon la liste des métiers en tension.

   Les leviers doivent être **conditionnés au déséquilibre** : un volume fixe crée un sur-ajustement après 2035.
4. **Leviers → emploi** :
   - apprentissage : ΔA = A₀·(e^{0,07·Δaide/1000} − 1) ; emplois nets = 0,5·ΔA [H] ; effet d'insertion +10 pts à
     24 mois [H, borné par 0-15] ;
   - reconversion : profil −0,03 / +0,09 / +0,06 à 3 / 12 / 24 mois [E fragile] ;
   - immigration : emploi via M29, éviction des natifs 0 [−0,2 ; 0] [E].
5. **Salaires.** Pas de terme de tension supplémentaire par défaut (φ_W = 0). La pression passe déjà par u − u*.
   Variante : salaire relatif de branche φ_W = 0,0002 par point de pénurie [E, non significatif].
6. **Capacités et productivité.** φ_Q = 0 par défaut (aucune perte de production détectée) ; variante [H] jusqu'à 0,5.
   Productivité : aucune valeur française. La borne britannique (jusqu'aux 2/3 de l'écart de productivité après 2007,
   Patterson et al. 2016) n'est pas transposée.

**Ordre de grandeur attendu.** Avec κ_eff central, un levier qui réduit I de 1 point abaisse u* de 0,035 pt. L'essor
de l'apprentissage 2018-2025 (+≈500 000 alternants) a réduit u* d'environ 0,1 pt selon la BdF : les effets du lot 3
sur u* devraient rester de l'ordre du dixième de point, sous le seuil d'explication du banc (0,1 pt) sauf pour de
très grands leviers.

## 6. Ce que dit la littérature

- **Consensus** :
  - l'inadéquation sectorielle ou par profession explique une part minoritaire des variations du chômage (au plus
    un tiers aux États-Unis en 2009 ; contribution faible en zone euro en 2020-2021) ;
  - les tensions n'ajoutent guère d'information sur les salaires agrégés au-delà du chômage ;
  - l'apprentissage améliore l'insertion surtout aux bas niveaux, principalement par la rétention.
- **Désaccords** :
  - effet salarial de l'immigration en France (de −1,0 à +0,33) ;
  - ampleur de l'effet d'aubaine de l'apprentissage ;
  - causalité des effets de la formation des demandeurs d'emploi.
- **Absence de preuve** (aucune estimation trouvée) :
  - indice d'inadéquation français relié au chômage ;
  - élasticités salaires-tensions par FAP publiées ;
  - part d'emplois nets des contrats d'apprentissage ;
  - effet causal du CPF ;
  - effet des tensions sur les capacités de production en France.

## 7. Non quantifiable avec les données disponibles

| Mécanisme | Raison | Traitement |
|---|---|---|
| ω (report de l'inadéquation des flux sur le stock de chômeurs) | données par métier des demandeurs d'emploi non téléchargées | [H], fourchette large, variante |
| Part d'emplois nets de l'apprentissage | identification absente | [H] 0,5 [0,25 ; 0,8] |
| Tension → capacités | aucune perte détectée, pas d'étude française | φ_Q = 0, variante |
| Inadéquation → productivité | littérature britannique seulement | non retenu, borne citée |

## 8. Questions restées sans réponse

1. Séries Dares-France Travail 2011-2024 (ou 2025) par FAP : fichiers inaccessibles (captcha Dares,
   statistiques.francetravail.org injoignable). Il faut les télécharger à la main, puis les verser via
   `telechargement.py`.
2. Estimation française d'un indice de Şahin à partir des demandeurs d'emploi (DEFM) et des offres par métier ROME
   (pour fixer ω et κ sur la France).
3. Part d'emplois nets et effet d'aubaine des aides à l'apprentissage : sources non lues (bloquées ou non obtenues) :
   OFCE Policy Brief 157 (2026), Unédic 2023, France Stratégie 2024.
4. Résultats chiffrés de Chabaud et al. (Dares DE 261, 2022) sur la formation des demandeurs d'emploi.
5. Nombre de titres délivrés au titre de la liste des métiers en tension et détail 2025 du motif économique :
   page DGEF non obtenue (autorisation expirée).
6. Traitement de l'inadéquation dans Mésange, QUEST (groupes de qualification) et les modèles de l'OFCE : non vérifié.
7. Valeur et unités de l'indicateur de Kiss et Vandeplas (2015) pour la France.
8. Relance de `l302` avec le profil de sortie M9 et de `c2_tensions.py` / `c3_apprentissage.py`, dont les résultats
   sont absents du dépôt.
