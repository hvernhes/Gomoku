<!-- # Gomoku

Projet de l'École 42 : un jeu de Gomoku (avec captures, endgame capture et interdiction du double-three) dont l'objectif est une IA basée sur Minimax capable de battre des joueurs humains.

## Lancer le projet

Le cœur du jeu (plateau, règles, heuristique, recherche Minimax) est en C++ et
compilé en module Python (`ai_engine`) ; l'interface (pygame), la boucle de jeu
et les journaux de parties restent en Python.

Prérequis : Python 3, `cmake` et un compilateur C++20 (clang ou gcc).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Compiler et lancer, depuis la racine du dépôt :

```bash
make run
```

`make` compile le module dans `cpp/build/` puis ouvre le **menu** du jeu : on y
choisit le mode (contre l'IA ou hotseat à deux), sa couleur et le niveau de l'IA
(Easy : profondeur 1, Medium : 2, Hard : 6, Hardcore : 10). Le niveau est choisi
avant la partie. Le niveau préselectionné est celui qui correspond à `depth`
dans `gomoku.conf`. Dans la partie, le bouton **Hint** (panneau de droite)
suggère un coup au joueur dont c'est le tour, en profondeur 10 : la case
conseillée s'affiche en vert, avec le temps de calcul. Le bouton **Menu**
revient au menu. Sans `make` :

```bash
make build
PYTHONPATH=cpp/build python3 -m src.gomoku              # menu
PYTHONPATH=cpp/build python3 -m src.gomoku --hotseat    # deux humains, sans passer par le menu
```

Tests (ceux de `tests/` ; `pytest` n'est pas dans `requirements.txt`) :

```bash
pip install pytest
make tests
```

## Réglages de l'IA : `gomoku.conf`

Le fichier `gomoku.conf` (à la racine du dépôt) règle l'IA sans toucher au
code. Il est lu par le C++ au lancement du jeu :

* `depth` : profondeur de la recherche (1 à 32) ;
* `candidate_radius` : distance maximale (en cases) entre un coup envisagé et
  une pierre déjà posée (0 à 18) ;
* les 14 poids de l'heuristique (`three_open_stones`, `capture_two`, ...).

Format : une ligne `clé = valeur`, les commentaires commencent par `#`. Une
clé absente garde sa valeur par défaut ; une clé inconnue, en double, ou une
valeur hors limites arrête le jeu avec un message `fichier:ligne: raison`
avant l'ouverture de la fenêtre.

Les valeurs du fichier sont celles de `heuristic.py` (qui sert encore à
l'algorithme génétique) : si on change un poids, il faut le changer aux deux
endroits.

## Journaux de parties

Chaque partie est enregistrée dans `logs/` (ignoré par git) : coups, captures,
résultat, temps de réflexion de l'IA à chaque coup et profondeur utilisée. -->


# ⚫ Gomoku — AI-powered Gomoku

A Gomoku project implementing a playable game and an AI opponent, using **Python and C++**.

The goal is to build a Gomoku engine that follows the project's rules and an AI capable of selecting strong moves through heuristic evaluation and search.

---

## 🎮 Game Features

The game is played on a 19×19 board and implements the following rules:
- **Five in a row**: align five or more stones to win.
- **Captures**: capture pairs of opponent stones by flanking them with your own stones.
- **Capture victory**: capture ten opponent stones to win.
- **Endgame capture**: account for possible captures that could break a winning alignment.
- **Double-three restriction**: moves that create two free-three alignments are forbidden.

The graphical interface provides several ways to play:
- **Hot seat**: play against another human on the same computer.
- **Play against AI**: choose between four difficulty levels.
- **Choose your color**: play as Black or White.
- **Starting positions**: choose between four different opening configurations.
- **Blitz mode**: play with a time limit for each move.

---

## 🧠 AI Algorithm

The AI uses Minimax with Alpha-Beta pruning to explore possible moves and select the most promising one.

Each board position is evaluated using a heuristic that considers several strategic factors:

- stone alignments and their potential
- capture opportunities and captured stones
- positional advantages on the board

Each factor has an associated weight that determines its importance in the evaluation.

Alpha-Beta pruning reduces the number of positions explored by eliminating branches that cannot influence the final decision, making the search more efficient.

The project also includes a genetic algorithm to optimize the heuristic weights by having different AI configurations compete against one another.

---

## 🚀 Usage

The project uses a Makefile to build and run the game, launch the debug mode and train the AI.

First, build the project and install its dependencies:

```bash
make
```

Then, launch the game:

```bash
./Gomoku
```

### Additional commands

- `make run` — launch the game.
- `make debug LOG=logs/game_X.log` — open the debug mode using a game log.
- `make train` — train the AI using the genetic algorithm to optimize its heuristic weights.
- `make evaluate` — evaluate and compare trained AI weights against the original AI and a fixed opponent.
- `make tests` — run the test suite.

Run `make help` to see all available commands.

---

## 🛠️ Tech Stack

- **Python** — graphical interface (Pygame), game loop, game logs, AI training and evaluation tools.
- **C++** — game board, rules, heuristic evaluation and Minimax search.
