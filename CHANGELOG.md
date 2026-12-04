# Journal des versions de VéloCité

Format : une section par version, la plus récente en haut.
Numérotation `MAJEUR.MINEUR.CORRECTIF` :
- MAJEUR : l'API change de façon incompatible (champ renommé ou supprimé) ;
- MINEUR : nouveauté compatible (nouveau modèle, nouveau réglage, champ facultatif) ;
- CORRECTIF : correction sans changement visible pour les utilisateurs.

## 1.1.0 — arbres plus profonds

- Un seul réglage change dans `params.yaml` : `max_depth` passe de 8 à 12.
- Métriques sur le même jeu de test, avant → après :
  accuracy 0,7807 → 0,8141 ; F1 0,5874 → 0,6154 ; ROC AUC 0,8588 → 0,8526.
- La porte de qualité (ROC AUC ≥ 0,80, F1 ≥ 0,55) accepte la nouvelle version ; la CI reste verte.
- API inchangée (mêmes champs) : version MINEURE.
- Image Docker `velocite:1.1.0`.

## 1.0.0 — première version déployée

- Prototype corrigé : entraînement reproductible (graines lues dans `params.yaml`, versions
  épinglées, empreinte md5 des données), chaîne `run.sh`, porte de qualité, tests, CI, Docker.
- Modèle RandomForest (200 arbres, profondeur 8, graine 42) ;
  métriques sur le jeu de test : accuracy 0,7807, F1 0,5874, ROC AUC 0,8588.
- API : `GET /health` (avec la version), `POST /predict` avec validation des entrées
  (erreur 422 pour une météo, une heure ou un nombre de vélos impossibles).
- Image Docker `velocite:1.0.0`.
