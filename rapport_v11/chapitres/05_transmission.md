# Comment les mesures se transmettent à l'économie {#sec:transmission}

Une même somme d'argent public n'a pas le même effet selon la forme qu'elle prend. Ce chapitre suit le chemin des
quatre grandes familles de mesures présentes dans les programmes, du choc initial à l'activité et aux finances
publiques. Les schémas se lisent de haut en bas : effet direct, puis réactions de l'économie, puis retour sur le
budget.

## Une dépense publique ou un transfert aux ménages

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[node distance=0.42cm and 0.35cm, every node/.style={font=\footnotesize\sffamily},
  b/.style={draw=bleu, rounded corners=2pt, align=center, fill=bleuclair, text width=3.3cm, minimum height=0.75cm},
  n/.style={draw=orange, rounded corners=2pt, align=center, fill=orangeclair, text width=3.3cm, minimum height=0.75cm},
  v/.style={draw=vert, rounded corners=2pt, align=center, fill=vertclair, text width=3.3cm, minimum height=0.75cm},
  f/.style={-{Stealth[length=2mm]}, thick, draw=gris}]
\node[b] (a) {Dépense publique ou transfert\\(+1 Md€)};
\node[b, below left=of a] (c) {Revenus des ménages\\et des entreprises $\uparrow$};
\node[b, below right=of a] (g) {Demande publique\\directe $\uparrow$};
\node[b, below=of c] (d) {Consommation $\uparrow$\\(PMC selon le décile)};
\node[n, below=of g] (m) {Fuites : importations,\\épargne, impôts};
\node[b, below right=0.42cm and -1.4cm of d] (y) {Production et emploi $\uparrow$\\(multiplicateur)};
\node[n, below left=of y] (p) {Tension : salaires et prix $\uparrow$,\\compétitivité $\downarrow$};
\node[n, below right=of y] (z) {Retour au potentiel :\\l'effet s'estompe (fermeture)};
\node[v, below=1.5cm of y] (fp) {Finances publiques : coût direct − recettes induites\\− moindres allocations chômage ;\\dette $\uparrow$ si non financé};
\draw[f] (a) -- (c); \draw[f] (a) -- (g); \draw[f] (c) -- (d); \draw[f] (g) -- (y); \draw[f] (d) -- (y);
\draw[f] (d) -- (m); \draw[f] (y) -- (p); \draw[f] (y) -- (z); \draw[f] (y) -- (fp);
\end{tikzpicture}
\caption{Transmission d'une dépense publique ou d'un transfert. Les effets sont surtout de court et moyen terme ; la
fermeture d'offre ramène la production vers son potentiel.}
\end{figure}
```

Dans le modèle, 16 Md€ de consommation publique supplémentaire augmentent le PIB de 1,24 fois ce montant la première
année, 0,75 fois à cinq ans et presque plus à vingt ans. Le coût final pour le solde est très inférieur au coût
direct à court terme : la dépense crée des recettes (cotisations et impôts sur les salaires versés, TVA sur la
consommation induite) et réduit les allocations chômage. Ce **taux d'autofinancement** est élevé dans le modèle : le
solde ne se dégrade que de 0,14 point de PIB la première année pour un coût direct de 0,52 point, en partie parce que
les cotisations sociales versées par les administrations sur les salaires publics leur reviennent. Il diminue
ensuite avec le multiplicateur. Pour les transferts aux ménages, le multiplicateur est plus faible (0,5) parce
qu'une partie est épargnée.

::: {.attention titre="l'autofinancement de la dépense"}
Un autofinancement de 70 % à un an est dans le haut de ce que donnent les modèles institutionnels (souvent 40 à
60 %). Il rend la dépense publique peu coûteuse pour le solde à court terme dans ce modèle, et, symétriquement, les
économies budgétaires peu efficaces pour réduire le déficit. Cette propriété pèse sur les lectures B (chapitre
\ref{sec:resultats}) et sur les programmes à forte dépense (LFI).
:::

## Un impôt sur les entreprises ou sur les patrimoines

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[node distance=0.42cm and 0.35cm, every node/.style={font=\footnotesize\sffamily},
  b/.style={draw=bleu, rounded corners=2pt, align=center, fill=bleuclair, text width=3.3cm, minimum height=0.75cm},
  n/.style={draw=orange, rounded corners=2pt, align=center, fill=orangeclair, text width=3.3cm, minimum height=0.75cm},
  v/.style={draw=vert, rounded corners=2pt, align=center, fill=vertclair, text width=3.3cm, minimum height=0.75cm},
  f/.style={-{Stealth[length=2mm]}, thick, draw=gris}]
\node[b] (a) {Prélèvement annoncé\\(rendement statique)};
\node[n, below=of a] (e) {Érosion : optimisation, évasion,\\départs, baisse des volumes};
\node[v, below=of e] (r) {Rendement net (recette)};
\node[b, below left=0.6cm and 0.2cm of r] (pr) {Entreprises : profits $\downarrow$\\$\to$ autofinancement, dividendes,\\investissement $\downarrow$};
\node[b, below right=0.6cm and 0.2cm of r] (hp) {Hauts patrimoines : richesse $\downarrow$\\consommation presque inchangée};
\node[n, below=0.5cm of pr] (k) {Coût du capital $\uparrow$ (IS)\\$\to$ capital et potentiel $\downarrow$};
\draw[f] (a) -- (e); \draw[f] (e) -- (r); \draw[f] (r) -- (pr); \draw[f] (r) -- (hp); \draw[f] (pr) -- (k);
\end{tikzpicture}
\caption{Transmission d'un prélèvement sur les entreprises ou les patrimoines. L'essentiel de l'incertitude est dans
l'érosion de l'assiette ; l'effet sur l'activité est faible à court terme et passe surtout par l'investissement.}
\end{figure}
```

Les prélèvements sur les patrimoines très élevés ont peu d'effet sur la demande (ces ménages consomment une faible
part de leur revenu) : leur enjeu est leur **rendement net**, très incertain. Les prélèvements sur les entreprises
réduisent leurs profits ; une partie est distribuée en moins aux actionnaires (dont 40 à 50 % sont non résidents),
une partie réduit l'autofinancement et donc l'investissement. Une hausse du taux de l'impôt sur les sociétés augmente
en outre le coût du capital et incite au transfert de bénéfices.

## Une réforme des retraites

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[node distance=0.42cm and 0.35cm, every node/.style={font=\footnotesize\sffamily},
  b/.style={draw=bleu, rounded corners=2pt, align=center, fill=bleuclair, text width=3.3cm, minimum height=0.75cm},
  n/.style={draw=orange, rounded corners=2pt, align=center, fill=orangeclair, text width=3.3cm, minimum height=0.75cm},
  v/.style={draw=vert, rounded corners=2pt, align=center, fill=vertclair, text width=3.3cm, minimum height=0.75cm},
  f/.style={-{Stealth[length=2mm]}, thick, draw=gris}]
\node[b] (a) {Âge de départ $\downarrow$ (62 ans)\\ou $\uparrow$ (65 ans)};
\node[b, below left=of a] (pa) {Population active\\des seniors $\downarrow$ ou $\uparrow$};
\node[v, below right=of a] (pe) {Pensions versées\\$\uparrow$ ou $\downarrow$};
\node[b, below=of pa] (n) {Emploi : s'ajuste lentement\\à la population active};
\node[n, below=of n] (u) {Chômage : absorbe l'écart\\pendant plusieurs années};
\node[b, below=of pe] (c) {Revenu des retraités\\$\to$ consommation};
\node[v, below=of c] (y) {PIB potentiel $\downarrow$ ou $\uparrow$\\(moins ou plus de travail)};
\node[v, below=1.3cm of u, xshift=2.3cm] (fp) {Solde : pensions et cotisations,\\allocations chômage, recettes};
\draw[f] (a) -- (pa); \draw[f] (a) -- (pe); \draw[f] (pa) -- (n); \draw[f] (n) -- (u); \draw[f] (pe) -- (c);
\draw[f] (pa) -- (y); \draw[f] (u) -- (fp); \draw[f] (y) -- (fp); \draw[f] (c) -- (fp);
\end{tikzpicture}
\caption{Transmission d'une réforme des retraites. Un départ plus précoce réduit l'offre de travail : le chômage peut
baisser alors que l'emploi baisse. Un départ plus tardif fait l'inverse.}
\end{figure}
```

Les réformes des retraites sont des **chocs d'offre de travail**. Avancer l'âge de départ retire des actifs ; à court
terme, une partie des emplois libérés est reprise par des chômeurs, d'où une baisse du chômage, mais l'emploi total et
la production potentielle diminuent. Retarder l'âge fait l'inverse : plus d'actifs, plus de production à terme, mais
d'abord plus de chômeurs, le temps que la demande et l'emploi s'ajustent. Dans le modèle, cet ajustement est lent :
l'écart de chômage peut persister dix ans ou plus, ce qui est l'une des limites importantes (chapitre
\ref{sec:incertitudes}).

## Un investissement financé hors budget

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[node distance=0.42cm and 0.35cm, every node/.style={font=\footnotesize\sffamily},
  b/.style={draw=bleu, rounded corners=2pt, align=center, fill=bleuclair, text width=3.3cm, minimum height=0.75cm},
  n/.style={draw=orange, rounded corners=2pt, align=center, fill=orangeclair, text width=3.3cm, minimum height=0.75cm},
  v/.style={draw=vert, rounded corners=2pt, align=center, fill=vertclair, text width=3.3cm, minimum height=0.75cm},
  f/.style={-{Stealth[length=2mm]}, thick, draw=gris}]
\node[b] (a) {Prêts du pôle public\\(100 Md€ par an annoncés)};
\node[n, below left=of a] (s) {Projets qui auraient eu lieu\\sans lui ; crédits évincés};
\node[b, below right=of a] (ad) {Investissement additionnel\\($a \times$ 100 Md€, montée en charge)};
\node[b, below=of ad] (d) {Demande : BTP, équipements\\(contenu en importations)};
\node[n, below left=of d] (k) {Capacités du BTP,\\prix $\uparrow$};
\node[b, below right=of d] (o) {Capital : effet d'offre\\(nul au centre, substitution)};
\node[v, below=1.4cm of d] (fp) {Finances publiques : recettes induites ;\\coût nul sauf requalification};
\draw[f] (a) -- (s); \draw[f] (a) -- (ad); \draw[f] (ad) -- (d); \draw[f] (d) -- (k); \draw[f] (d) -- (o); \draw[f] (d) -- (fp);
\end{tikzpicture}
\caption{Transmission d'un investissement financé hors budget. Toute la question est la part réellement
additionnelle et le classement comptable du financement.}
\end{figure}
```

## Le rôle des prix, des taux et du temps

Trois mécanismes traversent toutes les mesures :

- **Les prix.** Une demande plus forte ou des salaires plus élevés augmentent les prix. Cela réduit le pouvoir
  d'achat réel, la compétitivité et donc les exportations, mais gonfle le PIB nominal : les recettes et le
  dénominateur du ratio de dette augmentent. Avec des taux d'intérêt exogènes, cet effet dénominateur est un **gain
  apparent** pour la dette des programmes inflationnistes ; le régime « BCE réactive et prime de risque » le réduit.
- **Les taux.** Dans le régime principal, les taux ne réagissent pas aux programmes. Un programme qui creuse
  durablement le déficit ne paie donc pas de prime de risque supplémentaire ; un programme qui le réduit n'en
  bénéficie pas. C'est une hypothèse **favorable aux programmes qui augmentent la dette et défavorable à ceux qui la
  réduisent**, que les variantes corrigent en partie.
- **Le temps.** Les effets de demande culminent en un à trois ans puis s'estompent ; les effets d'offre (population
  active, capital, productivité) croissent lentement et dominent à vingt ans. Les comparaisons à cinq ans et à vingt
  ans ne répondent pas à la même question.
