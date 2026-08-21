# Déclaration d'usage de l'IA générative

Ce document liste, phase par phase, l'usage fait de l'IA générative (Claude Code) dans ce projet. Il est tenu à jour à chaque phase, pas seulement en fin de projet, conformément à l'exigence de transparence de l'énoncé.

## Phase 0 — Initialisation du projet

**Pourquoi l'IA a été utilisée :** génération de l'arborescence standard du projet (packaging Python `src/`, séparation `core/ai/ui/benchmark/persistence`), rédaction du `.gitignore` et du `pyproject.toml`.

**Prompt réel envoyé (résumé) :** cahier des charges complet du projet (règles de l'Awalé, contraintes pédagogiques, grille de notation, découpage en 8 phases avec un commit par phase), avec consigne explicite de proposer d'abord un plan d'exécution horodaté puis de n'implémenter que la phase 0.

**Ce qui a été modifié/validé après la réponse :** arborescence acceptée telle que proposée dans le cahier des charges (aucune modification de structure à ce stade) ; contenu du `pyproject.toml` (dépendances, entry point `awale`) et du `.gitignore` à relire.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % (fichiers de configuration et stubs de modules, aucune logique métier encore écrite).

## Phases suivantes

À compléter au fur et à mesure (phases 1 à 8), avec pour chacune : le pourquoi de l'usage de l'IA, des extraits de prompts réels, ce qui a été compris/modifié/validé, et une estimation du taux de code généré par IA par module.
