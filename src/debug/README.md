# Outil de debug visuel de la recherche

Un plateau d'analyse en pygame pour **suivre une partie et voir ce que fait la
recherche du jeu** sur chaque position : quels coups lui sont envoyés, quelle
note elle donne à chacun, lequel elle choisit, combien de temps et de nœuds elle
y consacre.

L'outil pose au `Searcher` (la recherche C++ du jeu) la même question que le
jeu : « quel est le meilleur coup du joueur qui a la main ? », avec les réglages
de `gomoku.conf` (poids, rayon, limite de coups par nœud). Il affiche ce que le
`Searcher` rapporte. Il ne refait pas la recherche et ne la modifie pas.

## Lancer

Depuis la racine du dépôt (celle qui contient `src/` et le `Makefile`) :

```bash
make debug LOG=logs/game_2026-12-11_16-43-55.log
```

Sans `LOG`, l'outil démarre sur un plateau vide :

```bash
make debug
```

`make debug` compile le module C++ si besoin (comme `make run`), puis lance
l'outil avec le `.venv` du dépôt. Sans `make`, depuis la racine du dépôt, module
C++ compilé et accessible (`PYTHONPATH`), environnement virtuel activé :

```bash
PYTHONPATH=cpp/build python3 -m src.debug.gomoku_debug logs/game_2026-12-11_16-43-55.log
PYTHONPATH=cpp/build python3 -m src.debug.gomoku_debug    # plateau vide
```

Les journaux sont écrits par le jeu dans `logs/` (une partie par fichier, avec la
profondeur utilisée dans la première ligne).

## Prise en main en une minute

1. Ouvre un journal. Le plateau affiche la fin de la partie.
2. Avec **←**, recule jusqu'à la position qui t'intéresse (par exemple juste avant
   un coup de l'IA qui te semble mauvais).
3. Appuie sur **A**. La profondeur de départ est celle de `gomoku.conf` (celle du
   jeu). La fenêtre se fige pendant le calcul : « Analysing... » s'affiche juste
   avant.
4. Les coups envoyés à la recherche se couvrent de leur note. L'anneau doré est
   le coup choisi. **Survole** une case pour lire le détail dans le panneau.

## La fenêtre

```
┌────────────────────────────────┬──────────────────────────────────────┐
│ plateau                        │ Move 21 / 27     To play: White      │
│  bordure verte = candidat      │ Depth 10  Radius 1  Top-K 8:1:4      │
│  disque coloré = coup envoyé   │                                      │
│    à la recherche, avec sa note│ Time 0.48 s   Nodes 67171            │
│  anneau doré   = coup choisi   │ Evaluations 30986                    │
│  point gris    = candidat non  │ Sent to the search: 8 of 43 (limit 8)│
│    envoyé (au-delà de la limite)│                                      │
│  croix rouge   = coup illégal  │ Moves sent to the search, best first │
│  point rouge   = dernier coup  │ * 1. (7, 8)      4  order #3 ...     │
│                                │   2. (10,11)    <4  order #5 ...     │
└────────────────────────────────┴──────────────────────────────────────┘
```

## Commandes

| Action | Effet |
|---|---|
| **←** / **→** | coup précédent / suivant de la partie chargée |
| **Maj + ←** / **Maj + →** | recule / avance de **deux coups** (un tour complet) |
| **Début** / **Fin** | premier coup / dernier coup |
| **Retour arrière** | revient d'un coup |
| **A** | analyser la position affichée avec le `Searcher` |
| **E** | notes exactes (voir plus bas) |
| **T** | limite de coups par nœud (top-K) du jeu / pleine largeur |
| **+** / **-** | profondeur de recherche (1 à 12) |
| **R** | rayon des candidats (1, 2 ou 3) |
| **L** | ligne de jeu qui suit le coup survolé (ou le meilleur coup) |
| **clic sur une case** | joue ce coup sur la position affichée (les coups suivants de la partie chargée sont abandonnés) |
| **Q** ou **Échap** | quitter |

Les analyses sont gardées en mémoire : revenir sur une position déjà analysée (avec
les mêmes réglages) l'affiche tout de suite, sans recalcul.

## Lire le plateau

- **Bordure verte** : toutes les cases *candidates* : les cases vides à moins de
  `Radius` cases d'une pierre (distance « en carré », diagonales comprises).
- **Disque coloré avec un nombre** : un coup qui a été **envoyé à la recherche**,
  avec la note qu'elle lui donne. La note est du point de vue du joueur qui a la
  main : plus elle est haute, mieux c'est pour lui.
  - La **couleur** dépend de l'écart au meilleur coup (échelle logarithmique) : deux
    notes presque égales ont la même couleur, un écart de quelques dizaines de points
    se voit, un écart de plusieurs milliers est rouge foncé.
  - Une couleur **plus pâle** et un `<` veulent dire que la note n'est qu'une
    **borne** (voir « Notes exactes et bornes »).
  - Les grands nombres s'écrivent en milliers (`-1.6k`). `W3` (sur le plateau) ou
    `WIN 3` (dans le panneau) est une **victoire forcée en 3 coups** (en comptant
    chaque coup de chaque joueur, à partir de la position analysée) ; `L3` / `LOSS 3`
    une défaite forcée. La recherche note une victoire `1 000 000 + les niveaux qu'il
    lui restait`, donc plus la victoire est proche, plus la note est haute.
- **Anneau doré** : le coup que choisit la recherche.
- **Point gris** : une case candidate **légale mais non envoyée** à la recherche :
  elle vient après la limite de coups par nœud (top-K).
- **Croix rouge** : une case candidate **illégale** (double-three interdit).
- **Point rouge** : le dernier coup joué sur la position affichée.
- **Pierres numérotées** : la ligne de jeu demandée avec **L**, numérotée comme les
  coups de la partie.
- **Points rouges de la grille** : les cases interdites au joueur qui a la main,
  comme dans le jeu.

## Lire le panneau

- **Move 21 / 27** : on regarde la position après 21 coups, la partie chargée en
  compte 27.
- **Depth, Radius, Top-K** : les réglages de l'analyse affichée. Le top-K s'écrit
  `début:pas:plancher` comme dans `gomoku.conf`.
- **Time, Nodes, Evaluations** : durée de l'analyse, nombre de nœuds visités et
  nombre d'évaluations (les feuilles), tels que le `Searcher` les compte.
- **Candidates, Sent to the search** : combien de cases candidates, combien sont
  légales, et combien la recherche a réellement reçues (la limite à la racine est
  le premier terme du top-K).
- **Liste « Moves sent to the search »** : les coups envoyés, du meilleur au moins
  bon. `order #n` est la place du coup dans l'ordre des candidats avant la
  recherche, et `sort score` la valeur qui sert à les trier : un coup bien placé dans
  l'ordre est essayé tôt, ce qui aide la recherche à couper.
- **Au survol** : pour un coup envoyé, sa place et sa note ; pour un point gris, sa
  place dans l'ordre (et la limite) ; pour une croix rouge, « illegal ».

## Vocabulaire

- **Candidat** : une case vide près d'une pierre. Avec le rayon 1, c'est une case
  voisine d'une pierre.
- **Ordre des coups** : avant de chercher, la recherche trie les candidats avec une
  note rapide (`sort score`) et essaie les meilleurs en premier.
- **Top-K (limite de coups par nœud)** : la recherche n'essaie que les K premiers
  coups légaux de l'ordre. `K = max(plancher, début − pas × couche)` ; à la racine,
  K vaut le début.
- **Évaluation (feuille)** : à la profondeur demandée, la recherche note la position
  avec l'évaluation (alignements, captures, centre) au lieu de continuer.

## Notes exactes et bornes

La recherche élague : quand un coup ne peut pas battre le meilleur trouvé jusque-là,
elle s'arrête tôt et ne renvoie qu'un **encadrement**. L'outil l'indique :

- sans préfixe : note **exacte** (le premier coup, et chaque coup qui a battu le
  meilleur jusque-là) ;
- `<` : la vraie valeur est **inférieure ou égale** à la note affichée.

C'est normal, et c'est justement ce qui rend la recherche rapide : le coup choisi
a toujours une note exacte.

**Attention quand un coup gagnant est trouvé.** Dès que la recherche a trouvé une
victoire pour le premier coup, elle ne cherche plus qu'à vérifier que les autres
coups ne font pas mieux. Leurs notes sont alors des bornes proches de cette
victoire (`<W4`, `<W5`…) : cela veut dire « au mieux aussi bon », pas « gagnant ».
Appuie sur **E** pour voir leurs vraies valeurs : certains sont des victoires plus
lentes, d'autres ne gagnent pas du tout.

La touche **E** cherche de nouveau chaque coup envoyé avec la fenêtre complète
(un appel du `Searcher` sur la position après le coup, un niveau en moins) : toutes
les notes sont alors exactes. C'est plus long. Avec le top-K actif, chaque nouvelle
recherche recommence sa propre limite un niveau plus tôt : les notes exactes
peuvent différer un peu de celles de la recherche d'origine. Avec **T** (pleine
largeur), elles sont les vraies valeurs.

## La ligne de jeu (L)

Le `Searcher` ne rapporte pas la suite de coups qu'il avait en tête. **L** la
reconstruit en lui posant une série de questions : après le coup choisi (ou le coup
survolé), on lui demande le meilleur coup de l'adversaire avec un niveau de moins,
puis la meilleure réponse, etc. La ligne peut donc différer de celle qui a servi
dans la recherche d'origine.

## Ce que l'outil ne montre pas

Le `Searcher` ne rapporte que le meilleur coup, la note de chaque coup de la racine
et deux compteurs (nœuds, évaluations). L'outil ne montre donc pas l'arbre de
recherche interne : nombre de nœuds par coup ou par niveau, fenêtre alpha-bêta,
coupures dans les niveaux profonds.

## Utilisations typiques

- **Pourquoi l'IA a-t-elle joué ce coup ?** Recule jusqu'à la position, analyse, regarde
  l'anneau doré et la liste : quelle note, quelle place dans l'ordre, quels autres
  coups bien notés.
- **L'IA a raté une défense** : regarde la note des coups qui bloquent. Sont-ils
  envoyés à la recherche ? S'ils sont des points gris, la limite de coups les a
  écartés : essaie **T** pour voir si, en pleine largeur, un autre coup serait choisi.
- **Vérifier la zone des candidats** : change le rayon avec **R** et observe la
  bordure verte.
- **Voir la qualité du tri des coups** : si le meilleur coup a une mauvaise place
  dans l'ordre (`order #n` grand), la recherche l'essaie tard.
- **Comparer deux réglages** : analyse la même position avec deux profondeurs, avec ou
  sans top-K, et compare les compteurs et les temps (chaque analyse est mémorisée).
- **Tester un coup alternatif** : clique sur une case pour jouer ce coup, puis
  analyse la position qui en résulte.

## Limites à connaître

- **La fenêtre se fige** pendant une analyse. À la profondeur du jeu (10), c'est de
  l'ordre d'une demi-seconde ; les profondeurs plus hautes peuvent durer longtemps.
- La recherche est déterministe : deux analyses de la même position donnent le même
  résultat.
- Les poids sont ceux de `gomoku.conf`, sans profil de l'adversaire.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `recorder.py` | `analyse(...)` : interroge le `Searcher` (meilleur coup, notes de la racine, compteurs) et calcule l'ordre des candidats avec les mêmes fonctions C++ que la recherche ; `expected_line(...)` : la ligne de jeu ; structures `Analysis` et `RootMove`. |
| `gomoku_debug.py` | la fenêtre pygame : lecture d'un journal, navigation, dessin du plateau et du panneau. |

La recherche du jeu n'est jamais modifiée par l'outil.
