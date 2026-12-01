from ai_engine import (
    CellState,
    Coordinate,
    handle_empty_adjacent_cell,
)


BLACK = CellState.BLACK
WHITE = CellState.WHITE
EMPTY = CellState.EMPTY


def create_empty_grid():
    return [[EMPTY for _ in range(19)] for _ in range(19)]


def test_adds_alignment_in_positive_direction():
    grid = create_empty_grid()

    # Trois pierres noires à droite de la cellule de départ.
    grid[9][10] = BLACK
    grid[9][11] = BLACK
    grid[9][12] = BLACK

    alignments = []

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert len(result[0].cells) == 4


def test_adds_alignment_in_negative_direction():
    grid = create_empty_grid()

    # Trois pierres noires à gauche de la cellule de départ.
    grid[9][6] = BLACK
    grid[9][7] = BLACK
    grid[9][8] = BLACK

    alignments = []

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert len(result[0].cells) == 4


def test_does_not_add_alignment_when_sign_is_zero():
    grid = create_empty_grid()

    # Deux pierres noires de chaque côté de la cellule de départ.
    grid[9][7] = BLACK
    grid[9][8] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    alignments = []

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert result == []


def test_does_not_add_alignment_with_less_than_three_stones():
    grid = create_empty_grid()

    # Seulement deux pierres noires à droite.
    grid[9][10] = BLACK

    alignments = []

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert result == []


def test_preserves_existing_alignments_when_sign_is_zero():
    grid = create_empty_grid()

    existing_alignment = {
        "cells": [
            Coordinate(5, 5),
            Coordinate(5, 6),
            Coordinate(5, 7),
        ],
        "broken": False,
        "free": 2,
    }

    # À adapter si tu construis tes objets Alignment directement.
    from ai_engine import Alignment

    alignments = [
        Alignment(
            existing_alignment["cells"],
            existing_alignment["broken"],
            existing_alignment["free"],
        )
    ]

    # Deux pierres de chaque côté : sign == 0.
    grid[9][7] = BLACK
    grid[9][8] = BLACK
    grid[9][10] = BLACK
    grid[9][11] = BLACK

    result = handle_empty_adjacent_cell(
        alignments,
        grid,
        Coordinate(9, 9),
        (0, 1),
        BLACK,
        WHITE,
    )

    assert len(result) == 1
    assert len(result[0].cells) == 3
