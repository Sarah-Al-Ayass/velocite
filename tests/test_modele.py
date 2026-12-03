"""Tests du modèle : du bon sens métier, pas une valeur exacte. À lancer après ./run.sh."""
import pandas as pd
import pytest

from predict import charger_modele, preparer

BASE = {"heure": 15, "jour_semaine": "mercredi", "vacances_scolaires": 0, "jour_ferie": 0,
        "meteo": "nuageux", "temperature": 12.0, "velos_dispo": 15, "evenement_arena": "aucun"}


@pytest.fixture(scope="module")
def modele():
    return charger_modele()


def risque(modele, releve):
    return modele.predict_proba(preparer(pd.DataFrame([releve]), modele.feature_names_in_))[0, 1]


def test_sortie_de_concert_plus_risquee_qu_une_nuit_calme(modele):
    sortie = BASE | {"heure": 22, "jour_semaine": "vendredi", "velos_dispo": 2,
                     "evenement_arena": "concert", "meteo": "soleil"}
    nuit = BASE | {"heure": 3, "velos_dispo": 30}
    assert risque(modele, sortie) > risque(modele, nuit)


def test_moins_de_velos_plus_de_risque(modele):
    assert risque(modele, BASE | {"velos_dispo": 1}) > risque(modele, BASE | {"velos_dispo": 34})
