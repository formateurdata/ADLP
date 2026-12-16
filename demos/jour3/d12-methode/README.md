# Démonstration D12 · Planifier, vérifier, revenir

## La situation

Dans l'application de l'atelier 4, on choisit la photo avec un bouton, et on ne la voit qu'après l'envoi. On voudrait une zone où glisser la photo depuis le bureau, et son aperçu avant l'envoi, pour vérifier qu'on a pris la bonne image.
Utilisé comme un chatbot, Claude écrirait le code, et ce serait à nous de lancer l'application, de tester, de lui recopier l'erreur. Ici, on lui donne la demande et le moyen de vérifier son travail : il planifie, modifie, vérifie, corrige, et ne rend la main qu'une fois la vérification réussie.

## Ce qu'on va faire

1. Planifier : demander la zone de dépôt en Plan Mode, avec son critère de vérification ; relire le plan, le corriger
2. Réaliser : accepter le plan ; Claude modifie le gabarit
3. Vérifier : Claude lance l'application, envoie une photo, lit la réponse, corrige si besoin
4. Revenir : interrompre une demande avec le bouton d'arrêt, puis annuler une modification
5. Repartir : regarder la fenêtre de contexte avec `/context`, puis ouvrir une nouvelle conversation

La démonstration se fait sur le poste du formateur, dans le dossier `application-web` : l'application de l'atelier 4, avec ses deux projets `api/` et `app/`, versionnée avec Git.

## Avant de commencer

Un terminal ouvert dans `application-web`, pour l'API, qui tourne pendant toute la démonstration :

```bash
cd api
uv run uvicorn api:app --port 8000
```

Claude Code, ouvert sur le dossier `application-web` :

- application Claude : onglet **Code**, **+ New**, environnement local, dossier `application-web`, **Worktree** désactivé ;
- VS Code : ouvrir le dossier `application-web`, puis cliquer sur **Claude Code** dans la barre d'état, en bas de la fenêtre.

L'application, elle, n'est pas lancée : c'est Claude qui la lancera pour vérifier son travail.

## Le déroulé

Les demandes sont à taper telles quelles dans Claude Code.

### Étape 1 · Planifier

Passer en Plan Mode : sous la zone de saisie, cliquer sur le nom du mode et choisir **Plan**.

> Je veux pouvoir glisser la photo sur la page, dans une zone prévue pour cela, et voir son aperçu avant de l'envoyer. Le bouton pour choisir le fichier doit continuer à marcher.
> Pour vérifier : lance l'application, envoie avec curl la photo api/photos/Bombay_104.jpg au formulaire de la page d'accueil, et contrôle que la réponse affiche une race et sa probabilité. Contrôle aussi que la page contient la zone de dépôt. Corrige jusqu'à ce que ces vérifications passent.

Attendu : Claude lit `app/templates/index.html` et `app/app.py`, repère que le formulaire envoie le champ `photo`, puis propose un plan qui ne touche que le gabarit et se termine par les vérifications demandées. Il ne modifie encore rien.
Corriger le plan, par exemple : « Écris le texte de la zone en français : Glissez votre photo ici. »

### Étape 2 · Réaliser

Accepter le plan, en gardant l'accord à chaque modification. Claude modifie le gabarit, en demandant l'accord à chaque modification.

### Étape 3 · Vérifier

Sans nouvelle demande, Claude enchaîne sur les vérifications du plan, en demandant l'accord à chaque commande : il lance l'application en arrière-plan sur le port 5001, envoie la photo avec curl, puis lit la page renvoyée.

Attendu : la réponse contient la race (Bombay) et sa probabilité, et la page contient la zone de dépôt. Si une vérification échoue, Claude lit l'erreur, corrige, puis relance la vérification avant de rendre la main.

Ce que curl ne vérifie pas : le glisser-déposer et l'aperçu, qui se passent dans le navigateur. Ouvrir http://localhost:5001, glisser une photo du dossier `api/photos/` depuis le Finder : son aperçu s'affiche avant l'envoi. Cliquer sur « Envoyer à l'API » : le résultat s'affiche comme avant. Dans D13, un navigateur piloté par Claude fera cette vérification à notre place.

Relire les changements, puis les enregistrer, dans un second terminal ouvert dans `application-web` :

```bash
git diff
git add -A && git commit -m "Zone de dépôt de la photo"
```

### Étape 4 · Revenir

> Traduis tous les textes de la page en anglais.

Cliquer sur le bouton d'arrêt pendant que Claude travaille : il s'arrête, ce qui est déjà fait reste fait.

Refaire la même demande et la laisser aboutir. Puis l'annuler :

- VS Code : survoler la première demande de traduction, celle qui a été interrompue, cliquer sur la flèche courbe, puis **Fork session and rewind code** : les fichiers et la conversation reviennent juste avant elle ;
- application Claude : `git restore app/` dans le second terminal, puis une nouvelle conversation.

Attendu : la page de nouveau en français ; `git status` ne montre aucune modification.

### Étape 5 · Repartir

```
/context
```

Attendu : la place prise dans la fenêtre par les instructions de Claude Code, par les outils et par la conversation, dont les sorties des vérifications.

Ouvrir une nouvelle conversation (**+ New** dans l'application Claude ; **Claude Code: Open in New Tab** dans la palette de commandes de VS Code). La fenêtre de contexte repart à vide ; le code, lui, garde la zone de dépôt.
