"""Rendu du plateau et des informations de partie avec la bibliothèque rich."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from awale.ai.minimax_player import MinimaxPlayer
from awale.core.game import Game, StatutPartie
from awale.core.rules import Coup

_LIBELLES_STATUT = {
    StatutPartie.VICTOIRE_SUD: "Victoire de Sud",
    StatutPartie.VICTOIRE_NORD: "Victoire de Nord",
    StatutPartie.EGALITE: "Égalité",
}


def afficher_plateau(console: Console, game: Game) -> None:
    """Affiche le plateau : rangée Nord (cases 6-11) au-dessus de la rangée Sud (0-5)."""
    plateau = game.plateau
    table = Table(show_header=False, box=None, pad_edge=False)
    for _ in range(6):
        table.add_column(justify="center", width=5)

    table.add_row(*(f"[{c}]" for c in range(6, 12)), style="dim")
    table.add_row(*(str(plateau.pits[c]) for c in range(6, 12)), style="bold cyan")
    table.add_row(*(str(plateau.pits[c]) for c in range(0, 6)), style="bold yellow")
    table.add_row(*(f"[{c}]" for c in range(0, 6)), style="dim")

    console.print(table)
    console.print(f"Score — Sud : {plateau.score_sud}   Nord : {plateau.score_nord}")
    console.print(f"Au trait : {game.joueur_courant.name}")


def afficher_reflexion_ia(console: Console, joueur: MinimaxPlayer, coup: Coup) -> None:
    """Affiche le coup joué par une IA de recherche et le bilan de sa réflexion."""
    stats = joueur.derniere_recherche
    console.print(
        f"[bold]{joueur.nom}[/bold] joue la case {coup} "
        f"(profondeur {stats.profondeur_atteinte}, {stats.noeuds_explores} nœuds, "
        f"{stats.temps_ecoule_secondes:.2f}s)"
    )


def afficher_fin_partie(console: Console, game: Game) -> None:
    """Affiche le résultat final d'une partie terminée."""
    score_sud, score_nord = game.scores
    message = _LIBELLES_STATUT.get(game.statut, "Partie terminée")
    console.print(f"[bold green]{message}[/bold green] — Sud : {score_sud}, Nord : {score_nord}")
