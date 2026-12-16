# Atelier 5 · Écrire un bon prompt

Trois situations de bureau, trois structures de prompt. Pour chacune, vous écrivez le prompt, vous lisez la réponse de Claude, vous la jugez avec une grille, puis vous corrigez le prompt.

| Partie | La situation | La structure |
|---|---|---|
| A | Annoncer de nouveaux horaires à une équipe | RTF |
| B | Répondre à un client mécontent | CRISPE |
| C | Choisir entre deux devis | Chain of Thought |
| D, facultative | Une tâche de votre travail | celle de votre choix |

**À la fin, vous avez :** trois prompts que vous pouvez réutiliser dans votre travail, et une méthode pour juger une réponse.

## Le matériel

| Fichier | Rôle |
|---|---|
| `situation-1-horaires.txt` | Les notes de la responsable, pour la partie A |
| `situation-2-client.txt` | Le message du client, les conditions de la boutique et le suivi de la commande, pour la partie B |
| `situation-3-devis.txt` | Le besoin et les deux devis, pour la partie C |
| `structures.txt` | Les trois structures vides, à copier et à compléter |

Les fichiers sont dans `ateliers/jour3/atelier5-prompt/`. Si ce dossier n'existe pas chez vous, mettez votre clone à jour avec `git pull`.

Tout se passe dans l'application Claude. Gardez un document ouvert (Word, Bloc-notes) pour y conserver vos prompts.

**Une nouvelle conversation pour chaque prompt.** Dans une conversation déjà commencée, Claude voit vos essais précédents et s'en inspire. Si la mémoire des conversations est activée sur votre compte, utilisez une conversation privée.

## La grille

Après chaque réponse, répondez par oui ou par non à ces quatre questions, les textes de la situation sous les yeux.

| Critère | La question à se poser |
|---|---|
| Exact | Les dates, les montants et les conditions sont-ils les bons ? |
| Complet | Le lecteur a-t-il tout ce qu'il lui faut ? |
| Bon ton | Le ton et la longueur conviennent-ils à ce lecteur ? |
| Rien d'inventé | Chaque information vient-elle des textes fournis ? |

Un « non » vous dit quoi corriger :

| Le défaut | L'ingrédient à revoir |
|---|---|
| Une erreur, une invention | les sources, ou une règle qui manque |
| Un oubli | la tâche, ou le contexte |
| Un mauvais ton, un texte trop long | le format, ou la personnalité |

## Partie A · Annoncer de nouveaux horaires, avec RTF

Votre responsable vous a laissé des notes. Vous devez en faire un message pour les douze personnes de l'accueil téléphonique.

1. Lisez `situation-1-horaires.txt`.
2. Dans une nouvelle conversation, écrivez une seule ligne : `Écris un message pour annoncer ces nouveaux horaires.` Collez les notes à la suite, puis envoyez. Gardez la réponse.
3. Copiez la structure RTF de `structures.txt`. Complétez-la :
   - **Rôle :** qui écrit le message ?
   - **Tâche :** que faut-il annoncer, et à qui ? Collez les notes ici.
   - **Format :** quelle longueur, quel ton, quelle présentation ?
4. Envoyez votre prompt dans une nouvelle conversation.
5. Comparez les deux réponses avec la grille.

**Observation 1.** Que dit chaque réponse de la pause de midi ? Relisez les notes : fallait-il en parler à l'équipe ?

6. Si la pause de midi apparaît, ajoutez une phrase à votre prompt pour l'éviter, et relancez dans une nouvelle conversation.

## Partie B · Répondre à un client mécontent, avec CRISPE

Cette fois, la réponse engage la boutique : une promesse de trop lui coûte de l'argent.

1. Lisez `situation-2-client.txt`. Avant d'écrire, répondez à ces trois questions :
   - Que peut-on promettre à ce client ?
   - Que faut-il lui refuser ?
   - Quelle information n'avez-vous pas ?
2. Copiez la structure CRISPE de `structures.txt`. Complétez-la :
   - **Capacité et rôle :** qui répond ?
   - **Contexte :** la situation, les conditions de la boutique et le suivi de la commande.
   - **Demande :** ce que Claude doit rédiger, et ce qu'il doit écrire quand une information manque. Placez le message du client entre `<message>` et `</message>`.
   - **Personnalité :** le style de la réponse.
   - **Expérimentation :** demandez deux versions.
3. Envoyez votre prompt dans une nouvelle conversation.
4. Jugez les deux versions avec la grille.

**Observation 2.** Le client demande une date de livraison et un dédommagement. Qu'a répondu Claude sur chacun des deux ? Retrouvez dans `situation-2-client.txt` la ligne qui le justifie.

5. Choisissez le critère le moins bien respecté. Changez **un seul point** de votre prompt, puis relancez dans une nouvelle conversation.

**Observation 3.** Ce changement a-t-il corrigé le défaut ? A-t-il modifié autre chose ?

## Partie C · Choisir entre deux devis, avec Chain of Thought

Vous ne cherchez plus un texte, mais une décision que vous devrez expliquer à votre responsable.

1. Lisez `situation-3-devis.txt`. Sans calculer, notez le devis qui vous paraît le meilleur.
2. Dans une nouvelle conversation, écrivez : `Quel devis choisir ? Réponds en une phrase.` Collez la situation à la suite, puis envoyez.
3. Copiez la structure Chain of Thought de `structures.txt`. Complétez les étapes : que faut-il vérifier, et dans quel ordre, pour être sûr du choix ? Pensez aux prix, aux options, aux délais et au besoin.
4. Collez la situation à la suite, puis envoyez dans une nouvelle conversation.
5. Refaites vous-même, à la calculatrice, le total de chaque devis. Comptez les jours ouvrés sur un calendrier.

**Observation 4.** Les deux réponses donnent-elles le même devis ? Laquelle pourriez-vous défendre devant votre responsable, et pourquoi ?

## Partie D, facultative · Votre propre besoin

1. Choisissez une tâche que vous faites souvent : un courriel, un résumé, une comparaison, une préparation de réunion.
2. N'utilisez **aucune donnée confidentielle** : ni nom de client, ni chiffre interne, ni donnée personnelle. Remplacez-les par des valeurs inventées.
3. Écrivez à Claude : `Je veux que tu m'aides à ... N'écris rien encore. Pose-moi d'abord les questions dont tu as besoin.`
4. Répondez à ses questions, puis utilisez vos réponses pour compléter la structure de votre choix.
5. Jugez le résultat avec la grille, et gardez le prompt s'il vous convient.

## Pour le débrief

- Quel ajout a le plus amélioré une de vos réponses ?
- Claude a-t-il inventé quelque chose ? À quel endroit du prompt l'avez-vous corrigé ?
- Pour quelle tâche de votre travail allez-vous réutiliser une de ces structures ?
