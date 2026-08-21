"""Sérialisation JSON d'une partie en cours, pour sauvegarde et reprise.

Seul l'état courant est conservé (plateau, scores, joueur au trait, coups déjà
joués), pas l'historique complet des coups : après une reprise, `undo_move`
ne peut donc remonter qu'aux coups joués depuis le chargement, et le compteur
de répétition de position repart de zéro. Ce compromis est documenté dans le
README ; le conserver intégralement demanderait de sérialiser aussi
l'historique de plateaux et le compteur de positions, ce qui n'apporte rien
pour l'usage visé (reprendre une partie interrompue).
"""

from __future__ import annotations

import json
from pathlib import Path

from awale.core.board import Board, Joueur
from awale.core.exceptions import PartieSauvegardeeInvalideError
from awale.core.game import Game

VERSION_FORMAT = 1
CLES_REQUISES = (
    "pits",
    "score_sud",
    "score_nord",
    "joueur_courant",
    "nombre_coups_joues",
    "limite_coups",
)


def sauvegarder_partie(game: Game, chemin: Path) -> None:
    """Écrit l'état courant de `game` en JSON dans `chemin`."""
    donnees = {
        "version": VERSION_FORMAT,
        "pits": list(game.plateau.pits),
        "score_sud": game.plateau.score_sud,
        "score_nord": game.plateau.score_nord,
        "joueur_courant": game.joueur_courant.name,
        "nombre_coups_joues": game.nombre_coups_joues,
        "limite_coups": game.limite_coups,
    }
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, indent=2, ensure_ascii=False), encoding="utf-8")


def charger_partie(chemin: Path) -> Game:
    """Reconstruit une `Game` depuis un fichier JSON produit par `sauvegarder_partie`.

    La limite de coups restante (limite d'origine moins les coups déjà joués)
    est recalculée pour que la limite totale de la partie reste respectée
    après reprise.

    Lève `PartieSauvegardeeInvalideError` (plutôt qu'une erreur brute de
    fichier/JSON) si `chemin` est absent, illisible ou incomplet, pour que la
    CLI puisse afficher un message clair plutôt qu'une trace Python.
    """
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
        if not all(cle in donnees for cle in CLES_REQUISES):
            raise PartieSauvegardeeInvalideError(f"Sauvegarde incomplète : {chemin}")
        plateau = Board(
            pits=tuple(donnees["pits"]),
            score_sud=donnees["score_sud"],
            score_nord=donnees["score_nord"],
        )
        joueur_courant = Joueur[donnees["joueur_courant"]]
        limite_restante = max(0, donnees["limite_coups"] - donnees["nombre_coups_joues"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as erreur:
        raise PartieSauvegardeeInvalideError(f"Sauvegarde illisible : {chemin} ({erreur})") from erreur

    return Game(plateau_initial=plateau, joueur_initial=joueur_courant, limite_coups=limite_restante)
