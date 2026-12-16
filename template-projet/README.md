# Template de projet Claude Code

Un dossier de départ pour des missions de gestion des licences logicielles : huit commandes et un agent, prêts à l'emploi, avec des données fictives pour les essayer.

## Ce qu'il contient

| Chemin | Rôle |
|---|---|
| `.claude/skills/` | Huit skills : un dossier par skill, avec son fichier `SKILL.md` |
| `.claude/agents/relecteur-livrable.md` | L'agent qui relit un livrable sans le modifier |
| `exemple/` | Un inventaire, des droits, des règles, des notes et un journal, tous fictifs |

Le dossier `.claude` commence par un point : l'explorateur de fichiers le masque souvent. Sur macOS, Cmd+Maj+. l'affiche.

## Essayer

Ouvrez un terminal dans ce dossier, lancez `claude`, puis tapez `/` : les huit commandes apparaissent dans la liste. Tapez ensuite le nom de la commande, suivi de votre demande.

| Commande | À quoi elle sert | À essayer |
|---|---|---|
| `/explore-data` | Examiner un fichier reçu | `/explore-data exemple/installations.csv` |
| `/position-licences` | Comparer droits et installations | `/position-licences à partir du dossier exemple` |
| `/write-query` | Écrire une requête SQL | `/write-query les produits installés sans aucun droit, tables dans exemple/schema.sql` |
| `/diagnostic` | Chercher la cause d'une erreur | `/diagnostic exemple/collecte.log` |
| `/runbook` | Écrire un mode opératoire | `/runbook relancer la collecte sur un serveur, d'après exemple/collecte.log` |
| `/compte-rendu` | Mettre en forme des notes | `/compte-rendu exemple/notes-reunion.txt` |
| `/reponse-client` | Préparer un e-mail | `/reponse-client exemple/message-client.txt` |
| `/synthese-client` | Résumer pour un décideur | `/synthese-client la position de licences que tu viens d'établir` |

L'agent s'appelle par une phrase :

> Demande à l'agent relecteur-livrable de vérifier exemple/livrable-a-relire.md à partir des données du dossier exemple.

## L'adapter à votre travail

1. Copiez ce dossier et renommez-le.
2. Remplacez le contenu de `exemple/` par vos fichiers. Avant d'y mettre des données d'un client, vérifiez que les règles de votre entreprise le permettent.
3. Ouvrez un `SKILL.md` et modifiez-le : c'est du texte. Entre les deux lignes `---`, `name` donne la commande et `description` dit à Claude quand l'utiliser. Le reste est la consigne.

## Utiliser un skill dans Claude Desktop

**Onglet Code.** Choisissez ce dossier comme projet, puis tapez `/`.

**Conversation classique, sans ce dossier.**

1. Compressez le dossier d'un skill, par exemple `compte-rendu`, en `compte-rendu.zip`. Compressez le dossier lui-même, pas seulement le fichier `SKILL.md`.
2. Dans Settings > Capabilities, vérifiez que l'exécution de code et la création de fichiers sont activées.
3. Ouvrez Plugins > Add > Upload plugin, et choisissez le ZIP. Si le menu affiche Customize à la place de Plugins : Customize > Skills > + > Create skill > Upload a skill.
4. Dans une nouvelle conversation, tapez `/`, choisissez le skill, joignez votre fichier et écrivez votre demande.

Avec un compte d'entreprise, l'administrateur peut avoir désactivé l'ajout de skills.
Dans l'en-tête d'un skill à envoyer, gardez seulement `name` et `description` : d'autres champs, comme `argument-hint`, font échouer l'envoi.

## Origine

`explore-data`, `write-query`, `runbook` et `diagnostic` sont adaptés des skills publics d'Anthropic, [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), sous licence Apache 2.0 (`LICENCE-APACHE-2.0.txt`).
