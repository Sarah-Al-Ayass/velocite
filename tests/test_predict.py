"""Tests du code : l'encodage est le même à l'entraînement et en production."""
import pandas as pd
import pytest

from predict import encoder, preparer

RELEVE_CSV = {"date_heure": "2026-10-20 21:00", "heure": 21, "jour_semaine": "mardi",
              "vacances_scolaires": 1, "jour_ferie": 0, "meteo": "pluie",
              "temperature": 9.5, "velos_dispo": 3, "evenement_arena": "concert",
              "evenement_nom": "Bigflo & Oli"}
COLONNES = ["heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
            "temperature", "velos_dispo", "evenement_arena"]


def test_preparer_encode_meteo_jour_evenement():
    X = preparer(pd.DataFrame([RELEVE_CSV]), COLONNES)
    assert list(X.columns) == COLONNES
    assert X.loc[0, "meteo"] == 2
    assert X.loc[0, "jour_semaine"] == 1
    assert X.loc[0, "evenement_arena"] == 1


def test_preparer_retire_la_cible_et_les_colonnes_inutiles():
    X = preparer(pd.DataFrame([RELEVE_CSV | {"vide_dans_1h": 1}]), COLONNES)
    assert "vide_dans_1h" not in X.columns
    assert "evenement_nom" not in X.columns


def test_encoder_refuse_une_modalite_inconnue():
    with pytest.raises(ValueError, match="meteo"):
        encoder(pd.DataFrame([RELEVE_CSV | {"meteo": "neige"}]))
