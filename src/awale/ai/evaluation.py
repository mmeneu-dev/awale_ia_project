"""Fonction d'évaluation pondérée d'une position d'Awalé.

Chaque composante mesure un avantage de `joueur` par rapport à son adversaire
(toujours une différence, jamais une valeur absolue) : cette construction
garantit à elle seule la propriété de symétrie exigée par une recherche
négamax (`evaluer(plateau, j) == -evaluer(plateau, j.adversaire)`), puisque
échanger joueur et adversaire inverse mécaniquement le signe de chaque terme.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

from awale.core.board import SEUIL_VICTOIRE, Board, Joueur, cases_du_joueur
from awale.core.rules import Rules

CASE_GRENIER_SEUIL = 12
"""Une case à 12 graines ou plus ne peut plus jamais être vidée par une seule
capture (qui retire au plus 3 graines) : elle constitue une réserve sûre."""

GRAINES_MENACEES = (1, 2)
"""Une case adverse à 1 ou 2 graines devient capturable (2 ou 3) dès qu'une
seule graine y est semée : c'est une menace immédiate, pas encore réalisée."""


@dataclass(frozen=True, slots=True)
class Ponderations:
    """Poids de chaque composante de l'évaluation, ajustables sans toucher au code."""

    graines_capturees: float = 10.0
    zone_vulnerable: float = 1.0
    case_grenier: float = 2.0
    mobilite: float = 0.5
    graines_camp: float = 0.5
    proximite_victoire: float = 3.0

    @staticmethod
    def depuis_yaml(chemin: Path) -> Ponderations:
        """Charge des pondérations depuis un fichier YAML (voir `data/ponderations_evaluation.yaml`).

        Ne fournir que les clés à modifier est suffisant : les autres gardent
        leur valeur par défaut, ce qui permet d'ajuster le style de jeu de
        l'IA (agressif, prudent...) sans dupliquer tous les poids.
        """
        donnees = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
        return Ponderations(**donnees)


def evaluer(plateau: Board, joueur: Joueur, ponderations: Ponderations | None = None) -> float:
    """Évalue `plateau` du point de vue de `joueur` : positif lui est favorable."""
    p = ponderations or Ponderations()
    adversaire = joueur.adversaire
    return (
        p.graines_capturees * _difference(_score_captures, plateau, joueur, adversaire)
        + p.zone_vulnerable * _difference(_menace_posee, plateau, joueur, adversaire)
        + p.case_grenier * _difference(_cases_grenier, plateau, joueur, adversaire)
        + p.mobilite * _difference(_mobilite, plateau, joueur, adversaire)
        + p.graines_camp * _difference(_graines_camp, plateau, joueur, adversaire)
        + p.proximite_victoire * _difference(_proximite_victoire, plateau, joueur, adversaire)
    )


Caracteristique = Callable[[Board, Joueur], float]


def _difference(caracteristique: Caracteristique, plateau: Board, joueur: Joueur, adversaire: Joueur) -> float:
    """Factorise le motif `f(joueur) - f(adversaire)` commun à toutes les composantes."""
    return caracteristique(plateau, joueur) - caracteristique(plateau, adversaire)


def _score_captures(plateau: Board, joueur: Joueur) -> float:
    """Graines déjà capturées par `joueur` : la composante la plus directement
    liée à la victoire (seuil de 25 graines capturées)."""
    return plateau.score_sud if joueur is Joueur.SUD else plateau.score_nord


def _menace_posee(plateau: Board, joueur: Joueur) -> float:
    """Graines dans les cases de l'adversaire de `joueur` contenant 1 ou 2 graines,
    donc capturables au prochain coup de `joueur`."""
    adversaire = joueur.adversaire
    return sum(plateau.pits[c] for c in cases_du_joueur(adversaire) if plateau.pits[c] in GRAINES_MENACEES)


def _cases_grenier(plateau: Board, joueur: Joueur) -> float:
    """Nombre de cases de `joueur` à 12 graines ou plus, à l'abri de toute capture."""
    return sum(1 for c in cases_du_joueur(joueur) if plateau.pits[c] >= CASE_GRENIER_SEUIL)


def _mobilite(plateau: Board, joueur: Joueur) -> float:
    """Nombre de coups légaux dont dispose `joueur` sur `plateau`."""
    return len(Rules.coups_legaux(plateau, joueur))


def _graines_camp(plateau: Board, joueur: Joueur) -> float:
    """Graines encore présentes dans le camp de `joueur` (non capturées, ni siennes ni adverses)."""
    return plateau.total_graines_de(joueur)


def _proximite_victoire(plateau: Board, joueur: Joueur) -> float:
    """Croît de façon non linéaire (quadratique) à l'approche du seuil de 25
    graines capturées, pour inciter l'IA à concrétiser une avance en fin de
    partie plutôt qu'à simplement accumuler un écart de graines capturées,
    ce que `_score_captures` mesure déjà de façon linéaire."""
    return (_score_captures(plateau, joueur) / SEUIL_VICTOIRE) ** 2
