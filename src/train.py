"""Entraîne le modèle « station vide dans l'heure » (tous les réglages viennent de params.yaml)."""
import pickle
from pathlib import Path

import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier

RACINE = Path(__file__).resolve().parent.parent
params = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["train"]

train = pd.read_csv(RACINE / "data" / "processed" / "train.csv")
X = train.drop(columns=["vide_dans_1h"])
y = train["vide_dans_1h"]

model = RandomForestClassifier(n_estimators=params["n_estimators"],
                               max_depth=params["max_depth"],
                               random_state=params["seed"],
                               class_weight="balanced", n_jobs=-1)
model.fit(X, y)

(RACINE / "models").mkdir(exist_ok=True)
with open(RACINE / "models" / "model.pkl", "wb") as f:
    pickle.dump(model, f)
print("Modèle enregistré dans models/model.pkl")
