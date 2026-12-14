# Dossier de travail Z5 — comptabilité de Z, bornes de u*, identification de ρ, interactions (14 déc. 2026)

Matière du rapport ultérieur (pas le rapport). Branche `z4-identification`, architecture pAC1, R2 à effort central imposé. Aucun changement du code du modèle ; central inchangé (non-régression p5 = 0).
Scripts : z501 (comptabilité), z502 (bornes de u* ; aussi interactions), z503 (ρ et demi-vie), z504 (pentes), z5_commun (traductions modifiées en copie). Résultats : `resultats/`.

## 1. Représentation comptable de Z (z501)

Conventions existantes dans le code (`SPEC["fermeture_comptable"]`) : K0 « secteurs_total » (actuelle) ; K1 sans contrepartie (résidu explicite) ; K2 « exterieur » (Zdev en exportations nettes, Z de référence non attribué) ; K5 « secteurs » (seul Zdev aux ménages). Variantes : K3 = K0 sans TVA sur Z ; K4 = K0 avec vecteur cohérent.

**Référence (2046)**

| | K0 | K1 | K2 | K3 | K4 | K5 |
|---|---|---|---|---|---|---|
| Consommation de fermeture attribuée aux ménages (% PIB) | 4,4 | 0 | 0 | 4,4 | 4,6 | 0 |
| Taux d'épargne | **8,9** | 15,9 | 15,9 | 8,9 | 8,6 | 15,9 |
| TVA et impôts sur les produits (% PIB) | 18,7 | 18,1 | 18,1 | 18,1 | 18,7 | 18,1 |
| Résidu de l'identité capacités = solde extérieur (% PIB) | 2,6 | **6,4** | 6,4 | 2,0 | 2,3 | 6,4 |
| Dette | 202,8 | 210,2 | 210,2 | 210,2 | 200,3 | 210,2 |
(résidu préexistant hors Z ≈ 2,6 points ; avec K1/K2/K5, la fermeture apparaît en clair dans ce résidu, pour environ 3,8 points)

**Programmes (écarts de dette 2046)** : K0 M +33,5, LP +34,8, P −14,6 ; K1 +19,8 / +32,3 / −10,3 ; K2 +31,2 / +32,3 / −12,9 ; K3 +13,5 / +31,5 / −8,4 ; K4 +34,5 / +35,1 / −14,8 ; K5 +33,8 / +35,1 / −14,8.
Chez Mélenchon, la consommation recule de 10,3 % en K0 (dont la demande retirée par Zdev, imputée aux ménages ; épargne +9 pts) contre 0,8 % en K1/K2.

**Lecture**
- K0 satisfait mieux l'identité (résidu 2,6) parce qu'il crée une désépargne fictive des ménages et une TVA sur une consommation sans revenu : cohérence comptable apparente, injustifiée économiquement. La TVA sur Z apporte 0,6 pt de PIB de recettes à la référence (7 points de dette en 2046) et 14 points à l'écart de Mélenchon (Zdev négatif = consommation taxée en moins).
- K1 ne crée aucun revenu ni désépargne fictifs ; il publie la fermeture comme résidu de l'identité. Économiquement neutre, comptablement transparent.
- K2 donne un canal économique explicite à Zdev : dans une union monétaire, un choc d'offre (hausse ou baisse de u*) passe surtout par la compétitivité et le solde extérieur. Justification plausible pour Zdev, pas pour le Z de référence (compensation de la consolidation), qui reste non attribué.
- K3 (sans TVA mais avec la désépargne) est incohérent : il garde la consommation fictive et retire ses impôts.
- Proposition à arbitrer : **K2** (Z de référence en résidu explicite publié, Zdev au solde extérieur), avec K1 en sensibilité ; rejet de K3 ; K0 conservé comme référence historique.

## 2. Bornes de u* simulées (z502, z504)

Définition des bornes (dossier Z4 §4, inchangée ; **non validées comme nouvelles valeurs centrales**) : Mélenchon 0,77 / 1,28 / 2,24 (actuel) ; Philippe −0,28 / +0,36 / 0,92 (actuel), et 1,20 (coin H11 complet, sans RSA) ; Le Pen −0,31 / −0,11 (actuel) / 0.

**Écarts 2046, Z historique (F0, γ −0,25)**

| | u* | dette | PIB réel | chômage | prix | conso | épargne | solde | Zdev (% PIB) |
|---|---|---|---|---|---|---|---|---|---|
| Mélenchon basse | 0,77 | +2,4 | −2,1 % | +0,5 | +1,8 % | −6,5 % | +5,9 | −1,0 | −3,9 |
| Mélenchon médiane | 1,28 | +12,4 | −2,6 % | +1,0 | +1,9 % | −7,8 % | +7,0 | −2,0 | −4,6 |
| Mélenchon actuel | 2,24 | +33,5 | −3,7 % | +1,8 | +2,2 % | −10,3 % | +9,0 | −4,1 | −6,0 |
| Philippe basse | −0,28 | −36,8 | +3,8 % | −0,1 | −0,7 % | +7,0 % | −6,0 | +4,1 | +4,0 |
| Philippe médiane | 0,36 | −25,2 | +3,1 % | +0,5 | −0,6 % | +5,5 % | −4,6 | +2,9 | +3,1 |
| Philippe actuel | 0,92 | −14,6 | +2,4 % | +1,0 | −0,5 % | +4,1 % | −3,4 | +1,9 | +2,2 |
| Le Pen basse / actuel | −0,31 / −0,11 | +30,8 / +34,8 | −4,4 / −4,6 % | | | | | | |
(2036, PIB nominal, emploi, salaires : `z504_points.csv`)

**Pentes (points de dette par point de u*)**

| Fermeture | 2036 | 2046 |
|---|---|---|
| F0 Z historique (ρ 0,20) | 5,5 à 7,4 | **18 à 22** |
| F3 ρ 0,10 | 2,7 à 3,8 | 12 à 15 |
| F6 sans Z | −1,2 à −0,9 | −1,0 à +0,4 |
- L'ordre de grandeur « ≈ 20 points par point de u* » est vérifié en F0 à l'horizon 2046, et il est quasi linéaire (mêmes pentes pour les trois programmes et sur chaque segment). Il est **une propriété de la fermeture**, pas de u* : il triple entre 2036 et 2046 (accumulation des intérêts), il est divisé par environ 1,5 avec ρ 0,10, et il disparaît sans fermeture.
- Sans fermeture, un point de u* relève les prix d'environ 1 % et réduit le PIB réel de 0,6 % et l'emploi de 160 000 : effets nominaux et réels se compensent sur le ratio de dette.
- Par point de u*, sous F0 en 2046 : PIB réel −1,1 %, emploi −310 000, chômage +0,9, épargne des ménages +2,1 pts (artefact de K0), Zdev −1,45 pt de PIB.

## 3. Identification de ρ (z503)

ρ n'est pas un paramètre observable. Identification indirecte : demi-vie de l'écart (u − u*) − (u − u*)_réf après un choc pur de u* de +1 point, seule la fermeture des programmes variant.

| ρ | 0 | 0,05 | 0,10 | 0,20 | 0,35 | 0,50 |
|---|---|---|---|---|---|---|
| Demi-vie, γ −0,25 (ans) | > 20 | 9 | 7 | 5 | 4 | 3 (dépassement) |
| Demi-vie, γ −0,66 | 9 | 7 | 6 | 5 | 4 | 3 (dépassement) |
| Dette 2046 par point de u*, γ −0,25 | −0,5 | +7,6 | +13,5 | +21,0 | +26,5 | +28,9 |
| idem, γ −0,66 | −6,9 | +1,3 | +7,4 | +15,5 | +21,7 | +24,9 |
Observables disponibles : vitesse de retour du chômage vers un u* filtré (Z2 : demi-vie 1,5-3,3 ans en annuel, 3,8-6,3 ans avec le NAWRU trimestriel ; biaisée vers la rapidité et mêlant tous les stabilisateurs et chocs de demande) ; réaction des salaires (Z1 : γ −0,40 à −0,66) ; pente des prix (0,1-0,2). Non identifiables ici : participation (non modélisée), dynamique propre de l'investissement après un choc de u*.
**Conclusion** : la plage ρ ≈ 0,10 à 0,35 (demi-vie de 4 à 7 ans, sans dépassement marqué) est compatible avec les vitesses observées les plus pertinentes (NAWRU) ; ρ = 0,20 (5 ans) y est inclus mais **non identifié** au sens strict. ρ reste une hypothèse de fermeture, à publier en trois scénarios (0,10 / 0,20 / 0,35). Avec une réaction salariale plus forte, la même demi-vie s'obtient avec une fermeture moins coûteuse en dette (15,5 au lieu de 21 points par point de u*).

## 4. Interactions (z502 F0g40, F0g66, F0K2 ; z506)

Écarts de dette 2046 (bornes basse / médiane / haute) :

| Configuration | Mélenchon | Philippe | Le Pen |
|---|---|---|---|
| F0, γ −0,25 | +2,4 / +12,4 / +33,5 | −36,8 / −25,2 / −14,6 (actuel) | +30,8 / +34,8 / +35,6 (u* = 0) |
| F0, γ −0,40 | −3,9 / +5,0 / +23,8 | −31,8 / −21,4 / −7,0 | +30,7 / +34,3 / +35,0 |
| F0, γ −0,66 | −13,7 / −6,4 / +9,0 | −23,9 / −15,3 / −3,5 | +30,5 / +33,4 / +33,9 |
| F0, Zdev extérieur (K2) | +0,1 / +10,0 / +31,2 | −34,8 / −23,4 / −7,6 | +28,4 / +32,3 / +33,0 |
| F3 ρ 0,10 | −17,0 / −10,4 / +3,6 | −19,7 / −11,7 / −4,5 | +26,3 / +28,9 |
| F6 sans Z | −55,8 / −55,8 / −55,4 | +16,2 / +15,6 / +15,1 | +19,7 / +19,6 |
(Philippe « haute » = 1,20 dans les lignes γ et K2, « actuel » = 0,92 ailleurs)
- Interactions déterminantes : u* × ρ (multiplicative) et u* × γ (une réaction salariale plus forte réduit l'écart de Mélenchon de 10 à 25 points). La comptabilité K2 ne change que de 2 à 3 points.
- Le signe de l'écart de Mélenchon n'est pas robuste : de −17 à +34 avec fermeture, −56 sans. Philippe reste négatif avec fermeture (−37 à −3,5) et positif sans (+15). Le Pen reste le plus élevé dans toutes les configurations avec fermeture (+26 à +36).
- À configuration et borne égales, l'ordre de la dette Le Pen > Mélenchon > Philippe est conservé dans toutes les configurations avec fermeture.

## 5. Mécanismes manquants identifiés (non intégrés)
- Convergence explicite du chômage vers u* par un canal réel (compétitivité, marges, demande de travail) : remplacerait Zdev (Z2 a montré que le seul canal salarial est lent et oscillant).
- Flexion de la participation : répartit les écarts entre chômage et inactivité ; réduirait les écarts de chômage et la pression salariale ; aurait un effet sur la vitesse apparente.
- Hystérésis : ferait varier u* avec le chômage effectif ; change la nature de la fermeture de référence.
- Comptabilité : canal économique de la fermeture de référence (compensation de la consolidation) non identifié ; publié comme résidu en K1/K2.

## 6. Décisions à arbitrer
1. Convention comptable de travail : K2 (proposée), K1 ou K0.
2. Statut des bornes de u* : rester en sensibilité, ou valider une révision mesure par mesure (double compte du SMIC, coin calé sur l'OCDE, H11, participation hors de u*).
3. ρ : publication systématique en trois scénarios (0,10 / 0,20 / 0,35).
4. Réaction salariale : valeur de travail dans [−0,40 ; −0,66] (elle interagit fortement avec u*).
5. Ordre de la suite : identification de u* et convergence réelle avant tout retrait de Z.
