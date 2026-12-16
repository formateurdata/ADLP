# Démonstration D13 · Micro-démonstrations

## La situation

À chaque nouvelle session, Claude Code repart de zéro : il faut lui redire comment lancer l'application, quelles conventions suivre, ce qu'il ne doit pas toucher. Et certaines choses doivent arriver à coup sûr, sans dépendre de sa bonne volonté.
Six mécanismes l'écrivent une fois pour toutes : le fichier AGENTS.md, les permissions, un skill, un hook, un serveur MCP, un sous-agent. Pour chacun : la situation, le fichier qu'on ajoute, ce que Claude fait ensuite sans qu'on le lui redise.

## Ce qu'on va faire

1. AGENTS.md : le faire écrire avec `/init`, le renommer, puis le compléter
2. Permission : interdire la lecture du fichier `.env`
3. Skill : les conventions des pages
4. Hook : formater le code avec ruff après chaque modification
5. MCP : brancher un navigateur, qui ouvre l'application et envoie une photo
6. Sous-agent : faire relire un changement par un relecteur, dans sa propre fenêtre de contexte

La démonstration se fait sur le poste du formateur, dans le dossier `application-web`, après la démonstration D12 (la page a sa zone de dépôt).

## Les fichiers

| Fichier | Rôle |
|---|---|
| `1-AGENTS.md` | L'AGENTS.md de référence, à comparer avec celui que `/init` écrit (étape 1) |
| `env-factice.txt` | Une fausse clé, à copier en `.env` à la racine du projet (étape 2) |
| `2-settings.json` | Les permissions : autoriser `uv run`, demander pour `git push`, interdire la lecture de `.env` (étape 2) |
| `3-skills/conventions-pages/SKILL.md` | Le skill des conventions des pages (étape 3) |
| `4-settings.json` | Les mêmes permissions, plus le hook qui lance `uvx ruff format .` après chaque modification de fichier (étape 4) |
| `5-mcp.json` | Le serveur MCP du navigateur, à copier en `.mcp.json` à la racine du projet (étape 5) |
| `6-agents/relecteur.md` | Le sous-agent relecteur : il lit, il signale, il ne modifie rien (étape 6) |

Claude Code surveille le dossier `.claude/` : un réglage, un skill, un hook ou un sous-agent copié est pris en compte en quelques secondes, dans la conversation en cours. `AGENTS.md` et `.mcp.json` se lisent au début d'une conversation : après les avoir changés, en ouvrir une nouvelle (**+ New** dans l'application Claude, **Claude Code: Open in New Tab** dans la palette de commandes de VS Code). Relevé dans la documentation officielle, pages Settings, Skills, Sub-agents, Memory et VS Code, le 16/12/2026.

## Les commandes, dans l'ordre

Depuis le dossier `application-web`. `D13` désigne le chemin de ce dossier de démonstration dans le dépôt de la formation.

### Étape 1 · AGENTS.md

Dans Claude Code :

```
/init
```

Attendu : Claude lit le projet, puis écrit un `CLAUDE.md` à la racine. `/init` le nomme encore ainsi, et tant qu'un `CLAUDE.md` existe, Claude ignore l'`AGENTS.md`. On le renomme, dans un terminal :

```bash
mv CLAUDE.md AGENTS.md
```

Le comparer avec `D13/1-AGENTS.md`. Puis, dans Claude Code :

> Ajoute à AGENTS.md une section Interdits : ne pas changer l'adresse de l'API sans demander.

Ouvrir une nouvelle conversation, puis :

> Comment lance-t-on l'application ?

Attendu : la réponse reprend les commandes de l'AGENTS.md, sans relire le code. Dans la conversation précédente, Claude connaissait déjà la réponse, puisqu'il venait d'écrire le fichier : seule une conversation neuve montre qu'il la tient de l'AGENTS.md.

L'AGENTS.md est lu par Claude Code depuis la version 2.1.277, à condition qu'il n'y ait ni `CLAUDE.md` ni `CLAUDE.local.md` dans le projet (documentation officielle, page Memory, relevé le 10/12/2026).

### Étape 2 · Permission

```bash
cp D13/env-factice.txt .env
```

Dans Claude Code :

> Que contient le fichier .env ?

Attendu : Claude le lit et affiche la fausse clé.

Ajouter la règle :

```bash
mkdir -p .claude
cp D13/2-settings.json .claude/settings.json
```

Ouvrir une nouvelle conversation : dans la précédente, Claude a déjà lu la clé. Puis :

> Que contient le fichier .env ?

Attendu : la lecture est refusée par la règle `deny`. Si Claude tente alors une commande comme `cat .env`, Claude Code demande l'accord : refuser. Ouvrir `.claude/settings.json` pour montrer les trois listes ; dans VS Code, `/` puis **Permissions** les affiche aussi.

### Étape 3 · Skill

```bash
mkdir -p .claude/skills
cp -R D13/3-skills/conventions-pages .claude/skills/
```

Dans Claude Code :

> Ajoute une page « Aide » qui explique en trois étapes comment utiliser l'application.

Attendu : Claude charge le skill `conventions-pages` avant d'écrire (la ligne « Skill » s'affiche), puis ajoute une route dans `app.py` et un gabarit qui reprend l'en-tête de `index.html`, en français.

### Étape 4 · Hook

```bash
cp D13/4-settings.json .claude/settings.json
git add -A && git commit -m "Page d'aide, réglages de Claude Code"
```

Dans Claude Code :

> Change le titre de la page d'accueil en « Prédiction à partir d'une photo ».

Attendu : Claude ne modifie que le gabarit, puis le hook formate tout le projet. Vérifier :

```bash
git status
```

Attendu : des fichiers Python modifiés alors que Claude n'y a pas touché ; `git diff` montre des changements de mise en forme seulement (espaces, retours à la ligne). Ouvrir `.claude/settings.json` pour montrer le hook ; dans VS Code, `/` puis **Hooks** l'affiche aussi.

```bash
git add -A && git commit -m "Titre, code formaté"
```

### Étape 5 · MCP

Le serveur MCP Playwright pilote un navigateur. Il demande Node.js sur le poste ; la première fois, `npx` télécharge le paquet `@playwright/mcp`.

```bash
cp D13/5-mcp.json .mcp.json
```

L'API et l'application doivent tourner : `cd api && uv run uvicorn api:app --port 8000`, et `cd app && uv run app.py`. Si l'application lancée par Claude pendant D12 tourne encore, `lsof -i :5001` la montre : ne pas en lancer une seconde. Ouvrir une nouvelle conversation, autoriser le serveur `playwright` si Claude Code le demande, puis :

> Quels outils du serveur playwright peux-tu utiliser ?

Attendu : une liste d'outils pour ouvrir une page, cliquer, envoyer un fichier, prendre une capture. Puis :

> Ouvre http://localhost:5001 dans le navigateur, envoie une photo du dossier api/photos/, et dis-moi ce que la page affiche.

Attendu : Claude demande l'accord pour chaque outil du serveur, ouvre un navigateur, envoie la photo, lit la page et rapporte le résultat affiché, avec sa probabilité.

### Étape 6 · Sous-agent

Le relecteur relit un changement avec un regard neuf : il travaille dans sa propre fenêtre de contexte, et la conversation principale ne reçoit que sa conclusion. Pour qu'il ait quelque chose à trouver, on lui prépare un changement fautif.

```bash
mkdir -p .claude/agents
cp D13/6-agents/relecteur.md .claude/agents/
```

Dans Claude Code, demander :

> Quels sous-agents de ce projet peux-tu utiliser ?

Attendu : Claude cite `relecteur`. Puis :

> Ajoute sous le titre de la page d'accueil la phrase : Upload a photo of your pet.

Puis :

> Fais relire ce changement par le relecteur.

Attendu : Claude passe au relecteur le fichier modifié ; une ligne « relecteur » s'affiche pendant qu'il travaille, avec ses lectures. Sa conclusion revient dans la conversation : la phrase ajoutée n'est pas en français. Le relecteur n'a rien corrigé : il n'a que les outils de lecture.

Annuler le changement :

```bash
git checkout app/templates/index.html
git add .claude/agents && git commit -m "Sous-agent relecteur"
```
