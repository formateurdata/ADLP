# Démonstration D11 · Un client, trois prompts

## La situation

Un client écrit au service client d'une boutique d'électronique : son casque ne s'allume pas, il veut être remboursé. Un conseiller demande à Claude de rédiger la réponse.
Avec une seule ligne, la réponse est bien écrite, mais Claude ne connaît pas les conditions de la boutique : il les suppose. On va poser la même demande avec trois prompts, de plus en plus complets, et relire chaque réponse avec la même grille.

Les conditions de la boutique : un produit défectueux, signalé sous 30 jours après la livraison, est remboursé ou échangé, au choix du client.

## Ce qu'on va faire

1. Une ligne : « Réponds à ce client »
2. RTF : le rôle, la tâche, le format
3. CRISPE : le contexte et les règles en plus, et deux versions
4. Conclure : laisser Claude poser les questions

La démonstration se fait dans l'application Claude (claude.ai ou l'application de bureau).

## Les fichiers

| Fichier | Rôle |
|---|---|
| `1-une-ligne.txt` | La demande d'une ligne, suivie du message du client |
| `2-rtf.txt` | Le prompt de la slide « RTF en pratique » |
| `3-crispe.txt` | Le prompt de la slide « CRISPE en pratique », avec le message du client |
| `4-questions.txt` | La même demande, où Claude doit d'abord poser ses questions |

## La grille

La même pour les trois réponses. C'est celle de la slide « Évaluer, puis améliorer ».

| Critère | Ce qu'on cherche | Une ligne | RTF | CRISPE |
|---|---|---|---|---|
| Exact | la réponse respecte la condition des 30 jours, et laisse le choix entre remboursement et échange | | | |
| Complet | le problème, la solution, la suite | | | |
| Bon ton | courtois, adapté à un client déçu, de bonne longueur | | | |
| Rien d'inventé | chaque promesse vient du message ou des conditions | | | |

## Le déroulé

Une nouvelle conversation pour chaque prompt : sinon, Claude voit ses réponses précédentes et les reprend.

Les réponses de Claude changent d'un essai à l'autre. Ce qui suit est attendu, pas relevé.

### Étape 1 · Une ligne

Coller `1-une-ligne.txt`.

Attendu : une réponse polie et bien écrite. Chercher dans le texte ce que personne n'a dit à Claude : un délai de remboursement, une étiquette de retour, une adresse, une photo à envoyer. Ce sont des suppositions plausibles, pas les conditions de la boutique.

### Étape 2 · RTF

Coller `2-rtf.txt`, dans une nouvelle conversation.

Attendu : un courriel plus court, au ton d'un conseiller. Le format est tenu. Les suppositions, elles, peuvent rester : le prompt ne donne pas les conditions.

### Étape 3 · CRISPE

Coller `3-crispe.txt`, dans une nouvelle conversation.

Attendu : deux versions, une brève et une détaillée, puis une préférence expliquée. Le remboursement ou l'échange est proposé, comme dans les conditions. Là où l'information manque, par exemple la façon de renvoyer le casque, on lit À CONFIRMER.

Remplir la dernière colonne de la grille, puis comparer les trois : quel ajout a fait disparaître les inventions ?

### Étape 4 · Laisser Claude poser les questions

Coller `4-questions.txt`, dans une nouvelle conversation.

Attendu : Claude ne rédige rien. Il demande les conditions de remboursement, le ton, la longueur, le nom à mettre en signature.

À retenir : ses questions sont les ingrédients qui manquaient au prompt. Quand on ne sait pas quoi mettre dans un prompt, on peut commencer par là.
