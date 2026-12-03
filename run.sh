#!/usr/bin/env bash
# Chaîne complète VéloCité : s'arrête à la première erreur (set -e).
set -e
cd "$(dirname "$0")"

echo "== 1/5 Vérification des données (empreinte md5)"
python src/verifier_donnees.py
echo "== 2/5 Préparation"
python src/prepare.py
echo "== 3/5 Entraînement"
python src/train.py
echo "== 4/5 Évaluation"
python src/evaluate.py
echo "== 5/5 Porte de qualité"
python src/verifier_qualite.py
echo "== Chaîne terminée sans erreur"
