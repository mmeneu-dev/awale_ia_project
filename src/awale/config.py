"""Configuration centralisée du projet, chargée depuis `config.yaml`.

Centraliser ces réglages ici (plutôt que de les éparpiller en constantes dans
la CLI, l'IA et le logging) permet de changer le comportement de l'application
(niveau de log, difficulté des IA, limite de coups) sans toucher au code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

RACINE_PROJET = Path(__file__).resolve().parents[2]
CHEMIN_CONFIG_PAR_DEFAUT = RACINE_PROJET / "config.yaml"


@dataclass(frozen=True, slots=True)
class ParametresDifficulte:
    """Réglages de `MinimaxPlayer` associés à un niveau de difficulté CLI."""

    profondeur_max: int
    temps_max_secondes: float


def _difficultes_par_defaut() -> dict[str, ParametresDifficulte]:
    return {
        "easy": ParametresDifficulte(2, 1.0),
        "medium": ParametresDifficulte(4, 2.0),
        "hard": ParametresDifficulte(6, 3.0),
        "expert": ParametresDifficulte(9, 5.0),
    }


@dataclass(frozen=True, slots=True)
class Configuration:
    """Réglages de l'application, avec des valeurs par défaut raisonnables
    utilisées dès qu'une clé est absente du fichier YAML (ou que le fichier
    lui-même est absent)."""

    niveau_log: str = "INFO"
    fichier_log: Path = RACINE_PROJET / "logs" / "awale.log"
    limite_coups: int = 200
    chemin_ponderations: Path = RACINE_PROJET / "data" / "ponderations_evaluation.yaml"
    difficultes: dict[str, ParametresDifficulte] = field(default_factory=_difficultes_par_defaut)

    @staticmethod
    def depuis_yaml(chemin: Path = CHEMIN_CONFIG_PAR_DEFAUT) -> "Configuration":
        """Charge la configuration depuis `chemin`, avec repli sur les valeurs
        par défaut pour toute clé (ou tout le fichier) absente."""
        defaut = Configuration()
        if not chemin.exists():
            return defaut
        donnees = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}

        logging_cfg = donnees.get("logging", {})
        partie_cfg = donnees.get("partie", {})
        evaluation_cfg = donnees.get("evaluation", {})

        difficultes = dict(defaut.difficultes)
        for nom, valeurs in donnees.get("difficultes", {}).items():
            difficultes[nom] = ParametresDifficulte(**valeurs)

        racine = chemin.parent
        return Configuration(
            niveau_log=logging_cfg.get("niveau", defaut.niveau_log),
            fichier_log=_resoudre(logging_cfg.get("fichier"), racine, defaut.fichier_log),
            limite_coups=partie_cfg.get("limite_coups", defaut.limite_coups),
            chemin_ponderations=_resoudre(evaluation_cfg.get("ponderations"), racine, defaut.chemin_ponderations),
            difficultes=difficultes,
        )


def _resoudre(valeur: str | None, racine: Path, defaut: Path) -> Path:
    if valeur is None:
        return defaut
    chemin = Path(valeur)
    return chemin if chemin.is_absolute() else racine / chemin
