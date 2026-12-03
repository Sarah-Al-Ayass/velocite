"""Tests de l'API : réponses valides, et refus (422) des entrées absurdes.

À lancer après ./run.sh : l'API charge models/model.pkl à son démarrage.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import VERSION, app

# Un relevé valide : sortie de concert, mardi soir de pluie, 3 vélos restants.
RELEVE = {"heure": 22, "jour_semaine": "mardi", "vacances_scolaires": 0, "jour_ferie": 0,
          "meteo": "pluie", "temperature": 9.5, "velos_dispo": 3,
          "evenement_arena": "concert"}


@pytest.fixture(scope="module")
def api():
    """Un faux client HTTP qui appelle l'API sans lancer uvicorn."""
    return TestClient(app)


def test_health_donne_la_version(api):
    reponse = api.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok", "version": VERSION}


def test_predict(api):
    reponse = api.post("/predict", json=RELEVE)
    assert reponse.status_code == 200
    corps = reponse.json()
    assert 0 <= corps["risque"] <= 1
    assert isinstance(corps["vide_dans_1h"], bool)
    assert corps["version"] == VERSION


def test_refuse_une_meteo_inconnue(api):
    reponse = api.post("/predict", json=RELEVE | {"meteo": "neige"})
    assert reponse.status_code == 422          # et non plus 500
    assert reponse.json()["detail"][0]["loc"] == ["body", "meteo"]


@pytest.mark.parametrize("champ, valeur", [
    ("heure", 25),                    # l'heure va de 0 à 23
    ("heure", -1),
    ("jour_semaine", "funday"),       # faisait planter l'API (500)
    ("vacances_scolaires", 2),
    ("jour_ferie", -1),
    ("temperature", 500),
    ("velos_dispo", -5),              # pas de vélos négatifs
    ("velos_dispo", 36),              # la station a 35 bornes
    ("evenement_arena", "match"),
    ("heure", "abc"),                 # mauvais type
])
def test_refuse_une_valeur_hors_domaine(api, champ, valeur):
    assert api.post("/predict", json=RELEVE | {champ: valeur}).status_code == 422


def test_refuse_un_champ_inconnu(api):
    assert api.post("/predict", json=RELEVE | {"age": 40}).status_code == 422


def test_refuse_un_champ_manquant(api):
    incomplet = {k: v for k, v in RELEVE.items() if k != "velos_dispo"}
    assert api.post("/predict", json=incomplet).status_code == 422


def test_accepte_les_bornes(api):
    bornes = RELEVE | {"heure": 0, "velos_dispo": 0}
    assert api.post("/predict", json=bornes).status_code == 200
