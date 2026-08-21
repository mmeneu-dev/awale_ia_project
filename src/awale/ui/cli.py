"""Point d'entrée de la commande `awale` : sous-commandes `play`, `watch`, `bench`."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from rich.console import Console

from awale.ai.base import Player
from awale.ai.greedy_player import GreedyPlayer
from awale.ai.human_player import HumanPlayer
from awale.ai.minimax_player import MinimaxPlayer
from awale.ai.random_player import RandomPlayer
from awale.config import Configuration
from awale.core.board import Joueur
from awale.core.exceptions import AwaleError
from awale.core.game import Game
from awale.logging_conf import configurer_logging
from awale.persistence.save_game import charger_partie, sauvegarder_partie
from awale.ui.renderer import afficher_fin_partie, afficher_plateau, afficher_reflexion_ia

DIFFICULTES = ("easy", "medium", "hard", "expert")
JOUEURS_IA = ("random", "greedy", "minimax")


def main(argv: list[str] | None = None) -> int:
    """Point d'entrée console (`pyproject.toml` : `awale = awale.ui.cli:main`)."""
    configuration = Configuration.depuis_yaml()
    logger = configurer_logging(configuration.niveau_log, configuration.fichier_log)
    console = Console()
    analyseur = _construire_analyseur()
    args = analyseur.parse_args(argv)

    try:
        if args.commande == "play":
            return _commande_play(args, configuration, console, logger)
        if args.commande == "watch":
            return _commande_watch(args, configuration, console, logger)
        if args.commande == "bench":
            return _commande_bench(console)
    except AwaleError as erreur:
        console.print(f"[red]Erreur :[/red] {erreur}")
        return 1

    analyseur.print_help()
    return 1


def _construire_analyseur() -> argparse.ArgumentParser:
    analyseur = argparse.ArgumentParser(
        prog="awale", description="Moteur de jeu d'Awalé et IA de recherche adversariale."
    )
    sous_commandes = analyseur.add_subparsers(dest="commande")

    play = sous_commandes.add_parser("play", help="Jouer une partie contre l'IA.")
    play.add_argument("--difficulty", choices=DIFFICULTES, default="medium")
    play.add_argument("--first", choices=("human", "ia"), default="human")
    play.add_argument("--save", type=Path, default=None, help="Fichier de sauvegarde à écrire en fin de partie.")
    play.add_argument("--load", type=Path, default=None, help="Reprendre une partie sauvegardée.")

    watch = sous_commandes.add_parser("watch", help="Faire s'affronter deux IA.")
    watch.add_argument("--p1", choices=JOUEURS_IA, default="minimax")
    watch.add_argument("--p2", choices=JOUEURS_IA, default="greedy")
    watch.add_argument("--difficulty", choices=DIFFICULTES, default="medium")
    watch.add_argument("--delay", type=float, default=0.5, help="Pause en secondes entre deux coups.")

    sous_commandes.add_parser("bench", help="Lancer le tournoi de benchmark (implémenté en phase 5).")

    return analyseur


def _creer_joueur_ia(type_ia: str, difficulte: str, configuration: Configuration) -> Player:
    """Fabrique un joueur IA par son nom court, utilisé par `play` et `watch`."""
    if type_ia == "random":
        return RandomPlayer(nom="Aléatoire")
    if type_ia == "greedy":
        return GreedyPlayer(nom="Glouton")
    parametres = configuration.difficultes[difficulte]
    return MinimaxPlayer(
        nom=f"Minimax ({difficulte})",
        profondeur_max=parametres.profondeur_max,
        temps_max_secondes=parametres.temps_max_secondes,
    )


def _commande_play(args: argparse.Namespace, configuration: Configuration, console: Console, logger) -> int:
    if args.load is not None:
        partie = charger_partie(args.load)
        console.print(f"[cyan]Partie reprise depuis {args.load}[/cyan]")
    else:
        partie = Game(limite_coups=configuration.limite_coups)

    ia = _creer_joueur_ia("minimax", args.difficulty, configuration)
    humain = HumanPlayer("Vous")
    joueur_sud, joueur_nord = (humain, ia) if args.first == "human" else (ia, humain)

    logger.info("Nouvelle partie CLI : difficulté=%s, premier=%s", args.difficulty, args.first)
    _derouler_partie(partie, joueur_sud, joueur_nord, console, logger)

    if args.save is not None:
        sauvegarder_partie(partie, args.save)
        console.print(f"[cyan]Partie sauvegardée dans {args.save}[/cyan]")

    return 0


def _commande_watch(args: argparse.Namespace, configuration: Configuration, console: Console, logger) -> int:
    joueur_sud = _creer_joueur_ia(args.p1, args.difficulty, configuration)
    joueur_nord = _creer_joueur_ia(args.p2, args.difficulty, configuration)
    partie = Game(limite_coups=configuration.limite_coups)

    logger.info("Partie IA vs IA : %s vs %s", args.p1, args.p2)
    _derouler_partie(partie, joueur_sud, joueur_nord, console, logger, delai=args.delay)
    return 0


def _commande_bench(console: Console) -> int:
    console.print("[yellow]La commande 'bench' sera implémentée en phase 5 (tournoi automatisé).[/yellow]")
    return 0


def _derouler_partie(
    partie: Game, joueur_sud: Player, joueur_nord: Player, console: Console, logger, delai: float = 0.0
) -> None:
    """Fait avancer `partie` jusqu'à sa fin en affichant chaque étape.

    Commun à `play` (un humain, une IA) et `watch` (deux IA) : les deux
    commandes ne diffèrent que par le type des joueurs et la pause entre les coups.
    """
    while not partie.est_terminee:
        afficher_plateau(console, partie)
        joueur = joueur_sud if partie.joueur_courant is Joueur.SUD else joueur_nord
        coup = joueur.choose_move(partie)
        partie.apply_move(coup)
        if isinstance(joueur, MinimaxPlayer):
            afficher_reflexion_ia(console, joueur, coup)
        logger.info("Coup joué par %s : case %s", joueur.nom, coup)
        if delai > 0:
            time.sleep(delai)

    afficher_plateau(console, partie)
    afficher_fin_partie(console, partie)
    logger.info("Partie terminée : statut=%s scores=%s", partie.statut.name, partie.scores)


if __name__ == "__main__":
    sys.exit(main())
