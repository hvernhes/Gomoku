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

Run `make help` to see all available commands.

---

## 🛠️ Tech Stack

- **Python** — graphical interface (Pygame), game loop, game logs, AI training and evaluation tools.
- **C++** — game board, rules, heuristic evaluation and Minimax search.
