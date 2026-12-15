NAME        := Gomoku

CMAKE       := cmake
PYTHON      := .venv/bin/python
SYSTEM_PYTHON := python3

VENV_DIR    := .venv
CPP_DIR     := cpp
BUILD_DIR   := $(CPP_DIR)/build

# ============================================================
# Default target
# ============================================================

.DEFAULT_GOAL := all

# ============================================================
# Main targets
# ============================================================

all: build

# ============================================================
# Executable
# ============================================================

$(NAME): Makefile
	printf '%s\n' \
		'#!/bin/sh' \
		'' \
		'cd "$$(dirname "$$0")"' \
		'export PYTHONPATH="$(BUILD_DIR)"' \
		'exec "$(PYTHON)" -m src.gomoku' > $@
	chmod 755 $@

# ============================================================
# Python environment
# ============================================================

venv: $(PYTHON)

$(PYTHON):
	$(SYSTEM_PYTHON) -m venv $(VENV_DIR)

# Install dependencies only when requirements.txt changes
$(VENV_DIR)/.requirements-installed: requirements.txt | venv
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	touch $@

install: $(VENV_DIR)/.requirements-installed

activate: venv
	@echo "Run: source $(VENV_DIR)/bin/activate"

# ============================================================
# C++ compilation
# ============================================================

configure: install
	$(CMAKE) -S $(CPP_DIR) -B $(BUILD_DIR) \
		-DCMAKE_BUILD_TYPE=Release \
		-Dpybind11_DIR="$$($(PYTHON) -m pybind11 --cmakedir)"

build: configure $(NAME)
	$(CMAKE) --build $(BUILD_DIR) --parallel

# ============================================================
# Project commands
# ============================================================

run: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.gomoku

# Debug tool: make debug [LOG=logs/game_X.log]  (no LOG: an empty board)
debug: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.debug.gomoku_debug $(if $(LOG),"$(LOG)")

tests: build
	PYTHONPATH=.:$(BUILD_DIR) $(PYTHON) -m pytest -v -s

train: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.genetic.train.genetic_algorithm

evaluate: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.genetic.evaluate.comparative_games

# ============================================================
# Cleaning
# ============================================================

clean:
	rm -rf $(BUILD_DIR)
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov
	rm -f .coverage
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name '*.py[co]' -exec rm -f {} +

fclean: clean
	rm -rf $(VENV_DIR)
	rm -f $(NAME)

re:
	$(MAKE) fclean
	$(MAKE) all

# ============================================================
# Help
# ============================================================

help:
	@echo "Available targets:"
	@echo "  all       - Build the project"
	@echo "  venv      - Create the Python virtual environment"
	@echo "  install   - Install Python dependencies"
	@echo "  activate     - Display the activation command"
	@echo "  configure - Configure the CMake project"
	@echo "  build     - Compile the C++ module"
	@echo "  run       - Launch the game"
	@echo "  debug     - Launch the debug tool (make debug LOG=logs/game_X.log)"
	@echo "  tests     - Run tests"
	@echo "  train     - Launch the genetic algorithm"
	@echo "  evaluate  - Evaluate trained weights"
	@echo "  clean     - Remove build files and caches"
	@echo "  fclean    - Remove build files, caches and venv"
	@echo "  re        - Rebuild everything"

.PHONY: all venv install activate configure build run debug tests train evaluate clean fclean re help
