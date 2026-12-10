import ai_engine


def test_coordinate_binding() -> None:
    coordinate = ai_engine.Coordinate(5, 6)

    assert coordinate.row == 5
    assert coordinate.column == 6


def test_alignment_binding() -> None:
    first = ai_engine.Coordinate(5, 6)
    second = ai_engine.Coordinate(5, 7)

    cells = [first, second]

    alignment = ai_engine.Alignment(cells, 2, False, 2, True)

    assert alignment.cells[0].row == 5
    assert alignment.cells[0].column == 6
    assert alignment.cells[1].row == 5
    assert alignment.cells[1].column == 7

    assert alignment.stones_count == 2
    assert alignment.broken is False
    assert alignment.free == 2


def test_alignment_attributes_modification() -> None:

    alignment = ai_engine.Alignment([], 0, False, 2, True)

    alignment.broken = True
    alignment.free = 1

    assert alignment.broken is True
    assert alignment.free == 1
