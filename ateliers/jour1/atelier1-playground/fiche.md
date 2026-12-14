# Atelier 1 · Trois défis sur TensorFlow Playground

Aucun code dans cet atelier : vous réglez un réseau de neurones à la souris, dans votre navigateur, et vous lisez la courbe du coût.

**À la fin de l'atelier, vous savez**

- choisir le nombre de couches et de neurones d'après la forme des données ;
- régler le taux d'apprentissage en lisant la courbe du coût ;
- reconnaître un surapprentissage et le corriger par la régularisation.

## Matériel

- Un navigateur. Chaque défi a son lien : il ouvre Playground avec les réglages de départ.
- Cette fiche, pour noter vos mesures et répondre aux trois questions.

## Les gestes

| Geste | Où |
|---|---|
| Lancer ou mettre en pause l'entraînement | le bouton de lecture, en haut à gauche |
| Remettre les poids au hasard | la flèche circulaire, à gauche du bouton de lecture |
| Ajouter ou retirer une couche cachée | les boutons + et - à côté de `HIDDEN LAYERS` |
| Ajouter ou retirer un neurone | les boutons + et - au-dessus de la couche |
| Lire le coût | `Training loss` (entraînement) et `Test loss` (validation), en haut à droite |
| Lire le nombre d'époques | `Epoch`, en haut |

Après chaque changement de réglage : flèche circulaire, puis lecture.

Les poids de départ sont tirés au hasard : vos valeurs diffèrent un peu de celles de vos voisins. C'est normal.

## Défi 1 · Le cercle, avec le moins de neurones possible

Des points bleus au centre, des points orange autour. Combien de neurones cachés faut-il pour les séparer ?

[Ouvrir le défi 1](https://playground.tensorflow.org/#activation=tanh&batchSize=10&dataset=circle&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=0&networkShape=&percTrainData=50&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)

Réglages de départ : jeu `Circle`, aucune couche cachée, activation `Tanh`, `Learning rate` à 0.03.

1. Lancez l'entraînement. À 200 époques, mettez en pause et notez `Test loss` dans le tableau.
2. Ajoutez une couche cachée, avec 1 neurone. Remettez les poids au hasard, relancez, notez `Test loss` à 200 époques.
3. Recommencez avec 2 neurones, puis avec 3 neurones.
4. À chaque essai, regardez le fond coloré : c'est la frontière que le réseau a tracée.

| Neurones cachés | `Test loss` à 200 époques | Le cercle est-il séparé ? |
|---|---|---|
| aucun | | |
| 1 | | |
| 2 | | |
| 3 | | |

**Question 1.** Quel est le plus petit nombre de neurones cachés qui sépare le cercle ?

- A) 1
- B) 2
- C) 3

## Défi 2 · La spirale

Deux bras enroulés l'un dans l'autre. But : un `Test loss` inférieur à 0,1.
Règle du défi : garder seulement X1 et X2 comme variables d'entrée.

[Ouvrir le défi 2](https://playground.tensorflow.org/#activation=relu&batchSize=10&dataset=spiral&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=0&networkShape=8&percTrainData=50&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)

Réglages de départ : jeu `Spiral`, une couche cachée de 8 neurones, activation `ReLU`, `Learning rate` à 0.03.

1. Lancez l'entraînement. À 500 époques, mettez en pause et notez `Test loss`.
2. Ajoutez une deuxième couche cachée et montez-la à 8 neurones. Remettez les poids au hasard, relancez, notez `Test loss` à 500 époques.
3. Ajoutez une troisième couche cachée de 8 neurones. Remettez les poids au hasard, relancez, notez `Test loss` à 500 époques.
4. Si le coût est encore au-dessus de 0,1 : remettez les poids au hasard et relancez. Deux départs différents ne donnent pas la même courbe.

| Couches cachées de 8 neurones | `Test loss` à 500 époques |
|---|---|
| 1 | |
| 2 | |
| 3 | |

**Question 2.** Qu'est-ce qui a fait passer le `Test loss` sous 0,1 ?

- A) baisser le taux d'apprentissage à 0.00001
- B) ajouter des couches cachées
- C) passer l'activation sur `Linear`

## Défi 3 · Provoquer un surapprentissage, puis le corriger

Peu de points d'entraînement, beaucoup de bruit, un réseau large : tout ce qu'il faut pour apprendre par cœur.

[Ouvrir le défi 3](https://playground.tensorflow.org/#activation=tanh&batchSize=10&dataset=circle&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=50&networkShape=8,8&percTrainData=10&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)

Réglages de départ : jeu `Circle`, `Ratio of training to test data` à 10 %, `Noise` à 50, deux couches cachées de 8 neurones, aucune régularisation.

1. Lancez l'entraînement et regardez les deux courbes, en haut à droite : la grise est le coût d'entraînement, la noire le coût de test.
2. À 600 époques, mettez en pause. Notez `Training loss` et `Test loss`.
3. Passez `Regularization` sur `L2` et `Regularization rate` sur `0.03`.
4. Remettez les poids au hasard, relancez. À 600 époques, notez de nouveau les deux coûts.

| | `Training loss` | `Test loss` | Écart |
|---|---|---|---|
| Sans régularisation | | | |
| Avec L2 à 0.03 | | | |

**Question 3.** Avec la régularisation L2, l'écart entre le coût de test et le coût d'entraînement

- A) augmente
- B) diminue
- C) ne change pas

## Pour aller plus loin

- Défi 1 : remplacez `Tanh` par `Linear` avec 3 neurones. Le cercle est-il encore séparé ?
- Défi 2 : passez `Learning rate` à 10. Que devient la courbe du coût ?
- Défi 3 : cochez `Show test data` pour voir les points mis de côté.
