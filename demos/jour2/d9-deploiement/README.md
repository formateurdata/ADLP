# Démonstration D9 · Du fichier du modèle à l'API

## La situation

Le ResNet18 des 37 races est entraîné, et sa version en production est rangée dans ZenML, sous le nom `cat_dog_cnn`. On l'en sort dans un fichier PyTorch, `races37_resnet18.pt`.
Une application, par exemple une page web, veut lui demander « chat ou chien, et de quelle race ? ». Elle ne sait pas lire un fichier PyTorch ; elle sait envoyer une requête HTTP.

Une API fait le lien : elle charge le modèle une fois, reçoit une photo, répond par l'espèce, la race et une probabilité :

```json
{"espece":"chat","race":"Bombay","probabilite":0.995}
```

La probabilité est celle de la race. L'espèce est celle de la race prédite : un Bombay est un chat.
Le même modèle est servi de trois façons, PyTorch, ONNX et TorchServe, avec la même réponse.

## Ce qu'on va faire

1. Sortir le modèle de ZenML : un fichier avec les poids, la liste des races et l'espèce de chaque race
2. Lire l'API : le chargement, la préparation de la photo, la route `/predire`
3. Démarrer l'API avec uvicorn, puis ouvrir sa page `/docs`
4. L'interroger : une photo, vingt fois la même photo, puis un fichier qui n'est pas une image
5. Exporter le modèle en ONNX, puis servir le fichier exporté avec ONNX Runtime, sans PyTorch
6. Comparer avec le même modèle servi par TorchServe, un serveur de modèles

La démonstration se fait sur le poste du formateur.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `races37_resnet18.pt` | Le modèle : les poids du ResNet18, la liste des 37 races, l'espèce de chaque race et le numéro de la version |
| `api.py` | L'API FastAPI : charge le modèle, prépare la photo comme à l'entraînement, répond sur `/predire` |
| `Bombay_104.jpg` | Une photo du jeu de test : un chat Bombay |
| `cute-cat.jpg` | Une autre photo de chat : le modèle hésite sur la race |
| `pas-une-image.txt` | Un fichier texte, pour voir la réponse de l'API à un envoi qui n'est pas une image |
| `pyproject.toml` | Les dépendances : FastAPI, uvicorn, python-multipart (pour recevoir un fichier), PyTorch, torchvision, Pillow |
| `exporter_onnx.py` | Exporte le modèle au format ONNX : écrit `onnx/races37.onnx`, `onnx/races.json` et `onnx/especes.json` (étape 5) |
| `onnx/` | La même API, servie par ONNX Runtime, sans PyTorch (étape 5) |
| `torchserve/` | Le même modèle servi par TorchServe (étape 6) |

Dans `onnx/` :

| Fichier | Rôle |
|---|---|
| `api.py` | La même route que `../api.py` ; ONNX Runtime charge `races37.onnx`, Pillow et NumPy préparent la photo à la place de torchvision |
| `pyproject.toml` | Les dépendances : FastAPI, uvicorn, python-multipart, ONNX Runtime, NumPy, Pillow ; pas de PyTorch |

Dans `torchserve/` :

| Fichier | Rôle |
|---|---|
| `exporter.py` | Sépare le fichier du modèle en trois pièces : `poids.pt` (les poids), `index_to_name.json` (le nom de chaque race) et `especes.json` (l'espèce de chaque race) |
| `modele.py` | L'architecture : un ResNet18 à 37 sorties |
| `gestionnaire.py` | Le gestionnaire : la préparation de la photo, et la réponse, les mêmes que dans `api.py` |
| `config.properties` | Les réglages du serveur : ses trois ports, les métriques au format Prometheus |
| `pyproject.toml` | Les dépendances : TorchServe, son outil d'archivage, PyTorch, torchvision, Pillow |

## Les commandes, dans l'ordre

Depuis ce dossier.

### Étape 1 · Sortir le modèle de ZenML

Depuis le dossier `mlops/`, avec les variables d'environnement de son `README.md` :

```bash
uv run export.py                 # la version en production
uv run export.py --version 3     # ou une version précise
```

Le script remplace `races37_resnet18.pt` dans le dossier de cette démonstration. Après un nouvel export, refaire aussi les étapes 5 et 6 : le fichier ONNX et l'archive TorchServe contiennent chacun leur copie des poids.

### Étape 3 · Démarrer l'API

Le port 8000 est celui du service ZenML : l'API démarre sur le port 8001, les deux peuvent tourner en même temps.

```bash
uv run uvicorn api:app --port 8001
```

Puis ouvrir http://localhost:8001/docs dans le navigateur : la route `/predire`, *Try it out*, choisir une photo, *Execute*.

### Étape 4 · Interroger l'API

Dans un second terminal, depuis ce dossier :

```bash
# Une photo
curl -F "image=@Bombay_104.jpg" http://localhost:8001/predire

# Une photo où le modèle hésite : un chat, « Maine Coon » à 0,523
curl -F "image=@cute-cat.jpg" http://localhost:8001/predire

# Vingt fois la même photo : la durée de chaque requête, en secondes
for i in $(seq 20); do curl -s -o /dev/null -w '%{time_total}\n' -F "image=@Bombay_104.jpg" http://localhost:8001/predire; done

# Un fichier qui n'est pas une image : code 400 et le message
curl -i -F "image=@pas-une-image.txt" http://localhost:8001/predire
```

Sans le `try/except` : dans `api.py`, remplacer le bloc `try/except` par sa seule ligne utile, `espece, race, probabilite = classer(image.file)`, relancer uvicorn (Ctrl+C, puis la même commande) et renvoyer le fichier texte. La réponse devient une erreur 500, `Internal Server Error`, qui ne dit rien de la cause. Remettre le bloc ensuite.

Arrêter l'API avec Ctrl+C.

### Étape 5 · Exporter en ONNX, servir sans PyTorch

```bash
# L'export : les deux bibliothèques en plus ne servent qu'à lui
uv run --with onnx --with onnxscript exporter_onnx.py

# La même API, sur ONNX Runtime, sur le même port
cd onnx
uv run uvicorn api:app --port 8001
```

Dans le second terminal, les mêmes requêtes qu'à l'étape 4, depuis `onnx/` (les fichiers sont dans le dossier parent) :

```bash
cd onnx
curl -F "image=@../Bombay_104.jpg" http://localhost:8001/predire
curl -F "image=@../cute-cat.jpg" http://localhost:8001/predire
for i in $(seq 20); do curl -s -o /dev/null -w '%{time_total}\n' -F "image=@../Bombay_104.jpg" http://localhost:8001/predire; done
curl -i -F "image=@../pas-une-image.txt" http://localhost:8001/predire

# La place des deux environnements : avec PyTorch, puis sans
du -sh ../.venv .venv
```

Arrêter l'API avec Ctrl+C, puis revenir au dossier de la démonstration : `cd ..`.

Le fichier exporté est figé sur la forme de la photo d'exemple : une photo à la fois. Un lot de plusieurs photos est refusé ; pour en accepter, on le déclare au moment de l'export.

### Étape 6 · Le même modèle avec TorchServe

TorchServe a besoin de Java 17 ou plus (`java -version` ; Java 21 sur le poste du formateur). Le projet est archivé depuis août 2025 : il reste un bon exemple de serveur de modèles, sans évolution à attendre.

```bash
cd torchserve

# Les pièces de l'archive, puis l'archive elle-même : races37.mar
uv run exporter.py
mkdir -p archives
uv run torch-model-archiver --model-name races37 --version 1.0 \
    --model-file modele.py --serialized-file poids.pt \
    --handler gestionnaire.py --extra-files index_to_name.json,especes.json \
    --export-path archives --force

# Démarrer le serveur avec l'archive
uv run torchserve --start --ncs --model-store archives \
    --models races37=races37.mar --ts-config config.properties --disable-token-auth

# Le serveur répond-il ? (attendre quelques secondes après le démarrage)
curl http://localhost:8080/ping

# Prédire : la même réponse que l'API
curl -T ../Bombay_104.jpg http://localhost:8080/predictions/races37
curl -T ../cute-cat.jpg http://localhost:8080/predictions/races37

# Un fichier qui n'est pas une image : code 503, « Prediction failed »
curl -T ../pas-une-image.txt http://localhost:8080/predictions/races37

# Administrer : les modèles chargés, leurs réglages, leurs processus
curl http://localhost:8081/models/races37

# Mesurer : nombre de requêtes, temps de prédiction
curl http://localhost:8082/metrics

# Arrêter le serveur
uv run torchserve --stop
```

Ce que TorchServe ajoute par rapport à notre API : un port pour prédire (8080), un port pour administrer (8081, charger ou retirer un modèle, changer le nombre de processus), un port pour les métriques (8082). En échange : Java, une archive à construire, et un gestionnaire à écrire.

Trois réglages propres à ce poste, dans `config.properties` et `pyproject.toml` :

- `initial_worker_port=9100` : TorchServe fait tourner le modèle dans un processus qu'il joint par un port, 9000 par défaut. Ce port était pris sur le poste du formateur.
- `metrics_mode=prometheus` : sans lui, TorchServe 0.12 écrit ses métriques dans `logs/` et la page du port 8082 reste vide.
- `pyyaml` et `captum` : TorchServe 0.12 s'en sert sans les déclarer. Sans eux, le serveur démarre mais le modèle ne se charge pas, et la prédiction ne répond jamais. La cause se lit dans `logs/model_log.log`.

Le dossier `logs/` est créé au démarrage du serveur.

## Source de la photo

`Bombay_104.jpg` vient du jeu Oxford-IIIT Pet (Parkhi et al., 2012), diffusé sous licence Creative Commons Attribution-ShareAlike 4.0. Les droits sur l'image restent à son auteur d'origine.
