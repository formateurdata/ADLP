# Atelier 6 · Planifier, vérifier, revenir

Vous reprenez l'application web de l'atelier 4. Quand on lui envoie un fichier qui n'est pas une image, elle affiche un message technique :

> L'API a répondu 400 (Le fichier envoyé n'est pas une image) à l'adresse « http://localhost:8001/predire ».

Vous allez le faire remplacer par un message clair, mais sans tester vous-même à chaque tour : vous donnez à Claude la demande et le moyen de vérifier son travail. Il planifie, modifie, vérifie, corrige, puis vous rend la main. Enfin, vous annulez la modification.
Vous n'écrivez pas de code : vous demandez, vous lisez, vous acceptez ou vous refusez.

## Le matériel

Le dossier `application-web`, à la racine du dépôt, contient l'application de l'atelier 4, terminée. Elle affiche aussi l'espèce : chat ou chien.

| Dossier | Rôle |
|---|---|
| `application-web/api/` | L'API et son modèle : elle reçoit une photo et renvoie l'espèce, la race et la probabilité |
| `application-web/api/photos/` | Une photo de chat, et un fichier qui n'est pas une image |
| `application-web/app/` | L'application web : la page qui envoie la photo à l'API et affiche sa réponse |

Vous ouvrirez Claude Code dans `application-web`, pas à la racine du dépôt : il travaillera sur l'application, pas sur toute la formation. C'est aussi le projet de l'atelier 7.

Vous utiliserez trois terminaux, tous ouverts dans le dossier du dépôt cloné :

- le terminal du dépôt, qui reste dans ce dossier ;
- le terminal de l'API ;
- le terminal de l'application.

Claude Code, lui, s'ouvre dans l'application Claude (onglet **Code**) ou dans VS Code, avec l'extension Claude Code. Choisissez l'un des deux, et gardez-le pour l'atelier 7.

## Partie A · Préparer le projet

1. **Le projet.** Arrêtez l'API et l'application de l'atelier 4 si elles tournent encore (Ctrl+C dans leurs terminaux). Dans le terminal du dépôt, vérifiez que le dossier est là :

   ```bash
   ls application-web
   ```

   Attendu : les deux dossiers `api` et `app`.

2. **L'API.** Dans le terminal de l'API :

   ```bash
   cd application-web/api
   uv sync
   uv run uvicorn api:app --port 8001
   ```

   Attendez `Uvicorn running on http://127.0.0.1:8001`.

3. **L'application.** Dans le terminal de l'application :

   ```bash
   cd application-web/app
   uv sync
   uv run flask --app app run --debug --port 5001
   ```

   Ouvrez http://localhost:5001 et envoyez le fichier `application-web/api/photos/pas-une-image.txt` : le message technique s'affiche.
   Le message `Debugger is active!` dans le terminal est normal : avec `--debug`, l'application se recharge seule quand un fichier change. Vous n'aurez pas à la relancer.

4. **Claude Code.** Ouvrez-le sur le dossier `application-web`, pas sur le dépôt entier :

   - **Application Claude** : onglet **Code**, puis **+ New**. Sous la zone de saisie, choisissez l'environnement local et le dossier `application-web`. Laissez **Worktree** désactivé : sinon, Claude travaillerait sur une copie du projet, et pas sur l'application qui tourne.
   - **VS Code** : **Fichier > Ouvrir le dossier**, choisissez `application-web`, puis cliquez sur **Claude Code** dans la barre d'état, en bas de la fenêtre.

   Si Claude Code vous demande si vous faites confiance à ce dossier, acceptez : c'est votre projet.

## Partie B · Planifier, avec un critère

1. Sous la zone de saisie, cliquez sur le nom du mode et choisissez **Plan**.

2. Voici la demande :

   > Quand l'API refuse le fichier parce que ce n'est pas une image, affiche seulement : « Ce fichier ne semble pas être une photo. Choisissez une image JPEG ou PNG. » Les autres erreurs ne changent pas. L'application tourne déjà sur le port 5001 et se recharge seule : ne la relance pas.

   Il lui manque une dernière phrase : la façon dont Claude vérifiera son travail. Laquelle choisissez-vous ?

   - **A.** « Vérifie que ça marche. »
   - **B.** « Relis ton code attentivement avant de me rendre la main. »
   - **C.** « Pour vérifier : envoie avec curl api/photos/pas-une-image.txt au formulaire de http://localhost:5001, la page doit contenir le nouveau message et plus le code 400 ; envoie aussi api/photos/Bombay_104.jpg, la page doit toujours afficher une race. Corrige jusqu'à ce que ces deux vérifications passent. »

   Tapez la demande, suivie de la phrase choisie, puis Entrée.

3. Lisez le plan, sans l'accepter encore :
   - quel fichier Claude veut-il modifier ?
   - touche-t-il au dossier `api/` ?
   - le plan se termine-t-il par vos vérifications ?

   S'il manque quelque chose, dites-le à Claude, et relisez le plan corrigé.

## Partie C · Laisser Claude vérifier

1. Acceptez le plan, en choisissant d'approuver les modifications une par une. Claude modifie le code, puis enchaîne sur les vérifications. Il vous demande l'accord avant chaque modification et chaque commande : lisez chaque demande avant d'accepter.

2. Observez, sans intervenir :
   - quelles commandes Claude lance-t-il pour vérifier ?
   - une vérification a-t-elle échoué ? Si oui, qu'a-t-il fait ensuite ?
   - à quel moment vous rend-il la main ?

3. Vérifiez vous-même, dans le navigateur : envoyez `pas-une-image.txt`, puis une photo du dossier `api/photos/`.

## Partie D · Revenir en arrière

1. Annulez la modification :

   - **VS Code** : survolez votre demande dans la conversation, cliquez sur la flèche courbe, puis choisissez **Fork session and rewind code**. Les fichiers et la conversation reviennent juste avant cette demande.
   - **Application Claude** : l'annulation passe par Git. Dans le terminal du dépôt :

     ```bash
     git restore application-web/app
     ```

     Les fichiers reviennent à leur dernière version enregistrée.

2. Dans l'application Claude, ouvrez une nouvelle conversation (**+ New**) : l'ancienne parle encore d'une modification qui n'existe plus.
3. Envoyez de nouveau `pas-une-image.txt` dans le navigateur : le message technique est revenu.
4. Dans le terminal du dépôt, vérifiez avec Git qu'il ne reste aucune modification dans le code de l'application :

   ```bash
   git diff --stat -- application-web
   ```

   Attendu : rien ne s'affiche.

Laissez l'API et l'application tourner : l'atelier 7 repart de ce projet.
