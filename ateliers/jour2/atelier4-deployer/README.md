# Atelier 4 · Déployer le modèle et le tester

Le ResNet18 des 37 races est entraîné et évalué : il tient dans un fichier, `races37_resnet18.pt`.
Pour qu'une application s'en serve, vous allez le servir derrière une API, la tester, puis brancher une application web dessus.

Tout se passe sur votre machine, avec uv.

## Le matériel

| Fichier | Rôle |
|---|---|
| `api/api.py` | L'API : charge le modèle et répond sur la route `/predire`. Contient les questions 1 à 3 |
| `api/races37_resnet18.pt` | Le modèle : les poids du ResNet18 et la liste des 37 races |
| `api/photos/Bombay_104.jpg` | Une photo du jeu de test : un chat Bombay |
| `api/photos/pas-une-image.txt` | Un fichier texte, pour tester une erreur |
| `app/app.py` | L'application web : une page qui envoie une photo à votre API. Contient la question 4 |
| `app/templates/index.html` | La page affichée dans le navigateur |
| `verifier.py` | Vérifie vos réponses aux questions et aux observations |
| `mesurer.py` | Envoie vingt fois la même photo à l'API et affiche les temps de réponse |

`api` et `app` ont chacun leur environnement : l'application ne contient pas le modèle, elle connaît seulement l'adresse de l'API.

Chaque question porte sur une ligne qui contient `___`. Les trois propositions sont écrites en commentaire juste au-dessus : remplacez `___` par l'une d'elles, recopiée telle quelle.

Vous utiliserez trois terminaux :

- le terminal de l'API ;
- le terminal de l'application ;
- un terminal pour les vérifications, ouvert dans le dossier de l'atelier.

## Partie A · Préparer

1. Ouvrez un terminal dans le dossier du dépôt cloné, puis allez dans le dossier de l'atelier :

   ```bash
   cd ateliers/jour2/atelier4-deployer
   uv --version
   ```

   Si `uv --version` ne répond pas, installez uv : https://docs.astral.sh/uv/getting-started/installation/

2. Installez l'environnement de l'API, puis celui de l'application :

   ```bash
   cd api
   uv sync
   cd ../app
   uv sync
   cd ..
   ```

   L'environnement de l'API contient PyTorch, qui pèse plusieurs centaines de Mo : attendez quelques minutes.

## Partie B · Compléter et démarrer l'API

1. Ouvrez `api/api.py` et lisez-le de haut en bas : le chargement du modèle, la préparation de la photo, la route.
2. Répondez aux trois questions :
   - **Question 1 :** la méthode de la route ;
   - **Question 2 :** le modèle qui répond à chaque requête ;
   - **Question 3 :** le mode du réseau.
3. Dans le terminal de l'API, démarrez-la :

   ```bash
   cd api
   uv run uvicorn api:app --port 8000
   ```

   Attendez les lignes `Modèle chargé : 37 races` et `Uvicorn running on http://127.0.0.1:8000`.
4. Dans le terminal des vérifications, dans le dossier de l'atelier :

   ```bash
   uv run verifier.py api
   ```

   Le vérificateur explique chacun de vos choix, puis envoie `Bombay_104.jpg` à votre API et affiche sa réponse.
5. Si un choix ne convient pas, changez-le dans `api/api.py`. Arrêtez l'API (Ctrl+C dans son terminal), relancez-la, puis vérifiez à nouveau. L'API ne relit pas le fichier tant qu'elle tourne.
6. Ouvrez http://localhost:8000/docs dans le navigateur. Dépliez `POST /predire`, cliquez sur **Try it out**, choisissez `api/photos/Bombay_104.jpg`, puis cliquez sur **Execute**. La réponse s'affiche sous **Response body**.

Si le port 8000 est déjà pris (message `address already in use`), démarrez l'API avec `--port 8001`. Ajoutez alors le port aux commandes : `uv run verifier.py api 8001`, `uv run mesurer.py api/photos/Bombay_104.jpg 8001`. À la question 4, écrivez 8001 à la place de 8000.

## Partie C · Tester l'API

1. **Des photos nouvelles.** Cherchez sur internet deux ou trois photos de chats ou de chiens, et enregistrez-les dans le dossier de l'atelier. Envoyez-les depuis la page `/docs`, et lisez la race et la probabilité.

2. **Le temps de réponse.** Dans le terminal des vérifications :

   ```bash
   uv run mesurer.py
   ```

   **Observation 1.** Les vingt temps sont proches les uns des autres ; seule la première requête est parfois un peu plus lente. Qu'est-ce qui l'explique ?

   - A. Le modèle est déjà en mémoire : chaque requête prépare la photo et fait le même calcul.
   - B. L'API garde la réponse de la première requête et la renvoie sans calculer, puisque la photo est la même.
   - C. Le navigateur garde la réponse en mémoire.

   ```bash
   uv run verifier.py observation 1 A      # remplacez A par votre réponse
   ```

3. **Un fichier qui n'est pas une image.** Depuis la page `/docs`, envoyez `api/photos/pas-une-image.txt`. Lisez le code de la réponse et son message.

   **Observation 2.** L'API répond 400, avec le message « Le fichier envoyé n'est pas une image ». Qui s'aperçoit que ce n'est pas une image ?

   - A. FastAPI, qui vérifie le fichier avant d'appeler la route.
   - B. Pillow, en ouvrant le fichier : la route attrape son erreur et répond 400.
   - C. Pillow transforme le texte en une image vide, et le modèle la refuse.

   ```bash
   uv run verifier.py observation 2 A      # remplacez A par votre réponse
   ```

## Partie D · Brancher l'application web

1. Ouvrez `app/app.py` et répondez à la **question 4 :** l'adresse de votre API.
2. Dans le terminal de l'application, démarrez-la ; l'API doit continuer de tourner dans son propre terminal :

   ```bash
   cd app
   uv run app.py
   ```

   Le message `WARNING: This is a development server` est normal : Flask rappelle que ce serveur sert à développer, pas à mettre en service.
3. Dans le terminal des vérifications :

   ```bash
   uv run verifier.py app
   ```

   Si votre choix ne convient pas, changez-le, arrêtez l'application (Ctrl+C), relancez-la, puis vérifiez à nouveau.
4. Ouvrez http://localhost:5001 dans le navigateur. Choisissez l'une de vos photos prises sur internet, puis cliquez sur **Envoyer à l'API**.

   **Observation 3.** Que répond l'API sur votre photo ?

   - A. La bonne race, avec une probabilité élevée.
   - B. Une mauvaise race, avec une probabilité basse.
   - C. Une mauvaise race, avec une probabilité élevée.

   ```bash
   uv run verifier.py observation 3 A      # remplacez A par votre réponse
   ```

   Il n'y a pas de réponse unique : le vérificateur commente votre cas. Essayez plusieurs photos.

   Les 37 races du jeu :
   - **12 races de chats :** Abyssinian, Bengal, Birman, Bombay, British Shorthair, Egyptian Mau, Maine Coon, Persian, Ragdoll, Russian Blue, Siamese, Sphynx.
   - **25 races de chiens :** American Bulldog, American Pit Bull Terrier, Basset Hound, Beagle, Boxer, Chihuahua, English Cocker Spaniel, English Setter, German Shorthaired, Great Pyrenees, Havanese, Japanese Chin, Keeshond, Leonberger, Miniature Pinscher, Newfoundland, Pomeranian, Pug, Saint Bernard, Samoyed, Scottish Terrier, Shiba Inu, Staffordshire Bull Terrier, Wheaten Terrier, Yorkshire Terrier.

## Partie E · Préparer demain

Demain, vous ferez évoluer l'application web. Vérifiez qu'elle redémarre :

1. Arrêtez l'application, puis l'API : Ctrl+C dans chacun des deux terminaux.
2. Relancez l'API, puis l'application :

   ```bash
   cd api
   uv run uvicorn api:app --port 8000
   ```

   ```bash
   cd app
   uv run app.py
   ```

3. Rechargez http://localhost:5001 et envoyez une photo.

Ces deux commandes sont votre point de départ de demain.

## Crédit

`Bombay_104.jpg` vient du jeu Oxford-IIIT Pet (Parkhi et al., 2012), diffusé sous licence Creative Commons Attribution-ShareAlike 4.0. Les droits sur l'image restent à son auteur d'origine.
