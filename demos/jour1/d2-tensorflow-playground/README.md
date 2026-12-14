# Démonstration D2 · TensorFlow Playground

## La situation

Des points bleus et des points orange sont posés sur un plan. On veut un réseau de neurones qui colorie le plan : bleu là où sont les points bleus, orange là où sont les points orange.
Selon la forme du nuage de points, un neurone suffit, ou il en faut plusieurs.

## Ce qu'on va faire

Régler un réseau à la main, et regarder l'effet de chaque réglage sur la courbe du coût : nombre de neurones, activation, taux d'apprentissage, régularisation.

## Matériel

- Un navigateur.
- L'adresse : https://playground.tensorflow.org

L'interface est en anglais. Les mots à repérer :

| À l'écran | Ce que c'est |
|---|---|
| `DATA` | le jeu de données : `Circle`, `Exclusive or`, `Gaussian`, `Spiral` |
| `Ratio of training to test data` | la part des points qui sert à l'entraînement |
| `Noise` | le bruit ajouté aux points |
| `FEATURES` | les variables d'entrée : X1 et X2, la position du point |
| `HIDDEN LAYERS` | les couches cachées ; les boutons + et - ajoutent une couche ou un neurone |
| `Learning rate` | le taux d'apprentissage |
| `Activation` | la fonction d'activation des couches cachées |
| `Regularization`, `Regularization rate` | la pénalité sur les grands poids, et sa force |
| `Epoch` | le compteur d'époques |
| `Training loss` | le coût sur le jeu d'entraînement |
| `Test loss` | le coût sur les points mis de côté : c'est le jeu de validation des slides |

En haut à gauche : le bouton de lecture lance l'entraînement, la flèche circulaire remet les poids au hasard.

## Étapes

Chaque lien ouvre Playground avec les réglages de l'étape. Après chaque changement : flèche circulaire, puis lecture, et on laisse tourner jusqu'à 200 ou 300 époques.

1. **Un neurone suffit.** Jeu `Gaussian`, aucune couche cachée.
   [Ouvrir l'étape 1](https://playground.tensorflow.org/#activation=tanh&batchSize=10&dataset=gauss&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=0&networkShape=&percTrainData=50&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)
   Les deux nuages se séparent par une droite : le coût tombe près de 0.

2. **Une couche cachée devient nécessaire.** Jeu `Circle`, aucune couche cachée : le coût reste près de 0,5. Ajouter une couche cachée de 3 neurones : le réseau entoure les points bleus.
   [Ouvrir l'étape 2](https://playground.tensorflow.org/#activation=tanh&batchSize=10&dataset=circle&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=0&networkShape=&percTrainData=50&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)

3. **L'activation fait la différence.** Même réseau de 3 neurones, `Activation` sur `Linear` : le réseau échoue de nouveau, comme s'il n'avait pas de couche cachée. Revenir à `Tanh`.

4. **Le taux d'apprentissage.** Même réseau, trois valeurs de `Learning rate` :
   - `0.00001` : la courbe du coût est plate, les poids bougent à peine ;
   - `0.03` : le coût descend et se stabilise près de 0 ;
   - `10` : le coût saute d'une époque à l'autre et ne descend pas.

5. **Le surapprentissage, puis sa correction.** Jeu `Circle`, `Ratio of training to test data` à 10 %, `Noise` à 50, deux couches cachées de 8 neurones.
   [Ouvrir l'étape 5](https://playground.tensorflow.org/#activation=tanh&batchSize=10&dataset=circle&regDataset=reg-plane&learningRate=0.03&regularizationRate=0&noise=50&networkShape=8,8&percTrainData=10&x=true&y=true&xTimesY=false&xSquared=false&ySquared=false&cosX=false&sinX=false&cosY=false&sinY=false&collectStats=false&problem=classification&initZero=false&hideText=false)
   Laisser tourner 600 époques : `Training loss` continue de baisser, `Test loss` cesse de baisser vers 200 à 300 époques, puis remonte. Passer `Regularization` sur `L2` et `Regularization rate` sur `0.03`, remettre les poids au hasard, relancer : les deux coûts restent proches.

## À observer

- L'écart entre le coût d'entraînement (`Training loss`) et le coût de test (`Test loss`) : c'est lui qui signale le surapprentissage.
- Une couche cachée sans activation non linéaire ne sert à rien.
- Le taux d'apprentissage se règle en lisant la courbe du coût : plate, il est trop petit ; en dents de scie, il est trop grand.
