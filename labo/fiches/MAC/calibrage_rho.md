# MAC-03 / MAC-04 — test A1 et calibrage de la fermeture (refonte v2, 29/11/2026)

## 1. Test A1 (configuration p4 = v1.2 ; `a1_decomposition.py --pa`, résultats `resultats/a1_pa.csv`)

Choc de −500 000 actifs dès 2028 (≈ −1,6 %).

| Variante | PIB 2 ans | PIB 10 ans | PIB 19 ans | Chômage 19 ans | Absorption 19 ans | Z 19 ans (pt PIB) |
|---|---|---|---|---|---|---|
| central (ρ = 0,2 sur l'écart de production, θ = 0,75) | −0,67 % | −1,14 % | −1,24 % | −0,32 pt | 74 % | −1,02 |
| Z gelé sur la référence | −0,07 % | −0,29 % | −0,25 % | −1,04 pt | 23 % | 0 |
| γ × 5 (salaires plus réactifs) | −0,70 % | −1,14 % | −1,08 % | −0,08 pt | 93 % | −0,99 |
| Z gelé et γ × 5 | −0,10 % | −0,45 % | −0,23 % | −0,35 pt | 73 % | 0 |

Constats :
1. **Le supplément Z porte l'ajustement du PIB.** Sans Z, le modèle n'a pas de contrainte d'offre : la hausse des salaires
   réels (+3 % à 19 ans) soutient la consommation et compense la perte de compétitivité, car les élasticités-prix du
   commerce estimées sont faibles (importations : 0,16 à long terme).
2. **L'anticipation θ rend la réponse trop rapide.** À 2 ans, θ apporte −0,64 point de demande, soit 0,41 point de PIB
   pour 1 % d'actifs ; Mésange donne 0,04 à 1 an. Sans Z ni θ, le modèle donne 0,04 : il est exact à court terme.
3. **Le chômage ne converge pas parce que la fermeture vise l'écart de PIB.** Le potentiel compte le capital installé :
   fermer l'écart de PIB ne ferme pas l'écart de chômage. Avec la fermeture sur l'écart de chômage (ρ = 0,15), 86 % du choc
   est absorbé à 19 ans.
4. **MAC-04.** La courbe de salaire estimée est une courbe WS implicite de pente β = γ/λ = 0,004/0,091 = 0,044. Le chômage
   structurel u* était pourtant fixé hors modèle (7,5 % puis 7 %). Une baisse du coût du travail ne pouvait donc pas
   abaisser durablement le chômage : la fermeture ramenait u vers un u* inchangé.

## 2. Configuration p5

- u* endogène : u* = u_b + Σ/β, où Σ est le déplacement de la cible de long terme du coût salarial (coin
  socio-fiscal × σ_W = 1 ; part permanente du SMIC) ;
- β = 0,018 (Mésange 2017) : γ = −0,0019, λ ré-estimé (−0,107) ; variante p5_beta044 = pente de la v1.2 ;
- fermeture des variantes en écart à la référence, sur l'écart de chômage au u* endogène, sans θ ; la trajectoire de
  référence et sa calibration ne changent pas.

## 3. Calibrage de ρ (`calibrage_rho.py --conf p5 --trad p5_beta044`, `resultats/calibrage_rho_p5.csv`)

PIB normalisé : pour 1 % d'actifs en moins (PA) et pour 1 pt de PIB de baisse de cotisations (COT). ρ effectif (la
colonne `rho_jeu` du fichier est le libellé du jeu de paramètres, deux fois plus grand).

| ρ | PA 5 ans | PA 10 ans | PA 19 ans | COT 1 an | COT 5 ans | COT 10 ans | COT 19 ans |
|---|---|---|---|---|---|---|---|
| 0,05 | 0,29 | 0,49 | 0,62 | 0,71 | 1,01 | 1,07 | 0,99 |
| 0,075 | 0,38 | 0,62 | 0,78 | 0,71 | 1,12 | 1,19 | 1,12 |
| **0,10** | **0,46** | **0,74** | **0,89** | 0,71 | **1,22** | **1,30** | **1,21** |
| 0,125 | 0,54 | 0,84 | 0,97 | 0,71 | 1,31 | 1,39 | 1,27 |
| 0,20 (banc) | 0,77 | 1,08 | 1,09 | 0,71 | 1,59 | 1,58 | 1,34 |
| Mésange 2017 | 0,23 | — | 0,88 (LT) | 0,20 | 0,97 | 1,29 | 1,73 (LT) |

**Valeur retenue : ρ = 0,10** [C]. Elle reproduit le long terme de la variante population active et la variante
cotisations à 10 ans. Ce n'est pas le ρ = 0,2 estimé en v0.8, qui portait sur une autre fermeture (écart de PIB, avec
anticipation θ). À 0,2, l'économie dépasse le long terme de Mésange (1,09 pour 1 % d'actifs).

**Écarts restants, expliqués :**
- **Cotisations à 1 an (0,71 contre 0,20).** La baisse du coût est répercutée tout de suite sur le coût salarial
  (`choc_salaire`). Dans Mésange, la transmission passe par les prix et l'emploi, plus lentement. L'écart ne dépend pas de ρ.
- **Population active à 5 ans (0,46 contre 0,23).** L'ajustement est plus rapide que dans Mésange.
- **Cotisations à 19 ans (1,21 contre 1,73 au long terme de Mésange).** Le long terme de Mésange est atteint après
  l'horizon de 20 ans. Dans le modèle, le chômage baisse de 0,68 point pour 16 Md€ (0,94 pour 1 pt de PIB, contre 1,51
  dans Mésange). β est le paramètre décisif : avec β = 0,044 (pente v1.2), l'effet de long terme est divisé par environ 2,4.

**Critère de MAC-03 non atteint (« absorption > 95 % à 15 ans »).** L'absorption est d'environ 70 % à 15 ans et de 73 % à 19 ans
pour ρ = 0,10. Le critère est en tension avec le profil de Mésange lui-même : à 5 ans, Mésange n'atteint que 26 % de son
effet de long terme. Le profil de Mésange est donc retenu comme critère principal, et le critère d'absorption est
documenté comme non atteint.
