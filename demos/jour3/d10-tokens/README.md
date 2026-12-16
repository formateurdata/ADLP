# Démonstration D10 · Comparer les découpages

## La situation

Un modèle de langage ne lit pas des mots : il lit des tokens, des morceaux de texte numérotés. Chaque modèle a son propre découpage. La même phrase peut donc compter 27 tokens pour l'un et 42 pour l'autre, alors que la longueur acceptée et le prix se calculent en tokens.
Tiktokenizer montre ce découpage, en couleur, pour plusieurs modèles. On va y déposer notre phrase et comparer.

## Ce qu'on va faire

1. Saisir : notre phrase, avec GPT-4o
2. Lire : les tokens en couleur et leurs numéros
3. Changer de modèle : GPT-4, puis GPT-2
4. Changer de langue : la même phrase en anglais

La démonstration se fait dans le navigateur : https://tiktokenizer.vercel.app/

## Les fichiers

| Fichier | Rôle |
|---|---|
| `README.md` | Ce déroulé, avec les valeurs relevées |

Rien à installer, aucun compte à créer.

## Le déroulé

Valeurs relevées le 15/12/2026.

### Étape 1 · Saisir

Ouvrir https://tiktokenizer.vercel.app/?model=gpt-4o : le modèle GPT-4o est choisi dans la liste, en haut à droite. Coller la phrase dans la grande zone de texte :

```
J'ai grandi au Japon. Après mes études, j'ai déménagé à Lyon pour mon travail. Je parle encore couramment le
```

Pour GPT-4o et GPT-4, la page affiche aussi des lignes « System » et « User » : elles servent à simuler une conversation. On ne s'en sert pas ; seule la zone de texte compte.

### Étape 2 · Lire

À droite, de haut en bas : le nombre de tokens (« Token count »), la phrase découpée, une couleur par token, puis les numéros des tokens, dans l'ordre de la phrase.

Relevé : 27 tokens, pour 19 mots. Les mots courants tiennent en un token (« grandi », « Japon », « travail »). D'autres sont coupés :

| Mot | Tokens pour GPT-4o |
|---|---|
| J'ai | `J` `'ai` |
| déménagé | `dém` `én` `agé` |
| couramment | `cour` `amment` |

À montrer : la ponctuation compte aussi, et l'espace fait partie du token qui la suit.

### Étape 3 · Changer de modèle

Dans la liste en haut à droite, choisir `gpt-4`, puis `gpt2`. Si la phrase s'efface, la coller de nouveau.

| Modèle | Taille du vocabulaire | Notre phrase |
|---|---|---|
| GPT-2 | 50 257 tokens | 42 tokens |
| GPT-4 | 100 277 tokens | 32 tokens |
| GPT-4o | 200 019 tokens | 27 tokens |

À dire : plus le vocabulaire est grand, plus il contient de mots français entiers, et moins il faut de morceaux.

Compléter ensuite la phrase : taper une espace, puis `japonais`.

| Modèle | Phrase complétée | Tokens ajoutés par « japonais » |
|---|---|---|
| GPT-2 | 46 tokens | 4 : `j` `ap` `ona` `is` |
| GPT-4 | 34 tokens | 2 : `japon` `ais` |
| GPT-4o | 28 tokens | 1 : `japonais` |

Le mot se tape bien à la suite de la phrase. Seul dans la zone, sans espace devant, il compte 3 tokens pour GPT-4o comme pour GPT-4 : l'espace fait partie du token, et « japonais » en début de texte est un autre morceau que « japonais » au milieu d'une phrase.

### Étape 4 · Changer de langue

La même phrase en anglais :

```
I grew up in Japan. After my studies, I moved to Lyon for my work. I still speak fluent
```

Relevé : 22 tokens avec les trois modèles. Même GPT-2, qui coupait le français en 42 morceaux, lit l'anglais sans difficulté : son vocabulaire a été construit surtout sur des textes anglais.

À retenir : le même texte, dans deux langues ou pour deux modèles, ne compte pas le même nombre de tokens. Avant d'estimer un coût, on compte avec le découpage du modèle utilisé.
