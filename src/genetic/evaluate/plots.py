import matplotlib.pyplot as plt


def plot_head_to_head_results(
    wins: int,
    losses: int,
    draws: int
) -> None:

    labels = ["Victoires", "Défaites", "Matchs nuls"]
    results = [wins, losses, draws]

    plt.figure(figsize=(8, 5))
    plt.bar(labels, results)

    plt.title("Confrontation : IA entraînée vs IA originale")
    plt.ylabel("Nombre de matchs")
    plt.xlabel("Résultat de l'IA entraînée")

    plt.tight_layout()
    plt.show()


def plot_opponent_results(
    wins_trained: int,
    wins_original: int
) -> None:

    labels = ["IA entraînée", "IA originale"]
    results = [wins_trained, wins_original]

    plt.figure(figsize=(8, 5))
    plt.bar(labels, results)

    plt.title("Comparaison contre un adversaire fixe")
    plt.ylabel("Nombre de victoires")

    plt.tight_layout()
    plt.show()
