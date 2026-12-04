# VéloCité : la station de l'Accor Arena sera-t-elle vide dans l'heure ?

![CI](https://github.com/Sarah-Al-Ayass/velocite/actions/workflows/ci.yml/badge.svg?branch=main)

TP maison du cours MLOps (aivancity, PGE3), en binôme. Le prototype d'un data scientist,
qui « marchait sur son PC », devient un service **versionné, reproductible, testé, vérifié par
une CI, conteneurisé et étiqueté** (v1.0.0 puis v1.1.0).

## Le cas

VéloCité (équipe fictive) gère la station de vélos en libre-service devant l'**Accor Arena**
(Paris-Bercy, 12e). À la sortie d'un concert, des centaines de spectateurs cherchent un vélo en
même temps et la station se vide en quelques minutes ; le week-end, Bercy Village et le parc de
Bercy attirent aussi du monde. Le modèle prévoit **si la station sera vide dans l'heure**, pour y
envoyer un camion de vélos à l'avance.

**Données** (`data/raw/releves.csv`, 1344 relevés horaires du 1er octobre au 25 novembre 2026) :
les dates, les vacances de la Toussaint, les jours fériés, la programmation de l'Accor Arena et la
météo heure par heure (Open-Meteo, CC BY 4.0) sont réels ; le nombre de vélos et la cible
`vide_dans_1h` sont simulés (`src/generer_donnees.py`). La station est vide dans l'heure dans
19,9 % des relevés.

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` |
| `temperature` | température de l'heure, en °C |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Tout relancer depuis un poste neuf

Prérequis : Git, Python 3.12, Docker (ou GitHub Codespaces). Toutes les commandes se lancent
**depuis la racine du projet**. Sous Windows, utiliser **Git Bash**.

```bash
git clone https://github.com/Sarah-Al-Ayass/velocite.git velocite && cd velocite

# 1. Environnement (une seule fois)
python -m venv .venv
source .venv/bin/activate            # Windows (Git Bash) : source .venv/Scripts/activate
pip install -r requirements.txt

# 2. Toute la chaîne : données (md5) -> préparation -> entraînement -> évaluation -> porte de qualité
./run.sh                             # Windows sans droit d'exécution : bash run.sh

# 3. Tests (code, données, modèle, porte de qualité, API)
pytest -v

# 4. Le service avec Docker Compose
VERSION=$(cat VERSION) docker compose up -d --build
docker compose ps                    # STATUS doit passer à « healthy »
curl http://127.0.0.1:8000/health
docker compose down
```

Sans Docker, l'API se lance aussi avec `uvicorn app.main:app --port 8000`
(documentation interactive : http://127.0.0.1:8000/docs).

## Structure

```
data/raw/releves.csv        données (suivies dans Git)
data/raw/releves.csv.md5    empreinte : prouve que ce sont les bonnes données
data/raw/meteo_bercy.csv    vraie météo horaire à Bercy
params.yaml                 TOUS les réglages : graines, modèle, seuils de qualité, seuil de l'API
run.sh                      lance toute la chaîne, s'arrête à la première erreur (set -e)
src/verifier_donnees.py     contrôle md5 en Python (Linux, macOS, Windows, CI)
src/prepare.py              encodage + découpage -> data/processed/
src/train.py                entraînement -> models/model.pkl
src/evaluate.py             évaluation -> metrics.json (suivi dans Git)
src/verifier_qualite.py     porte de qualité (seuils de params.yaml)
src/predict.py              encodage commun (entraînement ET API) + prédiction sur un CSV
src/generer_donnees.py      recrée releves.csv à l'identique
app/main.py                 API FastAPI : /health (avec la version), /predict (entrées validées)
tests/                      29 tests pytest
Dockerfile, .dockerignore   image du service (python:3.12-slim, utilisateur non-root)
compose.yaml                service, port, redémarrage, healthcheck
VERSION, CHANGELOG.md       numéro de version et journal des versions
.github/workflows/          CI (ci.yml) et publication de l'image sur GHCR (publier.yml)
```

## Métriques et preuve de reproductibilité

Sur le jeu de test (269 relevés, 20 %, découpage stratifié avec la graine 42) :

| Version | Réglage | Accuracy | F1 | ROC AUC |
|---|---|---|---|---|
| 1.0.0 | `max_depth: 8` | 0,7807 | 0,5874 | 0,8588 |
| 1.1.0 | `max_depth: 12` | 0,8141 | 0,6154 | 0,8526 |

**Preuve qu'elles ne changent plus** : deux `./run.sh` de suite affichent exactement les mêmes
chiffres, et `git status` reste propre après `./run.sh` (le fichier suivi `metrics.json` n'a pas
changé). Le kit de départ donnait au contraire, sur trois exécutions identiques, une ROC AUC de
0,879, puis 0,852, puis 0,892.

```
$ ./run.sh
== 1/5 Vérification des données (empreinte md5)
releves.csv: OK
== 2/5 Préparation
train : (1075, 9) test : (269, 9)
== 3/5 Entraînement
Modèle enregistré dans models/model.pkl
== 4/5 Évaluation
{'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
== 5/5 Porte de qualité
Qualité OK : roc_auc = 0.8588, f1 = 0.5874
== Chaîne terminée sans erreur
```

### Pourquoi ces seuils de qualité (`params.yaml`)

- **Pas l'accuracy** : la station n'est vide que dans 19,9 % des relevés. Un modèle qui répond
  toujours « pas vide » obtiendrait déjà 0,80 d'accuracy sans jamais prévenir l'équipe.
- **ROC AUC ≥ 0,80** : le modèle doit classer nettement mieux qu'au hasard (0,5) les heures à
  risque devant les heures calmes. 0,80 laisse une marge sous le niveau actuel (0,86) pour les
  variations normales d'un réglage, mais refuse un modèle qui se dégrade nettement.
- **F1 ≥ 0,55** : le F1 mesure si le modèle **trouve vraiment** les stations qui vont se vider
  (rappel) sans déclencher trop de camions inutiles (précision). Le modèle « toujours pas vide »
  aurait un F1 de 0. 0,55 est sous le niveau actuel (0,59) mais exige qu'au moins une alerte sur
  deux environ soit utile.

Sous l'un de ces seuils, `verifier_qualite.py` sort avec le code 1 : `run.sh` s'arrête et la
CI passe au rouge.

## Défauts trouvés

| # | Défaut du prototype | Cause | Correction |
|---|---|---|---|
| 1 | Métriques différentes à chaque exécution (ROC AUC 0,879 / 0,852 / 0,892) | **Deux causes** : le découpage `train_test_split` et la forêt aléatoire n'avaient pas de graine ; la `seed` de `params.yaml` n'était jamais lue | `random_state=params["seed"]` dans `prepare.py` et `train.py` |
| 2 | Installation non reproductible : dans six mois, sur une autre machine, d'autres versions | `requirements.txt` sans aucune version ; version de Python non fixée | Versions épinglées avec `==`, fichier `.python-version` (3.12), image `python:3.12-slim` |
| 3 | Rien ne prouve que les données sont les bonnes | Aucune empreinte | `releves.csv.md5` vérifié par `src/verifier_donnees.py` (Python, donc aussi sur Mac et dans la CI) ; `.gitattributes` empêche Windows de modifier les fins de ligne du CSV |
| 4 | `"meteo": "neige"` ou un jour inconnu font planter l'API (**erreur 500**) | Aucune validation : l'encodage tombe sur une clé inconnue | Classe `Releve` avec `Literal` : **422** qui explique le champ en cause |
| 5 | `"heure": 25`, `-5` vélos, 500 °C ou un champ inconnu sont **acceptés** avec un risque crédible | Pydantic ne vérifiait que les types | `Field(ge, le)` sur chaque nombre (vélos 0 à 35, heure 0 à 23…) et `extra="forbid"` |
| 6 | Rien n'empêche de livrer un modèle moins bon sans s'en rendre compte | Aucune porte de qualité | Seuils dans `params.yaml`, `verifier_qualite.py`, étape 5 de `run.sh`, CI |
| 7 | Étapes lancées à la main, dans le bon ordre, sans garde-fou | Pas de script de chaîne | `run.sh` avec `set -e` |
| 8 | Les scripts plantent s'ils ne sont pas lancés depuis la racine | Chemins relatifs (`open("params.yaml")`, `sys.path.append("src")`) | Chemins calculés depuis `Path(__file__)` |
| 9 | Encodage copié deux fois (`prepare.py` et `predict.py`) : une modification d'un seul côté décalerait entraînement et production en silence | Code dupliqué | Une seule fonction `encoder()` dans `predict.py`, utilisée par les deux |
| 10 | Seuil de décision 0,5 codé en dur dans l'API | Dette de configuration | `api.seuil_decision` dans `params.yaml` |
| 11 | `/health` ne dit pas quelle version tourne | Pas de numéro de version | Fichier `VERSION`, lu par l'API et renvoyé par `/health` et `/predict` |
| 12 | Tests de l'API non écrits (2 tests « skipped ») ; aucun test des données ni du modèle | Squelette | 29 tests : code, données, modèle (« de sens »), porte de qualité, API (13 cas refusés) |

**Limite connue, non corrigée** : les relevés horaires sont découpés au hasard entre
entraînement et test ; deux heures voisines peuvent tomber de part et d'autre, ce qui rend le test
un peu optimiste. Un découpage dans le temps (entraîner sur octobre, tester sur novembre) serait
plus honnête. Nous l'avons laissé tel quel pour rester dans le périmètre du cours.

## Le service : Docker Compose

```
$ VERSION=$(cat VERSION) docker compose up -d --build
$ docker compose ps
NAME             IMAGE            COMMAND                  SERVICE   CREATED         STATUS                        PORTS
velocite-api-1   velocite:1.0.0   "uvicorn app.main:ap…"   api       2 minutes ago   Up About a minute (healthy)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
```

Une sortie de concert (mardi soir de pluie, 3 vélos restants) :

```
$ curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"risque":0.74,"vide_dans_1h":true,"version":"1.0.0"}
```

La même requête avec `"meteo": "neige"` est refusée :

```
$ curl -s -w "\nHTTP %{http_code}\n" -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"neige","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige","ctx":{"expected":"'soleil', 'nuageux' or 'pluie'"}}]}
HTTP 422
```

## Deux versions : v1.0.0 puis v1.1.0

La v1.1.0 change **un seul réglage** dans `params.yaml` : `max_depth` passe de 8 à 12 (des
arbres plus profonds, qui captent des combinaisons plus fines, comme « sortie de concert ET peu
de vélos »). La CI reste verte : la porte de qualité accepte la nouvelle version.

**La v1.1.0 est-elle meilleure ?** Oui pour l'usage métier : à seuil de décision égal, elle
trouve mieux les stations qui vont se vider (F1 0,615 contre 0,587, accuracy 0,814 contre 0,781),
avec une ROC AUC à peine plus basse (0,853 contre 0,859).
**La garderions-nous en service ?** Oui, en la surveillant : le jeu de test ne compte que 269
relevés, donc l'écart est réel mais modeste, et l'image 1.0.0 reste prête pour un retour arrière.

Passage d'une version à l'autre, prouvé par `/health` :

Les deux images existent :

```
$ docker images velocite
IMAGE             ID             DISK USAGE   CONTENT SIZE   EXTRA
velocite:1.0.0    7db059e55ad4   719MB        164MB
velocite:1.1.0    12dee31a133e   724MB        164MB
```

Lancement de la 1.1.0, puis retour arrière vers la 1.0.0 :

```
$ VERSION=$(cat VERSION) docker compose up -d --build     # sur main en 1.1.0
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.1.0"}

$ VERSION=1.0.0 docker compose up -d --no-build           # retour arrière
$ curl http://127.0.0.1:8000/health
{"status":"ok","version":"1.0.0"}
```

## Intégration continue

À chaque `push` et à chaque pull request, GitHub Actions (`.github/workflows/ci.yml`)
installe le projet sur une machine neuve, vérifie le style (ruff), lance `./run.sh` puis
`pytest`, construit l'image Docker et interroge `/health` dans le conteneur. Le badge en haut
de cette page montre l'état du dernier passage sur `main`.

Dernier passage vert sur `main` : voir l'onglet [Actions](https://github.com/Sarah-Al-Ayass/velocite/actions).

## Bonus

| Bonus | À quoi il sert |
|---|---|
| **ruff + pre-commit** (`.pre-commit-config.yaml`, étape « Lint » de la CI) | Vérifie le style et repère les erreurs courantes (imports inutiles, variables non utilisées) à chaque `git commit` et dans la CI, avant qu'elles n'arrivent sur `main`. Installation : `pip install pre-commit && pre-commit install`. |
| **Dependabot** (`.github/dependabot.yml`) | Surveille chaque semaine `requirements.txt` et les actions GitHub, et ouvre une pull request quand une version plus récente existe ; la CI dit alors si la mise à jour casse quelque chose. |
| **Image non-root** (`USER velocite` dans le Dockerfile) | Le service ne tourne pas en administrateur dans le conteneur : une faille de l'API donnerait moins de droits à un attaquant. Preuve : `docker compose exec api whoami` affiche `velocite` (sortie réelle : `velocite`). |
| **Publication sur GHCR** (`.github/workflows/publier.yml`) | À chaque étiquette `v*`, construit l'image et la publie sur GitHub Container Registry (onglet « Packages » du dépôt), avec le jeton automatique `GITHUB_TOKEN` : n'importe quel serveur peut alors récupérer exactement la version voulue. |

## Équipe

| Nom | Rôle | Compte GitHub |
|---|---|---|
| Sarah AL Ayass | Git, reproductibilité, tests et validation de l'API (étapes 1 à 4) | [Sarah-Al-Ayass](https://github.com/Sarah-Al-Ayass) |
| Aminata | CI, Docker, versions, README et bonus (étapes 5 à 8) | [aminatadll](https://github.com/aminatadll) |
