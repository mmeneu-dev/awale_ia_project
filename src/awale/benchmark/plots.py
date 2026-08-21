"""Génération des graphiques matplotlib de performance à partir des mesures du benchmark."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend sans affichage : nécessaire en CI et en environnement headless

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from awale.benchmark.tournament import (
    RACINE_PROJET,
    MesureElagage,
    MesureForce,
    MesureTemps,
    ResultatsBenchmark,
    StatistiquesDuel,
)

DOSSIER_GRAPHIQUES_PAR_DEFAUT = RACINE_PROJET / "docs" / "assets"


def _sauvegarder(figure: Figure, chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(chemin, dpi=150)
    plt.close(figure)


def graphique_efficacite_elagage(mesures: list[MesureElagage], chemin: Path) -> None:
    """Nœuds explorés (échelle log) par le négamax nu et par l'alpha-bêta, selon la profondeur.

    C'est le graphique le plus parlant du projet : la courbe alpha-bêta reste
    quasiment plate quand la courbe négamax nu explose exponentiellement.
    """
    profondeurs = [m.profondeur for m in mesures]
    figure, axe = plt.subplots(figsize=(7, 5))
    axe.plot(profondeurs, [m.noeuds_minimax for m in mesures], marker="o", label="Négamax nu")
    axe.plot(profondeurs, [m.noeuds_alpha_beta for m in mesures], marker="o", label="Négamax alpha-bêta")
    axe.set_yscale("log")
    axe.set_xlabel("Profondeur de recherche")
    axe.set_ylabel("Nœuds explorés (échelle logarithmique)")
    axe.set_title("Efficacité de l'élagage alpha-bêta")
    axe.legend()
    axe.grid(True, which="both", linestyle=":", alpha=0.5)
    _sauvegarder(figure, chemin)


def graphique_temps_reflexion(mesures: list[MesureTemps], chemin: Path) -> None:
    """Temps de réflexion moyen par coup de MinimaxPlayer, selon la profondeur."""
    profondeurs = [str(m.profondeur) for m in mesures]
    temps = [m.temps_moyen_secondes for m in mesures]
    figure, axe = plt.subplots(figsize=(7, 5))
    axe.bar(profondeurs, temps, color="steelblue")
    axe.set_xlabel("Profondeur de recherche")
    axe.set_ylabel("Temps de réflexion moyen par coup (s)")
    axe.set_title("Temps de réflexion selon la profondeur")
    _sauvegarder(figure, chemin)


def graphique_force_par_profondeur(mesures: list[MesureForce], chemin: Path) -> None:
    """Taux de victoire de la profondeur la plus forte face à profondeur - 2."""
    etiquettes = [f"{m.profondeur_forte} vs {m.profondeur_faible}" for m in mesures]
    totaux = [m.victoires_fort + m.victoires_faible + m.egalites for m in mesures]
    taux = [(m.victoires_fort / t * 100 if t else 0.0) for m, t in zip(mesures, totaux, strict=True)]

    figure, axe = plt.subplots(figsize=(7, 5))
    axe.bar(etiquettes, taux, color="seagreen")
    axe.axhline(50, color="gray", linestyle="--", linewidth=1, label="50 % (force égale)")
    axe.set_ylim(0, 100)
    axe.set_xlabel("Confrontation (profondeur forte vs profondeur faible)")
    axe.set_ylabel("Taux de victoire de la profondeur forte (%)")
    axe.set_title("Force de l'IA en fonction de la profondeur")
    axe.legend()
    _sauvegarder(figure, chemin)


def graphique_matrice_victoires(matrice: dict[tuple[str, str], StatistiquesDuel], chemin: Path) -> None:
    """Barres empilées victoires/égalités/défaites pour chaque duel du tournoi."""
    etiquettes = [f"{nom_a} vs {nom_b}" for nom_a, nom_b in matrice]
    victoires_a = [bilan.victoires_a for bilan in matrice.values()]
    egalites = [bilan.egalites for bilan in matrice.values()]
    victoires_b = [bilan.victoires_b for bilan in matrice.values()]
    bas_egalites = victoires_a
    bas_b = [a + e for a, e in zip(victoires_a, egalites, strict=True)]

    figure, axe = plt.subplots(figsize=(8, 5))
    axe.bar(etiquettes, victoires_a, label="Victoires du joueur A")
    axe.bar(etiquettes, egalites, bottom=bas_egalites, label="Égalités")
    axe.bar(etiquettes, victoires_b, bottom=bas_b, label="Victoires du joueur B")
    axe.set_ylabel("Nombre de parties")
    axe.set_title("Matrice de victoires du tournoi")
    axe.legend()
    plt.setp(axe.get_xticklabels(), rotation=15, ha="right")
    _sauvegarder(figure, chemin)


def generer_tous_les_graphiques(
    resultats: ResultatsBenchmark, dossier: Path = DOSSIER_GRAPHIQUES_PAR_DEFAUT
) -> None:
    """Génère et sauvegarde les quatre graphiques du benchmark dans `dossier`."""
    graphique_matrice_victoires(resultats.matrice, dossier / "matrice_victoires.png")
    graphique_efficacite_elagage(resultats.elagage, dossier / "efficacite_elagage.png")
    graphique_temps_reflexion(resultats.temps, dossier / "temps_reflexion.png")
    graphique_force_par_profondeur(resultats.force, dossier / "force_par_profondeur.png")
