"""Tests des données : releves.csv respecte-t-il le contrat décrit dans le README ?"""
from pathlib import Path

import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def releves():
    return pd.read_csv(RACINE / "data" / "raw" / "releves.csv")


def test_colonnes_attendues(releves):
    assert list(releves.columns) == [
        "date_heure", "heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
        "temperature", "velos_dispo", "evenement_arena", "evenement_nom", "vide_dans_1h"]


def test_un_releve_par_heure_sans_trou(releves):
    dates = pd.to_datetime(releves["date_heure"])
    assert len(releves) == 1344
    assert dates.is_unique
    assert (dates.diff().dropna() == pd.Timedelta(hours=1)).all()


def test_aucune_valeur_manquante_hors_nom_evenement(releves):
    assert not releves.drop(columns=["evenement_nom"]).isna().any().any()


def test_modalites_connues(releves):
    assert set(releves["meteo"]) <= {"soleil", "nuageux", "pluie"}
    assert set(releves["jour_semaine"]) <= {"lundi", "mardi", "mercredi", "jeudi", "vendredi",
                                           "samedi", "dimanche"}
    assert set(releves["evenement_arena"]) <= {"aucun", "concert", "spectacle"}


def test_valeurs_dans_leurs_bornes(releves):
    assert releves["heure"].between(0, 23).all()
    assert releves["velos_dispo"].between(0, 35).all()
    assert releves["temperature"].between(-30, 50).all()
    for col in ["vacances_scolaires", "jour_ferie", "vide_dans_1h"]:
        assert set(releves[col]) <= {0, 1}


def test_un_nom_seulement_les_soirs_d_evenement(releves):
    sans = releves["evenement_arena"] == "aucun"
    assert releves.loc[sans, "evenement_nom"].isna().all()
    assert releves.loc[~sans, "evenement_nom"].notna().all()
