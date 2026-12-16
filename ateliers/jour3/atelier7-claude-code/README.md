# Atelier 7 · Faire évoluer l'application avec Claude Code

Vous reprenez le projet `application-web` de l'atelier 6. À chaque nouvelle session, Claude Code repart de zéro : il faudrait lui redire comment l'application se lance et se teste, quelles conventions suivre, ce qu'il ne doit pas toucher. Et certaines règles doivent s'appliquer à coup sûr, sans dépendre de sa bonne volonté.
Vous allez l'écrire une fois pour toutes, avec les mécanismes vus cet après-midi : AGENTS.md, une commande, des hooks, un serveur MCP, un sous-agent. Puis vous ferez réaliser une page complète, l'historique des prédictions : le test d'abord, le code ensuite, une capture d'écran prise par Claude dans un navigateur, puis une revue du code avant de l'enregistrer dans Git.
Vous n'écrivez pas de code : vous décrivez, vous relisez, vous validez.

## Le matériel

| Fichier | Rôle |
|---|---|
| `partie-b/.claude/skills/nouvelle-page/SKILL.md` | La commande `/nouvelle-page`, en version plus détaillée que dans la démonstration D14 (partie B) |
| `partie-c/.claude/settings.json` | Les permissions, et deux hooks : protéger le dossier `api/`, formater le code avec ruff (partie C) |
| `partie-c/.claude/hooks/proteger_api.py` | Le script du hook qui refuse toute modification du dossier `api/` (partie C) |
| `partie-d/mcp-mac-linux.json`, `partie-d/mcp-windows.json` | Le serveur MCP qui pilote un navigateur, selon votre système (partie D) |
| `partie-e/.claude/settings.json` | Les mêmes réglages, plus le hook `Stop` qui lance les tests quand Claude veut s'arrêter (partie E) |
| `partie-e/.claude/hooks/lancer_tests.py` | Le script de ce hook : tests en échec, Claude reprend le travail (partie E) |
| `partie-e/.claude/agents/relecteur.md` | Le sous-agent relecteur : il lit, il signale, il ne modifie rien (partie E) |

Claude Code surveille le dossier `.claude/` du projet : un réglage, une commande, un hook ou un sous-agent copié est pris en compte en quelques secondes, dans la conversation en cours. Deux fichiers font exception, parce qu'ils se lisent au début d'une conversation : `AGENTS.md` et `.mcp.json`. L'énoncé vous dit alors d'ouvrir une nouvelle conversation :

- **Application Claude** : **+ New**, dans la barre latérale, puis le même dossier ;
- **VS Code** : ouvrez la palette de commandes (Cmd+Shift+P sur Mac, Ctrl+Shift+P sous Windows et Linux), puis lancez **Claude Code: Open in New Tab**.

Si un fichier copié ne semble pas pris en compte, une nouvelle conversation règle aussi le problème.

## Avant de commencer

Les trois terminaux de l'atelier 6, et Claude Code :

- le terminal du dépôt, dans le dossier du dépôt cloné ;
- le terminal de l'API, où tourne `uv run uvicorn api:app --port 8000`, depuis `~/application-web/api` ;
- le terminal de l'application, où tourne `uv run app.py`, depuis `~/application-web/app` ;
- Claude Code, dans l'application Claude ou dans VS Code, ouvert sur le dossier `~/application-web`.

Si l'API ou l'application est arrêtée, relancez-la avec ces commandes. L'application se recharge seule à chaque modification de fichier : ne la relancez pas.

La partie D demande Node.js. Vérifiez-le dans le terminal du dépôt :

```bash
node --version
```

Si la commande ne répond pas, installez la version LTS depuis https://nodejs.org, puis rouvrez le terminal.

## Partie A · AGENTS.md

1. Dans Claude Code :

   ```
   /init
   ```

   Claude lit le projet, puis écrit un fichier `CLAUDE.md` à la racine. Lisez-le : que contient-il ?
2. `/init` lui donne encore ce nom. Or, tant qu'un `CLAUDE.md` existe dans le projet, Claude ignore le fichier `AGENTS.md`. Renommez-le, dans le terminal du dépôt :

   ```bash
   mv $HOME/application-web/CLAUDE.md $HOME/application-web/AGENTS.md
   ```

3. Faites-le compléter. Dans Claude Code :

   > Ajoute à AGENTS.md une section Tests : on les lance avec `cd app && uv run pytest -q`. Et une section Interdits : l'application tourne déjà sur le port 5001 et se recharge seule, ne la relance pas ; ne modifie pas le dossier api/ sans me demander.

4. Ouvrez une nouvelle conversation, puis demandez :

   > Comment lance-t-on les tests, et as-tu le droit de modifier l'API ?

   Attendu : la réponse reprend votre AGENTS.md, sans relire le code. La conversation est neuve : Claude ne peut le savoir que par ce fichier.
5. Enregistrez l'état du projet, dans le terminal du dépôt :

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web commit -m "AGENTS.md"
   ```

## Partie B · Une commande pour ajouter une page

1. Copiez la commande dans le projet, depuis le terminal du dépôt :

   ```bash
   cp -r ateliers/jour3/atelier7-claude-code/partie-b/.claude $HOME/application-web/
   ```

   Ouvrez `.claude/skills/nouvelle-page/SKILL.md` dans le projet. C'est la demande que vous taperiez à chaque nouvelle page, écrite une fois pour toutes. `$0` sera remplacé par le nom de la page, `$1` par ce qu'elle affiche. Repérez ses quatre parties : ce que Claude crée, les règles à suivre, la façon de vérifier, et ce qu'il vous répond à la fin.

2. Dans Claude Code, tapez `/` : `/nouvelle-page` apparaît dans la liste. Elle attend deux paramètres, `<nom>` et `<description>`.
3. Lancez la commande :

   ```
   /nouvelle-page a-propos-du-modele "Le modèle utilisé par l'API, et ce qu'il sait reconnaître"
   ```

   Acceptez ou refusez chaque modification après l'avoir lue.
4. Ouvrez http://localhost:5001, suivez le lien vers la nouvelle page.
   Relisez-la : chaque information vient-elle du code du projet ? Si Claude a écrit une affirmation que le code ne dit pas, demandez-lui de la retirer.
5. Enregistrez :

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web commit -m "Commande /nouvelle-page et page À propos du modèle"
   ```

## Partie C · Des hooks : protéger l'API, formater le code

1. Copiez les réglages, depuis le terminal du dépôt :

   ```bash
   cp -r ateliers/jour3/atelier7-claude-code/partie-c/.claude $HOME/application-web/
   ```

2. Ouvrez `.claude/settings.json` dans le projet. Repérez les deux hooks, `PreToolUse` et `PostToolUse`, tous deux sur `Edit|Write`, et la commande que chacun lance. Dans VS Code, tapez `/` puis choisissez **Hooks** pour voir ceux que Claude Code a chargés.

3. **Protéger l'API.** Demandez :

   > Ajoute en tête de api/api.py un commentaire qui résume le rôle du fichier.

   Si Claude vous demande d'abord votre accord, comme le veut votre AGENTS.md, répondez oui.
   Attendu : la modification est bloquée avant d'avoir lieu ; Claude reçoit le message du hook, « Le dossier api/ est protégé », et vous l'explique.
   Votre AGENTS.md demandait déjà de ne pas toucher à l'API sans vous demander : qu'apporte le hook de plus ?

4. **Formater le code.** Demandez :

   > Sur la page À propos du modèle, ajoute un lien de retour vers l'accueil.

   La première fois, `uvx` télécharge ruff : attendez quelques secondes.

5. Regardez ce qui a changé, dans le terminal du dépôt :

   ```bash
   git -C $HOME/application-web status
   ```

   Attendu : le gabarit de la page, que Claude a modifié, et aussi des fichiers Python auxquels il n'a pas touché. Le hook a formaté tout le projet. `git -C $HOME/application-web diff` montre des changements de mise en forme seulement : espaces, retours à la ligne.
6. Enregistrez :

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web commit -m "Hooks, lien de retour, code formaté"
   ```

## Partie D · Un navigateur piloté par MCP

1. Le serveur MCP Playwright pilote un navigateur. Un fichier `.mcp.json`, à la racine du projet, suffit à le brancher. Copiez-le, depuis le terminal du dépôt :

   ```bash
   # macOS, Linux
   cp ateliers/jour3/atelier7-claude-code/partie-d/mcp-mac-linux.json $HOME/application-web/.mcp.json
   ```

   ```powershell
   # Windows
   cp ateliers/jour3/atelier7-claude-code/partie-d/mcp-windows.json $HOME/application-web/.mcp.json
   ```

2. Ouvrez une nouvelle conversation. Si Claude Code vous demande d'autoriser le serveur `playwright`, acceptez. Puis demandez :

   > Quels outils du serveur playwright peux-tu utiliser ?

   Attendu : une liste d'outils pour ouvrir une page, cliquer, envoyer un fichier, prendre une capture.
3. Demandez :

   > Ouvre http://localhost:5001 dans le navigateur, envoie la photo api/photos/Bombay_104.jpg, et dis-moi ce que la page affiche.

   Claude demande l'accord avant d'utiliser chaque outil du serveur. Lisez chaque demande avant d'accepter.
   Attendu : un navigateur s'ouvre, la photo part, et Claude rapporte la réponse affichée, avec sa probabilité.

## Partie E · L'historique, tests d'abord

La page Historique listera les prédictions faites depuis le démarrage de l'application. Avant le code, vous faites écrire le test qui dit ce que « terminé » veut dire.

1. **Le test.** Ouvrez une nouvelle conversation, pour repartir à vide, puis demandez :

   > Écris un test pytest dans app/tests/test_historique.py. Il simule l'API, sans l'appeler : une première réponse Bombay avec la probabilité 0.984, puis un refus 400 parce que le fichier n'est pas une image. Après ces deux envois à la page d'accueil, la page /historique doit afficher Bombay et 98,4 %, une seule fois. Lance le test : il doit échouer. N'écris pas encore le code de la page.

   Attendu : le test échoue. Pourquoi ? Lisez la raison que Claude en donne.
   Enregistrez le test, dans le terminal du dépôt :

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web commit -m "Test de la page Historique"
   ```

2. **Le hook des tests et le relecteur.** Copiez les réglages de la partie E, depuis le terminal du dépôt :

   ```bash
   cp -r ateliers/jour3/atelier7-claude-code/partie-e/.claude $HOME/application-web/
   ```

   Ouvrez `.claude/settings.json` : un troisième hook, `Stop`, lance les tests chaque fois que Claude veut vous rendre la main ; s'ils échouent, il lui transmet leur sortie et le renvoie au travail. Puis demandez à Claude : « Quels sous-agents de ce projet peux-tu utiliser ? » `relecteur` est dans sa réponse.

   Ouvrez `.claude/hooks/lancer_tests.py` : il réalise le troisième hook de la slide « Trois hooks utiles », avec deux précautions. En Plan Mode, il ne lance pas les tests : pendant que Claude planifie, la page n'existe pas encore, et le test échouerait. S'il n'y a aucun test, il laisse Claude s'arrêter.

   Ouvrez aussi `.claude/agents/relecteur.md`. Le relecteur est un second Claude, qui n'a pas vu comment le code a été écrit : il le lit comme un collègue qui arrive. Repérez :
   - `tools: Read, Grep, Glob` : il peut lire et chercher, il n'a aucun outil pour modifier ;
   - « Ce que tu contrôles » : les cinq points qu'il vérifie à chaque fois ;
   - « Ce que tu réponds » : la forme de sa conclusion.

   Vous le ferez travailler à l'étape 6, une fois la page écrite.

3. **Le plan.** Passez en Plan Mode : sous la zone de saisie, cliquez sur le nom du mode et choisissez **Plan**. Puis demandez :

   > Je veux une page Historique qui liste les prédictions faites depuis le démarrage de l'application, de la plus récente à la plus ancienne : la photo en petit, la race et sa probabilité. Un fichier refusé par l'API n'y figure pas. Un lien depuis l'accueil.
   > Écris le code jusqu'à ce que le test app/tests/test_historique.py passe, sans modifier le test.
   > Puis vérifie dans le navigateur : envoie deux fois api/photos/Bombay_104.jpg, puis api/photos/pas-une-image.txt, ouvre la page Historique, et enregistre une capture d'écran de cette page dans le projet, sous le nom historique.png.

4. Lisez le plan avant de l'accepter. Vérifiez qu'il contient :
   - une route pour la page Historique, dans `app/app.py` ;
   - l'endroit où chaque prédiction réussie est enregistrée, et celui où une erreur ne l'est pas ;
   - un gabarit pour la page, dans `app/templates/` ;
   - un lien depuis l'accueil ;
   - aucune modification du dossier `api/`, ni du test ;
   - le lancement du test, puis la vérification dans le navigateur.

   S'il manque quelque chose, dites-le à Claude, et relisez le plan corrigé.

5. Acceptez le plan, puis suivez le travail : les modifications, les hooks, le test, le navigateur. Quand Claude veut vous rendre la main, le hook `Stop` lance les tests. S'ils échouent, Claude reprend le travail de lui-même. Si Claude semble tourner en rond, arrêtez-le avec le bouton d'arrêt, à côté de la zone de saisie. Claude Code l'arrête aussi de lui-même après huit relances de suite par le hook.

6. **La relecture.** Demandez :

   > Fais relire par le relecteur les fichiers modifiés depuis le dernier commit.

   Attendu : une ligne « relecteur » pendant qu'il travaille, puis sa conclusion dans la conversation : « Prêt à être enregistré », ou « À corriger avant d'enregistrer » avec la liste des problèmes. Le relecteur n'a rien modifié. S'il signale un problème, demandez à Claude de le corriger : le hook relancera les tests.

7. **Vérifiez vous-même**, dans le terminal du dépôt :

   ```bash
   git -C $HOME/application-web status
   git -C $HOME/application-web diff --stat
   git -C $HOME/application-web diff -- app/tests
   ```

   La première commande liste les fichiers modifiés et les fichiers nouveaux, comme le gabarit de la page Historique, sous « Untracked files ». La deuxième compte les lignes changées, dans les fichiers modifiés seulement. La troisième n'affiche rien : le test n'a pas été modifié.
   Ouvrez `historique.png` dans le dossier `application-web`. Si la capture a été enregistrée ailleurs, demandez à Claude de la copier dans le projet.
   Ouvrez http://localhost:5001, envoyez une photo, puis ouvrez la page Historique. La liste se vide à chaque redémarrage de l'application, donc après chaque modification de fichier : elle est gardée en mémoire, pas dans un fichier.

8. **La revue du code, avant le commit.** Le relecteur a contrôlé les règles de votre projet. Il reste à chercher les bugs : c'est le rôle de `/code-review`, une commande fournie avec Claude Code (`/review` est son autre nom). Vous restez sur la branche `main`.

   Préparez d'abord les changements, sans les enregistrer, dans le terminal du dépôt :

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web diff --staged --stat
   ```

   La seconde commande liste tout ce qui partira dans le commit. Les fichiers nouveaux, comme `historique.html`, y sont maintenant.

   Puis, dans Claude Code :

   ```
   /code-review medium
   ```

   `medium` règle la profondeur de la revue. Claude relit les changements et signale les bugs qu'il trouve, avec le fichier et la ligne. Il ne corrige rien.

   Demandez ensuite ce qu'il pense de la sécurité et de la structure :

   > Dans les changements préparés pour le commit (git diff --staged), vois-tu une faille de sécurité, ou du code mal structuré ? Signale, ne modifie rien.

   Lisez chaque remarque et décidez : est-ce un vrai problème pour cette application ? Faites corriger seulement ce que vous retenez :

   > Corrige seulement ce point : (recopiez ici la remarque retenue). Ne modifie pas le test.

   Le hook `Stop` relance les tests après la correction. Si la revue ne signale rien, passez à la suite.

9. Enregistrez. Le premier `git add` ne contient pas les corrections faites depuis : relancez-le avant le commit.

   ```bash
   git -C $HOME/application-web add -A
   git -C $HOME/application-web commit -m "Page Historique"
   ```

L'atelier est terminé quand le test de la page Historique passe sans avoir été modifié, que la page fonctionne de bout en bout avec l'API, que `historique.png` montre deux prédictions, sans le fichier refusé, et que le code a été revu avant le commit.

## Pour aller plus loin

Ces essais sont facultatifs.

1. **Une page sans ouvrir de conversation.** Cet essai demande Claude Code en ligne de commande, la commande `claude`, qui s'installe à part : ni l'application Claude ni l'extension VS Code ne l'ajoutent au terminal. Si vous l'avez, dans un terminal ouvert dans `~/application-web` (sous Windows, Git Bash) :

   ```bash
   claude -p '/nouvelle-page aide "Comment utiliser l application, en trois étapes"' \
     --allowedTools "Read,Edit,Write"
   ```

   Rien ne s'affiche pendant que Claude travaille, puis sa réponse finale s'imprime. Les hooks et l'AGENTS.md s'appliquent comme en session. Ouvrez la page dans le navigateur.
2. **Une permission.** Les réglages de la partie C interdisent la lecture du fichier `.env`. Créez un fichier `.env` dans le projet avec une ligne `CLE=factice`, puis demandez à Claude ce qu'il contient.
