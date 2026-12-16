# Démonstration D14 · Une commande paramétrée

## La situation

Ajouter une page à l'application revient souvent, et la demande est presque toujours la même : une route, un gabarit sur le modèle de l'accueil, un lien depuis l'accueil, puis une vérification. Seuls changent le nom de la page et ce qu'elle affiche.
On en fait une commande : un skill qu'on appelle soi-même, avec deux paramètres. Rangée dans le dépôt, elle sert à toute l'équipe.

## Ce qu'on va faire

1. Partir du prompt : la demande qu'on retape à chaque nouvelle page
2. En faire un skill : `.claude/skills/nouvelle-page/SKILL.md`, appelé par `/nouvelle-page`
3. Paramétrer : le nom et le contenu deviennent `$0` et `$1`, `argument-hint` les annonce
4. Exécuter : `/nouvelle-page a-propos "Présentation de l'application"`
5. Versionner : `git add`, `git commit`

La démonstration se fait sur le poste du formateur, dans le dossier `application-web`, après la démonstration D13.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `1-prompt.txt` | La demande d'une nouvelle page, telle qu'on la taperait (étape 1) |
| `2-SKILL.md` | La même demande en skill, sans paramètre ; `disable-model-invocation: true` réserve son appel à la personne (étape 2) |
| `3-SKILL.md` | Le skill paramétré : `$0` reçoit le nom de la page, `$1` ce qu'elle affiche (étape 3) |

## Les commandes, dans l'ordre

Depuis le dossier `application-web`. `D14` désigne le chemin de ce dossier de démonstration dans le dépôt de la formation.

### Étape 1 · Partir du prompt

Ouvrir `D14/1-prompt.txt`, sans le lancer. Montrer ce qui changera d'une page à l'autre : le nom, « a-propos », et ce que la page affiche.

### Étape 2 · En faire un skill

```bash
mkdir -p .claude/skills/nouvelle-page
cp D14/2-SKILL.md .claude/skills/nouvelle-page/SKILL.md
```

Dans Claude Code, taper `/` : attendu, `/nouvelle-page` dans la liste, avec sa description.

### Étape 3 · Paramétrer

```bash
cp D14/3-SKILL.md .claude/skills/nouvelle-page/SKILL.md
```

Montrer dans le fichier `argument-hint`, `$0` et `$1`. L'aide `<nom> <description>` s'affiche pendant la saisie de `/nouvelle-page ` dans le terminal ; dans l'application Claude et dans VS Code, l'affichage reste à vérifier à la répétition.

### Étape 4 · Exécuter

L'API doit tourner (`cd api && uv run uvicorn api:app --port 8000`).

```
/nouvelle-page a-propos "Présentation de l'application"
```

Attendu : une route `/a-propos` dans `app.py`, un gabarit dans `templates/` qui reprend l'en-tête de l'accueil, un lien depuis l'accueil ; Claude lance l'application et vérifie la page. Le skill `conventions-pages` de D13 peut se charger aussi.
Ouvrir http://localhost:5001, suivre le lien.

### Étape 5 · Versionner

```bash
git add .claude/skills/nouvelle-page app/
git commit -m "Commande /nouvelle-page et page À propos"
```

Au prochain `git pull`, chaque membre de l'équipe a la commande.
