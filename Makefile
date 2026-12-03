# # Tools
# PYTHON = python
# CMAKE = cmake

# # Directories
# CPP_DIR = cpp
# BUILD_DIR = $(CPP_DIR)/build

# # Default target
# .DEFAULT_GOAL := build

# # Configure the C++ project
# configure:
# 	$(CMAKE) -S $(CPP_DIR) -B $(BUILD_DIR) \
# 		-DCMAKE_BUILD_TYPE=Release \
# 		-Dpybind11_DIR="$$($(PYTHON) -m pybind11 --cmakedir)"

# # Compile the C++ module
# build: configure
# 	$(CMAKE) --build $(BUILD_DIR) --parallel

# # Compile and launch the game
# run: build
# 	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.gomoku

# tests: build
# 	PYTHONPATH=.:$(BUILD_DIR) pytest -v -s

# train: build
# 	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.genetic.genetic_algorithm

# # Remove generated build files
# clean:
# 	rm -rf $(BUILD_DIR)

# .PHONY: configure build run clean


# ============================================================
# Tools
# ============================================================

CMAKE       := cmake
PYTHON      := .venv/bin/python
SYSTEM_PYTHON := python3

# ============================================================
# Directories
# ============================================================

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

# ============================================================
# C++ compilation
# ============================================================

configure: install
	$(CMAKE) -S $(CPP_DIR) -B $(BUILD_DIR) \
		-DCMAKE_BUILD_TYPE=Release \
		-Dpybind11_DIR="$$($(PYTHON) -m pybind11 --cmakedir)"

build: configure
	$(CMAKE) --build $(BUILD_DIR) --parallel

# ============================================================
# Project commands
# ============================================================

run: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.gomoku

tests: build
	PYTHONPATH=.:$(BUILD_DIR) $(PYTHON) -m pytest -v -s

train: build
	PYTHONPATH=$(BUILD_DIR) $(PYTHON) -m src.genetic.genetic_algorithm

# ============================================================
# Cleaning
# ============================================================

clean:
	rm -rf $(BUILD_DIR)
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov
	rm -f .coverage
	find . -path ./$(VENV_DIR) -prune -o \
		-type d -name __pycache__ -prune -exec rm -rf {} +
	find . -path ./$(VENV_DIR) -prune -o \
		-type f -name '*.py[co]' -delete

fclean: clean
	rm -rf $(VENV_DIR)

re:
	$(MAKE) fclean
	$(MAKE) all

# ============================================================
# Help
# ============================================================

help:
	@echo "Available targets:"
	@echo "  all       - Create the Python environment and compile the project"
	@echo "  venv      - Create the Python virtual environment"
	@echo "  install   - Install Python dependencies"
	@echo "  configure - Configure the CMake project"
	@echo "  build     - Compile the C++ module"
	@echo "  run       - Compile and launch the game"
	@echo "  tests     - Compile and run tests"
	@echo "  train     - Compile and launch the genetic algorithm"
	@echo "  clean     - Remove build files and Python caches"
	@echo "  fclean    - clean + remove the virtual environment"
	@echo "  re        - fclean + all"

.PHONY: all venv install configure build run tests train clean fclean re help
