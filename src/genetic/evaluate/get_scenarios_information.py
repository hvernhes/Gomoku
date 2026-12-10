from pathlib import Path


def _get_row(
        line: str
) -> list[int]:

    cell_values = {
        ".": 0,
        "X": 1,
        "O": 2
    }

    row = [cell_values[cell] for cell in line.split()]

    return row


def get_starting_grids(
        scenarios_grid_file: Path
) -> list[list[list[int]]]:

    grids: list[list[list[int]]] = []
    grid: list[list[int]] = []

    with scenarios_grid_file.open() as file:
        for line in file:
            if not line.strip():
                grids.append(grid)
                grid = []
            else:
                grid.append(_get_row(line))

        grids.append(grid)

    return grids


def get_starting_captures(
        scenarios_captures_file: Path
) -> list[list[int]]:

    captures: list[list[int]] = []

    with scenarios_captures_file.open() as file:
        for line in file:
            values = line.split()
            captures.append([0, int(values[1][:1]), int(values[3][:1])])

    return captures
