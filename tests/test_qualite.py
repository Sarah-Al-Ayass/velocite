"""Tests de la porte de qualité : elle accepte le modèle actuel et refuse un modèle trop faible."""
import json
import subprocess
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
SCRIPT = RACINE / "src" / "verifier_qualite.py"


def test_le_modele_actuel_passe_les_seuils():
    seuils = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["seuils"]
    metriques = json.loads((RACINE / "metrics.json").read_text(encoding="utf-8"))
    assert metriques["roc_auc"] >= seuils["roc_auc_min"]
    assert metriques["f1"] >= seuils["f1_min"]


def test_la_porte_refuse_un_modele_trop_faible(tmp_path):
    # Copie du projet minimal dans un dossier temporaire, avec de mauvaises métriques
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "verifier_qualite.py").write_text(SCRIPT.read_text(encoding="utf-8"))
    (tmp_path / "params.yaml").write_text((RACINE / "params.yaml").read_text(encoding="utf-8"))
    (tmp_path / "metrics.json").write_text(json.dumps({"roc_auc": 0.70, "f1": 0.40}))
    resultat = subprocess.run([sys.executable, str(tmp_path / "src" / "verifier_qualite.py")],
                              check=False, capture_output=True, text=True)
    assert resultat.returncode == 1
    assert "INSUFFISANTE" in resultat.stdout
