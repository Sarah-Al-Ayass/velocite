"""Porte de qualité : refuse le modèle si une métrique est sous son seuil (params.yaml)."""
import json
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
seuils = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["seuils"]
metriques = json.loads((RACINE / "metrics.json").read_text(encoding="utf-8"))

echecs = [
    f"{nom} = {metriques[nom]} < {mini}"
    for nom, mini in (("roc_auc", seuils["roc_auc_min"]), ("f1", seuils["f1_min"]))
    if metriques[nom] < mini
]
if echecs:
    print("Qualité INSUFFISANTE : " + " ; ".join(echecs))
    sys.exit(1)
print(f"Qualité OK : roc_auc = {metriques['roc_auc']}, f1 = {metriques['f1']}")
