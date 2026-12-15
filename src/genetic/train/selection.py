from src.genetic.weights import HeuristicWeights


def select_bests(
        individuals: list[HeuristicWeights],
        strengths: list[float],
        selection_rate: float
) -> list[HeuristicWeights]:

    if len(individuals) != len(strengths):
        raise ValueError(
            "Individuals and strengths must have the same length."
        )

    ranked = sorted(
        zip(strengths, individuals),
        key=lambda item: item[0],
        reverse=True
    )

    selection_count = int(len(individuals) * selection_rate)

    return [
        individual
        for _, individual in ranked[:selection_count]
    ]
