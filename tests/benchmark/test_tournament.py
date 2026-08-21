"""Tests du tournoi automatisé et des mesures de performance (petits paramètres, rapides)."""

import csv
import random
from pathlib import Path

from awale.ai.greedy_player import GreedyPlayer
from awale.ai.random_player import RandomPlayer
from awale.benchmark.tournament import (
    MesureElagage,
    MesureForce,
    MesureTemps,
    ResultatsBenchmark,
    StatistiquesDuel,
    efficacite_elagage,
    executer_suite_de_benchmarks,
    exporter_csv,
    exporter_resultats,
    force_par_profondeur,
    jouer_partie,
    matrice_victoires,
    position_aleatoire_non_terminee,
    taux_succes_transposition,
    temps_reflexion_moyen,
)


def test_position_aleatoire_non_terminee_est_jouable() -> None:
    partie = position_aleatoire_non_terminee(random.Random(1))
    assert not partie.est_terminee
    assert len(partie.coups_legaux()) > 0


def test_resultat_partie_vainqueur_est_none_en_cas_d_egalite() -> None:
    from awale.benchmark.tournament import ResultatPartie

    assert ResultatPartie(score_sud=24, score_nord=24, nombre_coups=100).vainqueur is None


def test_exporter_csv_ne_cree_pas_d_entete_si_aucune_ligne(tmp_path: Path) -> None:
    chemin = tmp_path / "vide.csv"
    exporter_csv(chemin, [])
    assert chemin.read_text(encoding="utf-8") == ""


def test_jouer_partie_retourne_un_resultat_coherent() -> None:
    resultat = jouer_partie(RandomPlayer(generateur=random.Random(1)), RandomPlayer(generateur=random.Random(2)))
    assert resultat.nombre_coups > 0
    assert resultat.score_sud + resultat.score_nord <= 48
    if resultat.score_sud > resultat.score_nord:
        assert resultat.vainqueur == "sud"
    elif resultat.score_nord > resultat.score_sud:
        assert resultat.vainqueur == "nord"
    else:
        assert resultat.vainqueur is None


def test_matrice_victoires_totalise_le_bon_nombre_de_parties() -> None:
    fabriques = {
        "aleatoire": lambda: RandomPlayer(generateur=random.Random(random.randint(0, 10_000))),
        "glouton": lambda: GreedyPlayer(),
    }
    matrice = matrice_victoires(fabriques, nombre_parties=4)
    assert set(matrice.keys()) == {("aleatoire", "glouton")}
    bilan = matrice[("aleatoire", "glouton")]
    assert bilan.victoires_a + bilan.victoires_b + bilan.egalites == 4


def test_matrice_victoires_avec_trois_joueurs_couvre_tous_les_duels() -> None:
    fabriques = {
        "a": lambda: RandomPlayer(),
        "b": lambda: RandomPlayer(),
        "c": lambda: RandomPlayer(),
    }
    matrice = matrice_victoires(fabriques, nombre_parties=2)
    assert set(matrice.keys()) == {("a", "b"), ("a", "c"), ("b", "c")}


def test_efficacite_elagage_alpha_beta_explore_au_plus_autant_de_noeuds() -> None:
    mesures = efficacite_elagage([2, 3])
    assert [m.profondeur for m in mesures] == [2, 3]
    for mesure in mesures:
        assert mesure.noeuds_alpha_beta <= mesure.noeuds_minimax


def test_temps_reflexion_moyen_est_positif_ou_nul() -> None:
    mesures = temps_reflexion_moyen([1], nombre_coups=2)
    assert len(mesures) == 1
    assert mesures[0].temps_moyen_secondes >= 0.0


def test_taux_succes_transposition_est_une_proportion_valide() -> None:
    taux = taux_succes_transposition(profondeur=2, nombre_positions=3)
    assert 0.0 <= taux <= 1.0


def test_force_par_profondeur_totalise_le_bon_nombre_de_parties() -> None:
    mesures = force_par_profondeur([(2, 1)], nombre_parties=4)
    assert len(mesures) == 1
    mesure = mesures[0]
    assert mesure.victoires_fort + mesure.victoires_faible + mesure.egalites == 4


def test_exporter_csv_ecrit_l_entete_et_les_lignes(tmp_path: Path) -> None:
    chemin = tmp_path / "resultats.csv"
    exporter_csv(chemin, [{"x": 1, "y": "a"}, {"x": 2, "y": "b"}])

    with chemin.open(encoding="utf-8") as fichier:
        lignes = list(csv.DictReader(fichier))

    assert lignes == [{"x": "1", "y": "a"}, {"x": "2", "y": "b"}]


def test_exporter_resultats_cree_les_cinq_fichiers_csv(tmp_path: Path) -> None:
    resultats = ResultatsBenchmark(
        matrice={("a", "b"): StatistiquesDuel(victoires_a=1, victoires_b=0, egalites=0)},
        elagage=[MesureElagage(profondeur=1, noeuds_minimax=1, noeuds_alpha_beta=1)],
        temps=[MesureTemps(profondeur=1, temps_moyen_secondes=0.01)],
        taux_succes_tt=0.5,
        force=[
            MesureForce(profondeur_forte=2, profondeur_faible=1, victoires_fort=1, victoires_faible=0, egalites=0)
        ],
    )
    exporter_resultats(resultats, tmp_path)

    fichiers_attendus = {
        "matrice_victoires.csv",
        "efficacite_elagage.csv",
        "temps_reflexion.csv",
        "taux_succes_transposition.csv",
        "force_par_profondeur.csv",
    }
    assert fichiers_attendus <= {chemin.name for chemin in tmp_path.iterdir()}


def test_executer_suite_de_benchmarks_bout_en_bout_avec_petits_parametres() -> None:
    resultats = executer_suite_de_benchmarks(
        nombre_parties=2,
        profondeurs_elagage=(1, 2),
        profondeurs_temps=(1,),
        nombre_coups_temps=2,
        nombre_positions_tt=2,
        paires_force=((2, 1),),
    )
    assert len(resultats.matrice) == 3  # C(3, 2) duels entre aléatoire/glouton/minimax
    assert len(resultats.elagage) == 2
    assert len(resultats.temps) == 1
    assert 0.0 <= resultats.taux_succes_tt <= 1.0
    assert len(resultats.force) == 1
