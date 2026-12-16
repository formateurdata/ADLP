# Démonstration D10 ter · Un Transformer vu de l'intérieur

## La situation

« J'ai grandi au Japon. Après mes études, j'ai déménagé à Lyon pour mon travail. Je parle encore couramment le … » : pour compléter, il faut relier la fin de la phrase à « Japon », loin en arrière, sans se laisser prendre par « Lyon », tout proche. Les slides ont montré comment le Transformer s'y prend : l'attention, puis la prédiction du token suivant.
Transformer Explainer fait tourner un vrai modèle de langage dans le navigateur, GPT-2 dans sa petite version, et montre chaque étape de son calcul sur la phrase qu'on lui donne. On va y suivre notre phrase, du découpage en tokens à la prédiction.

## Ce qu'on va faire

1. Saisir : la phrase du jour, en anglais
2. Découper : les tokens et leurs embeddings
3. Regarder : Q, K, V et les poids d'attention du dernier token
4. Prédire : les probabilités du token suivant, puis l'effet de la température et de top-k

La démonstration se fait sur le poste du formateur, dans le navigateur : https://poloclub.github.io/transformer-explainer/

## Les fichiers

| Fichier | Rôle |
|---|---|
| `README.md` | Ce déroulé, avec les valeurs relevées |

Rien à installer : le modèle se télécharge dans le navigateur à la première ouverture de la page.

## Le déroulé

Valeurs relevées le 10/12/2026 (top-k et top-p : le 15/12/2026), réglages par défaut du site sauf mention contraire (température 0,8, échantillonnage top-k avec k = 5).

### Étape 1 · Saisir

Le modèle ne connaît que l'anglais, et le champ accepte une douzaine de mots au plus. La phrase des slides en version courte :

```
I grew up in Japan, now in Lyon. I speak fluent
```

Cliquer dans le champ en haut, remplacer le texte, puis cliquer sur « Generate ».

### Étape 2 · Découper

Cliquer sur la loupe à côté de « Embedding ». Chaque token reçoit un numéro dans le vocabulaire, puis un vecteur, auquel s'ajoute sa position.

Relevé : 13 tokens.

| Token | I | grew | up | in | Japan | , | now | in | Lyon | . | I | speak | fluent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Numéro | 40 | 6348 | 510 | 287 | 2869 | 11 | 783 | 287 | 35193 | 13 | 314 | 2740 | 43472 |
| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |

À montrer : les deux « in » ont le même numéro, 287, mais pas la même position ; les deux « I » ont deux numéros différents, 40 et 314, parce que le second est précédé d'une espace.

### Étape 3 · Regarder

Refermer la loupe. Chaque token part vers trois listes, en couleur : « Query » (ce qu'il cherche), « Key » (ce qu'il propose), « Value » (ce qu'il transmet). Ce sont les Q, K et V de la slide « Calculer l'attention ».

Query et Key se croisent au centre, dans la matrice d'attention : une ligne par token qui regarde, une colonne par token regardé. La dernière ligne est celle de « fluent », le token qui va prédire la suite. Passer la souris sur un point affiche son poids.

Avec les flèches à côté de « Transformer Block », aller au bloc 12, le dernier ; avec les flèches à côté de « Head », aller à la tête 3.

Relevé, bloc 12, tête 3, ligne de « fluent » :

| Token regardé | Japan | I (le premier) | Lyon | les dix autres |
|---|---|---|---|---|
| Poids | 0,41 | 0,28 | 0,18 | 0,13 à eux tous |

À dire : dans cette tête, « fluent » regarde d'abord « Japan », directement, malgré les huit tokens qui les séparent.
À dire aussi, si la question vient : GPT-2 compte 12 blocs de 12 têtes, soit 144 têtes. Dans 108 d'entre elles, « fluent » regarde surtout le premier token, « I » : beaucoup de têtes s'en servent comme d'un point de repos, quand elles n'ont rien de précis à chercher. Quelques têtes seulement font le travail que montre la slide.

### Étape 4 · Prédire

À droite, « Probabilities » : les candidats pour le token suivant. Avec k = 5, seuls les cinq premiers gardent une probabilité ; le modèle en tire un au sort.

Relevé à la température 0,8 :

| English | Japanese | French | Spanish | Chinese |
|---|---|---|---|---|
| 32,58 % | 28,31 % | 27,73 % | 8,58 % | 2,79 % |

À dire : « Japanese » arrive deuxième, tout près d'« English ». L'attention trouve « Japan », mais ce petit modèle hésite encore entre trois langues. GPT-2 dans sa petite version compte 124 millions de paramètres ; les grands modèles ouverts d'aujourd'hui en comptent des centaines de milliards.

Puis déplacer le curseur « Temperature », et relire les mêmes cinq candidats :

| Température | English | Japanese | French | Spanish | Chinese |
|---|---|---|---|---|---|
| 0,2 | 47,63 % | 27,15 % | 24,99 % | presque 0 | presque 0 |
| 1 | 30,71 % | 27,44 % | 26,99 % | 10,56 % | 4,30 % |
| 10 | 21,29 % | 21,06 % | 21,02 % | 19,14 % | 17,49 % |

À dire : à basse température, le premier candidat creuse l'écart ; à haute température, les cinq candidats se rapprochent et le tirage devient presque uniforme. C'est la slide « La température », sur un vrai modèle.

Remettre la température à 0,8. Déplacer ensuite le curseur « Sampling », d'abord avec « Top-k », puis en choisissant « Top-p » :

| Réglage | English | Japanese | French | Spanish | Chinese |
|---|---|---|---|---|---|
| top-k, k = 5 | 32,58 % | 28,31 % | 27,73 % | 8,58 % | 2,79 % |
| top-k, k = 3 | 36,77 % | 31,95 % | 31,29 % | 0 % | 0 % |
| top-k, k = 2 | 53,51 % | 46,49 % | 0 % | 0 % | 0 % |
| top-p, p = 0,8 | 36,77 % | 31,95 % | 31,29 % | 0 % | 0 % |
| top-p, p = 0,5 | 53,51 % | 46,49 % | 0 % | 0 % | 0 % |

À dire : les candidats écartés tombent à 0, et les probabilités de ceux qui restent sont recalculées pour que leur somme fasse 100 %. Ici, k = 3 et p = 0,8 gardent les mêmes trois candidats ; sur une autre phrase, top-p en garderait plus ou moins, selon l'hésitation du modèle.

Cliquer plusieurs fois sur « Generate » : le token ajouté change d'un essai à l'autre (relevé : « French », puis « English »).
