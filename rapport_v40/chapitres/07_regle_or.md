# Les programmes sous une règle d'or budgétaire
\label{ch:regle}

## Quelle règle, et pourquoi

Une **règle d'or** n'autorise l'emprunt que pour financer l'investissement. Les dépenses courantes doivent être
couvertes par les recettes courantes. Tout dépend de la définition de l'investissement retenue.

- Une règle **brute** plafonne le déficit à l'investissement public brut (environ 4,4 % du PIB). Elle est presque déjà
  respectée par la France : le déficit de 2025 est de 5,1 % [F Insee]. Elle laisserait la dette converger vers 150 % du
  PIB.
- Une règle **nette** compte l'usure du capital public (consommation de capital fixe, CCF, environ 113 Md€) comme une
  dépense courante. Elle n'autorise l'emprunt que pour l'investissement **net** (environ 0,6 % du PIB). Elle exige de
  combler un déficit courant d'environ 4,5 points de PIB [F Insee, FIPECO].

Le commanditaire a retenu comme hypothèse de travail la variante **D** de la note documentaire : **règle d'or nette +
plafond européen de dépenses nettes + frein à la dette**. C'est la seule qui respecte à la fois le droit européen en
vigueur (la France est sous procédure de déficit excessif depuis juillet 2024) et la logique patrimoniale d'une règle
d'or. Les variantes A (nette seule), B (brute) et C (nette élargie à l'investissement vert) ne sont pas simulées ici.

\begin{encadre}{Vérification des données de la note documentaire}
\begin{itemize}
\item \textbf{Déficit et dette 2025} : déficit 5,1 \% du PIB (152,5 Md€) ; dette 115,6 \% à 115,7 \% [F Insee]
— confirmés.
\item \textbf{FBCF des APU 2025} : 132,2 Md€ dans les comptes de la Nation (la note indique 131,6) ; 4,4 \% du PIB
dans les deux cas.
\item \textbf{CCF des APU} : 113 Md€ [F indirect, FIPECO d'après l'Insee], soit un ratio CCF/FBCF de 0,86.
\item \textbf{Plafonds de dépenses nettes} : 1,2 \% (2026-2028) et 1,1 \% (2029-2031), repris de la recommandation du
Conseil [F cité, non revérifié dans le texte du Conseil].
\item \textbf{Formule de la dette limite} $d^* = \text{déficit} \times (1+g)/g$ : vérifiée.
\end{itemize}
\end{encadre}

## Formalisation

Notations, en points de PIB nominal (année $t$) : $S$ solde public, $I_G$ FBCF des APU, $CCF_G$ consommation de capital
fixe des APU, $y$ écart de production, $DN$ dépenses nettes (en euros).

- **Solde courant net** : $SCN = S + I_G - CCF_G$, corrigé du cycle : $SCN^* = SCN - 0{,}5\,y$.
- **Capital public** en volume : $K_t = (1-\delta)K_{t-1} + I_{G,t}/P_t$, avec $CCF_{G,t} = \delta K_{t-1} P_t$ et
  $\delta = 6\,\%$. $K$ initial est fixé tel que $CCF/FBCF = 0{,}86$. La FBCF suit 4,4 % du PIB, plus l'investissement
  public additionnel de chaque programme. La CCF est donc endogène : un programme qui investit davantage voit sa CCF
  augmenter ensuite.

**Contrainte C1 — plafond européen de dépenses nettes** (règlement (UE) 2024/1263). Les dépenses nettes sont les
dépenses hors intérêts, nettes des mesures nouvelles en recettes. Ces mesures sont approchées par l'écart du taux de
prélèvement à celui de la référence sans règle [H]. La contrainte s'écrit :
$DN_t \le DN_{2026}\prod_{a=2027}^{t}(1+c_a)$.

- $c = 1{,}2\,\%$ en 2027-2028 et $1{,}1\,\%$ en 2029-2031 [F, recommandation du Conseil].
- À partir de 2032 : croissance potentielle nominale moins 0,5 point tant que la dette dépasse 90 % du PIB [H, dans
  l'esprit des notes n° 47 et n° 63 du CAE].

L'investissement est **dans** les dépenses nettes : la règle européenne ne l'exempte pas.

**Contrainte C2 — règle d'or nette.** Le solde courant net corrigé du cycle doit suivre une trajectoire qui s'améliore
de 0,5 point par an à partir de 2027, jusqu'à l'équilibre :
$SCN^*_t \ge \min(SCN^*_{2026} + 0{,}5\,(t-2026),\ 0) + F_t$.

**Contrainte C3 — frein à la dette.** À partir de 2031, si le ratio de dette de l'année précédente n'est pas inférieur
à celui de trois ans plus tôt, la cible C2 est relevée de 0,25 point ($F_t$, plafonné à 1 point).

**Contrainte active.** Chaque année, le modèle compare l'écart à C1 et l'écart à C2 (y compris le relèvement du frein).
Il retient le plus serré et l'enregistre (« C1 », « C2 » ou « C3 frein »).

**Réaction budgétaire.** L'effort ex ante (en points de PIB) est révisé chaque année de 0,8 fois l'écart constaté
l'année précédente, dans la limite de ±0,8 point par an et sans devenir négatif. Il est réparti sur les instruments
budgétaires selon une **clé paramétrable** [H] :

| Clé | Consommation publique | Prestations | Impôts des ménages | Impôts sur les produits |
|---|---|---|---|---|
| Centrale (60 % dépenses / 40 % prélèvements) | 32 % | 28 % | 25 % | 15 % |
| Dépenses seules | 53 % | 47 % | — | — |
| Prélèvements seuls | — | — | 60 % | 40 % |
| Clé du programme | Mélenchon : prélèvements ; Le Pen et Philippe : dépenses | | | |

L'investissement public n'est pas un instrument d'ajustement : il est protégé. L'effort n'est pas une soustraction
comptable. Il modifie la consommation publique, les prestations ou les impôts dans le modèle. Ses effets sur l'activité,
l'emploi, les prix, les revenus et les recettes passent par les équations, ce qui en fait une réaction budgétaire
explicite.

**Clause de récession.** La règle ne durcit pas l'effort si le PIB réel baisse ou si l'écart de production se dégrade
de plus d'un point en un an. Un seuil en niveau (écart de production inférieur à −1,5 %) n'est pas retenu. Dans le
modèle, la consolidation elle-même maintient l'écart de production sous ce seuil, ce qui suspendrait la règle en
permanence.

**Périmètre et comptes sociaux.** La règle porte sur les APU consolidées (État, organismes divers, collectivités,
sécurité sociale). Les administrations de sécurité sociale n'investissent presque pas : leur déficit est un déficit
courant, entièrement soumis à C2. C'est la logique de la CADES, dont la dette doit être amortie. Les pensions font partie
de l'instrument « prestations » : une baisse des prestations imposée par la règle porte proportionnellement sur les
retraites, faute d'instrument distinct dans le modèle [limite]. La CADES n'est pas modélisée séparément.

## Résultats

{{REGLE_RESULTATS}}
