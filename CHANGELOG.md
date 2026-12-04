# Journal des versions de VéloCité

Format : une section par version, la plus récente en haut.
Numérotation `MAJEUR.MINEUR.CORRECTIF` :
- MAJEUR : l'API change de façon incompatible (champ renommé ou supprimé) ;
- MINEUR : nouveauté compatible (nouveau modèle, nouveau réglage, champ facultatif) ;
- CORRECTIF : correction sans changement visible pour les utilisateurs.

## 1.0.0 — première version déployée

- Prototype corrigé : entraînement reproductible (graines lues dans `params.yaml`, versions
  épinglées, empreinte md5 des données), chaîne `run.sh`, porte de qualité, tests, CI, Docker.
- Modèle RandomForest (200 arbres, profondeur 8, graine 42) ;
  métriques sur le jeu de test : accuracy 0,7807, F1 0,5874, ROC AUC 0,8588.
- API : `GET /health` (avec la version), `POST /predict` avec validation des entrées
  (erreur 422 pour une météo, une heure ou un nombre de vélos impossibles).
- Image Docker `velocite:1.0.0`.
