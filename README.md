# Gomoku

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

Compiler et lancer (humain Noir contre l'IA Blanc), depuis la racine du dépôt :

```bash
make run
```

`make` compile le module dans `cpp/build/` puis lance le jeu. Sans `make` :

```bash
make build
PYTHONPATH=cpp/build python3 -m src.gomoku              # humain contre l'IA
PYTHONPATH=cpp/build python3 -m src.gomoku --hotseat    # deux humains, avec suggestion de coup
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
résultat, temps de réflexion de l'IA à chaque coup et profondeur utilisée.
