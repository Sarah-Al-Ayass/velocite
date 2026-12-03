"""Encodage des relevés et prédiction du risque « station vide dans l'heure ».

Ce module est la SEULE définition de l'encodage : prepare.py (entraînement) et
l'API (production) l'utilisent tous les deux, pour qu'ils ne divergent jamais.

Usage : python src/predict.py data/raw/releves.csv
"""
import pickle
import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parent.parent
CIBLE = "vide_dans_1h"

METEO = {"soleil": 0, "nuageux": 1, "pluie": 2}
JOURS = {"lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4,
         "samedi": 5, "dimanche": 6}
EVENEMENT = {"aucun": 0, "concert": 1, "spectacle": 2}


def encoder(df):
    """Transforme les colonnes texte en nombres et retire les colonnes non utilisées."""
    X = df.drop(columns=["date_heure", "evenement_nom"], errors="ignore").copy()
    X["meteo"] = X["meteo"].map(METEO)
    X["jour_semaine"] = X["jour_semaine"].map(JOURS)
    X["evenement_arena"] = X["evenement_arena"].map(EVENEMENT)
    inconnues = X[["meteo", "jour_semaine", "evenement_arena"]].isna().any()
    if inconnues.any():
        raise ValueError(f"Modalité inconnue dans : {list(inconnues[inconnues].index)}")
    return X


def preparer(df, colonnes_modele):
    """Encode un DataFrame de relevés comme à l'entraînement, colonnes dans l'ordre du modèle."""
    return encoder(df.drop(columns=[CIBLE], errors="ignore"))[list(colonnes_modele)]


def charger_modele(chemin=RACINE / "models" / "model.pkl"):
    with open(chemin, "rb") as f:
        return pickle.load(f)


if __name__ == "__main__":
    model = charger_modele()
    df = pd.read_csv(sys.argv[1])
    X = preparer(df, model.feature_names_in_)
    df["risque"] = model.predict_proba(X)[:, 1].round(3)
    print(df[["date_heure", "evenement_nom", "velos_dispo", "risque"]]
          .sort_values("risque", ascending=False).head(10).to_string(index=False))
