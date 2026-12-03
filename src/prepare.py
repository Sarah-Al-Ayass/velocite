"""Prépare les données : encodage, découpage entraînement / test (graine fixée)."""
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from predict import CIBLE, encoder

RACINE = Path(__file__).resolve().parent.parent
params = yaml.safe_load((RACINE / "params.yaml").read_text(encoding="utf-8"))["prepare"]

df = encoder(pd.read_csv(RACINE / "data" / "raw" / "releves.csv"))

train, test = train_test_split(df, test_size=params["test_size"],
                               random_state=params["seed"], stratify=df[CIBLE])

sortie = RACINE / "data" / "processed"
sortie.mkdir(parents=True, exist_ok=True)
train.to_csv(sortie / "train.csv", index=False)
test.to_csv(sortie / "test.csv", index=False)
print("train :", train.shape, "test :", test.shape)
