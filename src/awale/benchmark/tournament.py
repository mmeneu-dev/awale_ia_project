"""Tournoi automatisé entre joueurs et mesures de performance du moteur de recherche.

Produit les quatre résultats chiffrés attendus par la phase 5 : matrice de
victoires, efficacité de l'élagage alpha-bêta, temps de réflexion moyen selon
la profondeur, taux de succès de la table de transposition, et force de l'IA
en fonction de la profondeur de recherche.
"""

from __future__ import annotations

import csv
import itertools
import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from awale.ai.base import Player
from awale.ai.evaluation import evaluer
from awale.ai.greedy_player import GreedyPlayer
from awale.ai.minimax_player import MinimaxPlayer
from awale.ai.random_player import RandomPlayer
from awale.ai.search import negamax, negamax_alpha_beta
from awale.ai.transposition import TableTransposition, TableZobrist
from awale.core.board import Board, Joueur
from awale.core.game import Game

RACINE_PROJET = Path(__file__).resolve().parents[3]
DOSSIER_RESULTATS_PAR_DEFAUT = RACINE_PROJET / "data" / "results"

FabriqueJoueur = Callable[[], Player]
LIMITE_COUPS_TOURNOI = 200


def _evaluation_par_defaut(plateau: Board, joueur: Joueur) -> float:
    return evaluer(plateau, joueur)


def position_aleatoire(rng: random.Random, longueur_max: int = 40) -> Game:
    """Simule une partie aléatoire de longueur variable, pour obtenir une
    position de jeu réellement atteignable (conservation des graines, famine,
    etc.), plutôt qu'un plateau tiré au hasard qui pourrait être incohérent."""
    partie = Game()
    for _ in range(rng.randint(0, longueur_max)):
        if partie.est_terminee:
            break
        partie.apply_move(rng.choice(partie.coups_legaux()))
    return partie


def position_aleatoire_non_terminee(rng: random.Random, longueur_max: int = 40) -> Game:
    """Comme `position_aleatoire`, en écartant les parties déjà terminées."""
    while True:
        partie = position_aleatoire(rng, longueur_max)
        if not partie.est_terminee:
            return partie


@dataclass(frozen=True, slots=True)
class ResultatPartie:
    """Issue d'une partie complète jouée entre deux instances de `Player`."""

    score_sud: int
    score_nord: int
    nombre_coups: int

    @property
    def vainqueur(self) -> str | None:
        """`"sud"`, `"nord"`, ou `None` en cas d'égalité."""
        if self.score_sud > self.score_nord:
            return "sud"
        if self.score_nord > self.score_sud:
            return "nord"
        return None


def jouer_partie(
    joueur_sud: Player, joueur_nord: Player, limite_coups: int = LIMITE_COUPS_TOURNOI
) -> ResultatPartie:
    """Joue une partie complète entre deux joueurs déjà instanciés."""
    partie = Game(limite_coups=limite_coups)
    while not partie.est_terminee:
        joueur = joueur_sud if partie.joueur_courant is Joueur.SUD else joueur_nord
        partie.apply_move(joueur.choose_move(partie))
    score_sud, score_nord = partie.scores
    return ResultatPartie(score_sud, score_nord, partie.nombre_coups_joues)


@dataclass
class StatistiquesDuel:
    """Bilan d'un affrontement entre deux joueurs nommés, toutes parties confondues."""

    victoires_a: int = 0
    victoires_b: int = 0
    egalites: int = 0


def matrice_victoires(
    fabriques: dict[str, FabriqueJoueur],
    nombre_parties: int = 100,
    limite_coups: int = LIMITE_COUPS_TOURNOI,
) -> dict[tuple[str, str], StatistiquesDuel]:
    """Fait s'affronter chaque joueur contre chaque autre `nombre_parties` fois,
    en alternant le camp de départ pour ne pas avantager artificiellement celui
    qui commence.

    La reproductibilité (graine aléatoire fixée) est à la charge des fabriques
    de joueurs elles-mêmes ; `executer_suite_de_benchmarks` fournit des
    fabriques déterministes prêtes à l'emploi.
    """
    noms = list(fabriques)
    resultats: dict[tuple[str, str], StatistiquesDuel] = {}
    for indice_a, nom_a in enumerate(noms):
        for nom_b in noms[indice_a + 1 :]:
            bilan = StatistiquesDuel()
            for partie_index in range(nombre_parties):
                joueur_a, joueur_b = fabriques[nom_a](), fabriques[nom_b]()
                a_commence = partie_index % 2 == 0
                if a_commence:
                    resultat = jouer_partie(joueur_a, joueur_b, limite_coups)
                    vainqueur_a = resultat.vainqueur == "sud"
                    vainqueur_b = resultat.vainqueur == "nord"
                else:
                    resultat = jouer_partie(joueur_b, joueur_a, limite_coups)
                    vainqueur_b = resultat.vainqueur == "sud"
                    vainqueur_a = resultat.vainqueur == "nord"
                if vainqueur_a:
                    bilan.victoires_a += 1
                elif vainqueur_b:
                    bilan.victoires_b += 1
                else:
                    bilan.egalites += 1
            resultats[(nom_a, nom_b)] = bilan
    return resultats


@dataclass(frozen=True, slots=True)
class MesureElagage:
    """Nœuds explorés à une profondeur donnée, avec et sans élagage alpha-bêta."""

    profondeur: int
    noeuds_minimax: int
    noeuds_alpha_beta: int


def efficacite_elagage(profondeurs: list[int], plateau: Board | None = None) -> list[MesureElagage]:
    """Compare, à profondeur croissante, les nœuds explorés par le négamax nu
    et par le négamax alpha-bêta depuis la même position (le plateau initial
    par défaut, le plus riche en branchement)."""
    plateau_depart = plateau or Board.initial()
    mesures = []
    for profondeur in profondeurs:
        noeuds_minimax = negamax(
            Game(plateau_initial=plateau_depart), profondeur, _evaluation_par_defaut
        ).noeuds_explores
        noeuds_alpha_beta = negamax_alpha_beta(
            Game(plateau_initial=plateau_depart), profondeur, _evaluation_par_defaut
        ).noeuds_explores
        mesures.append(MesureElagage(profondeur, noeuds_minimax, noeuds_alpha_beta))
    return mesures


@dataclass(frozen=True, slots=True)
class MesureTemps:
    """Temps de réflexion moyen par coup de `MinimaxPlayer` à une profondeur donnée."""

    profondeur: int
    temps_moyen_secondes: float


def temps_reflexion_moyen(profondeurs: list[int], nombre_coups: int = 10, graine: int = 0) -> list[MesureTemps]:
    """Mesure le temps moyen que met `MinimaxPlayer` à choisir un coup, à
    profondeur fixe et temps illimité, sur des positions réellement atteignables.
    """
    mesures = []
    for profondeur in profondeurs:
        joueur = MinimaxPlayer(profondeur_max=profondeur, temps_max_secondes=60.0)
        rng = random.Random(graine)
        temps_total = 0.0
        for _ in range(nombre_coups):
            partie = position_aleatoire_non_terminee(rng)
            debut = time.monotonic()
            joueur.choose_move(partie)
            temps_total += time.monotonic() - debut
        mesures.append(MesureTemps(profondeur, temps_total / nombre_coups))
    return mesures


def taux_succes_transposition(profondeur: int = 4, nombre_positions: int = 20, graine: int = 0) -> float:
    """Mesure le taux de succès de la table de transposition en situation réelle
    d'approfondissement itératif (comme `MinimaxPlayer`) : sur chaque position,
    les profondeurs 1 à `profondeur` sont recherchées successivement avec la
    même table, si bien que chaque profondeur supplémentaire réutilise les
    résultats mémorisés aux profondeurs précédentes — contrairement à des
    recherches isolées à profondeur fixe, qui ne partagent presque rien d'une
    position à l'autre.
    """
    table = TableTransposition()
    zobrist = TableZobrist()
    rng = random.Random(graine)
    for _ in range(nombre_positions):
        partie = position_aleatoire_non_terminee(rng)
        for p in range(1, profondeur + 1):
            negamax_alpha_beta(partie, p, _evaluation_par_defaut, table=table, zobrist=zobrist)
    return table.taux_succes


@dataclass(frozen=True, slots=True)
class MesureForce:
    """Bilan d'un affrontement entre deux profondeurs de `MinimaxPlayer`."""

    profondeur_forte: int
    profondeur_faible: int
    victoires_fort: int
    victoires_faible: int
    egalites: int


def force_par_profondeur(
    paires_profondeurs: list[tuple[int, int]],
    nombre_parties: int = 100,
    limite_coups: int = LIMITE_COUPS_TOURNOI,
) -> list[MesureForce]:
    """Pour chaque paire (profondeur forte, profondeur faible), mesure le taux
    de victoire de la profondeur la plus élevée, camp de départ alterné."""
    mesures = []
    for profondeur_forte, profondeur_faible in paires_profondeurs:
        victoires_fort = victoires_faible = egalites = 0
        for partie_index in range(nombre_parties):
            fort = MinimaxPlayer(
                f"Minimax-{profondeur_forte}", profondeur_max=profondeur_forte, temps_max_secondes=30.0
            )
            faible = MinimaxPlayer(
                f"Minimax-{profondeur_faible}", profondeur_max=profondeur_faible, temps_max_secondes=30.0
            )
            if partie_index % 2 == 0:
                resultat, camp_fort = jouer_partie(fort, faible, limite_coups), "sud"
            else:
                resultat, camp_fort = jouer_partie(faible, fort, limite_coups), "nord"
            if resultat.vainqueur == camp_fort:
                victoires_fort += 1
            elif resultat.vainqueur is None:
                egalites += 1
            else:
                victoires_faible += 1
        mesures.append(
            MesureForce(profondeur_forte, profondeur_faible, victoires_fort, victoires_faible, egalites)
        )
    return mesures


@dataclass(frozen=True, slots=True)
class ResultatsBenchmark:
    """Regroupe toutes les mesures d'une exécution complète du benchmark."""

    matrice: dict[tuple[str, str], StatistiquesDuel]
    elagage: list[MesureElagage]
    temps: list[MesureTemps]
    taux_succes_tt: float
    force: list[MesureForce]


def executer_suite_de_benchmarks(
    nombre_parties: int = 100,
    profondeurs_elagage: tuple[int, ...] = (1, 2, 3, 4, 5, 6),
    profondeurs_temps: tuple[int, ...] = (2, 4, 6),
    nombre_coups_temps: int = 10,
    profondeur_tt: int = 4,
    nombre_positions_tt: int = 20,
    paires_force: tuple[tuple[int, int], ...] = ((4, 2), (6, 4)),
    graine: int = 42,
) -> ResultatsBenchmark:
    """Exécute l'ensemble des mesures du benchmark avec une graine aléatoire
    fixée, pour des résultats reproductibles d'une exécution à l'autre.

    Tous les paramètres ont une valeur par défaut conforme à l'énoncé (100
    parties, profondeurs 1 à 6...), mais restent ajustables pour des
    exécutions plus rapides (tests automatisés, démonstration `--quick`).
    """
    compteur_graine = itertools.count()
    def fabriquer_aleatoire() -> Player:
        return RandomPlayer(nom="Aléatoire", generateur=random.Random(graine + next(compteur_graine)))

    fabriques: dict[str, FabriqueJoueur] = {
        "aleatoire": fabriquer_aleatoire,
        "glouton": lambda: GreedyPlayer(nom="Glouton"),
        "minimax": lambda: MinimaxPlayer(nom="Minimax", profondeur_max=3, temps_max_secondes=5.0),
    }
    return ResultatsBenchmark(
        matrice=matrice_victoires(fabriques, nombre_parties=nombre_parties),
        elagage=efficacite_elagage(list(profondeurs_elagage)),
        temps=temps_reflexion_moyen(list(profondeurs_temps), nombre_coups=nombre_coups_temps, graine=graine),
        taux_succes_tt=taux_succes_transposition(
            profondeur=profondeur_tt, nombre_positions=nombre_positions_tt, graine=graine
        ),
        force=force_par_profondeur(list(paires_force), nombre_parties=nombre_parties),
    )


def exporter_csv(chemin: Path, lignes: list[dict[str, object]]) -> None:
    """Écrit `lignes` (dictionnaires de même forme) en CSV dans `chemin`."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        if not lignes:
            return
        redacteur = csv.DictWriter(fichier, fieldnames=list(lignes[0].keys()))
        redacteur.writeheader()
        redacteur.writerows(lignes)


def exporter_resultats(resultats: ResultatsBenchmark, dossier: Path = DOSSIER_RESULTATS_PAR_DEFAUT) -> None:
    """Exporte toutes les mesures du benchmark en fichiers CSV bruts dans `dossier`."""
    exporter_csv(
        dossier / "matrice_victoires.csv",
        [
            {
                "joueur_a": nom_a,
                "joueur_b": nom_b,
                "victoires_a": bilan.victoires_a,
                "victoires_b": bilan.victoires_b,
                "egalites": bilan.egalites,
            }
            for (nom_a, nom_b), bilan in resultats.matrice.items()
        ],
    )
    exporter_csv(
        dossier / "efficacite_elagage.csv",
        [
            {
                "profondeur": m.profondeur,
                "noeuds_minimax": m.noeuds_minimax,
                "noeuds_alpha_beta": m.noeuds_alpha_beta,
            }
            for m in resultats.elagage
        ],
    )
    exporter_csv(
        dossier / "temps_reflexion.csv",
        [{"profondeur": m.profondeur, "temps_moyen_secondes": m.temps_moyen_secondes} for m in resultats.temps],
    )
    exporter_csv(dossier / "taux_succes_transposition.csv", [{"taux_succes": resultats.taux_succes_tt}])
    exporter_csv(
        dossier / "force_par_profondeur.csv",
        [
            {
                "profondeur_forte": m.profondeur_forte,
                "profondeur_faible": m.profondeur_faible,
                "victoires_fort": m.victoires_fort,
                "victoires_faible": m.victoires_faible,
                "egalites": m.egalites,
            }
            for m in resultats.force
        ],
    )
