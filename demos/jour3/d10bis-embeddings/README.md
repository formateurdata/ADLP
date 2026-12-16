# Démonstration D10 bis · Une carte du sens en 3D

## La situation

Un embedding est une liste de nombres qui représente le sens d'un mot : deux mots de sens proche ont des listes proches. Dit ainsi, il faut le croire sur parole.
Embedding Projector, un outil de Google, place 10 000 mots anglais dans l'espace à partir de leurs embeddings. On va y chercher « japan » et regarder quels mots l'entourent.

## Ce qu'on va faire

1. Ouvrir : 10 000 mots anglais, 200 nombres chacun
2. Tourner : le nuage de points, en 3D
3. Chercher : `japan`, et lire ses voisins
4. Comparer : avec `dog`

La démonstration se fait dans le navigateur : https://projector.tensorflow.org/

## Les fichiers

| Fichier | Rôle |
|---|---|
| `README.md` | Ce déroulé, avec les valeurs relevées |

Rien à installer, aucun compte à créer.

## Le déroulé

Valeurs relevées le 15/12/2026, réglages par défaut du site.

### Étape 1 · Ouvrir

Le site s'ouvre sur « Word2Vec 10K » : 10 000 points, 200 dimensions. Chaque point est un mot, décrit par 200 nombres. Word2Vec est un modèle plus ancien et plus simple qu'un LLM ; l'idée d'embedding est la même.

### Étape 2 · Tourner

Faire glisser la souris pour tourner le nuage, la molette pour s'approcher.

On ne sait pas dessiner 200 dimensions. Le site en calcule trois qui résument les autres (la méthode s'appelle PCA, analyse en composantes principales). En bas à gauche : « Total variance described: 8.5% ». Le dessin ne garde donc que 8,5 % de l'information : deux points voisins à l'écran ne le sont pas toujours en réalité. Pour les vrais voisins, on lit la liste de l'étape 3, calculée sur les 200 nombres.

### Étape 3 · Chercher

Dans le champ de recherche, à droite, taper `japan`, puis cliquer sur `japan` dans les résultats. La liste « Nearest points in the original space » donne ses voisins, avec leur distance : plus le nombre est petit, plus les mots sont proches.

| Voisin de « japan » | Distance |
|---|---|
| korea | 0,431 |
| china | 0,431 |
| japanese | 0,481 |
| russia | 0,526 |
| india | 0,537 |
| tokyo | 0,544 |
| italy | 0,555 |
| singapore | 0,579 |

À montrer : des pays, une langue, une capitale. Personne n'a rangé ces mots ensemble : le modèle les a rapprochés parce qu'ils apparaissent dans des phrases semblables.

### Étape 4 · Comparer

Cliquer sur « Clear selection », puis chercher `dog` de la même façon.

| Voisin de « dog » | Distance |
|---|---|
| dogs | 0,424 |
| cat | 0,575 |
| cow | 0,607 |
| rat | 0,632 |
| bird | 0,640 |
| breed | 0,642 |
| pet | 0,644 |

À montrer : un tout autre quartier de la carte, celui des animaux.

Un mot absent des 10 000 ne donne aucun résultat : c'est le cas de `lyon`.
