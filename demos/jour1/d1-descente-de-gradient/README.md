# Démonstration D1 · Comment un modèle apprend

## La situation

On a huit points. Pour chacun, on connaît x et y. Quand x augmente, y augmente, presque en ligne droite.
On veut prédire y pour un x que l'on n'a jamais vu. Personne ne donne la droite : le modèle la cherche seul, en partant d'une droite au hasard, qu'il corrige pas à pas.

## Ce qu'on va faire

Suivre, dessin après dessin, la recherche de la meilleure droite : donner une note à une droite (le coût), puis faire baisser cette note par la descente de gradient.

## Le fichier

`comment-un-modele-apprend.excalidraw` : un tableau blanc de dix vues numérotées. Il s'ouvre dans VS Code avec l'extension Excalidraw, ou sur https://excalidraw.com en glissant le fichier dans la page.

## Étapes

1. **Les données.** Huit points, huit exemples. Un exemple : x = 5, y = 9,2.
2. **La question.** Pour un nouveau x, quel y ? On cherche une droite `y = w × x + b`. Elle a deux paramètres : w, la pente, et b, la hauteur en x = 0.
3. **Deux droites au hasard.** A et B traversent toutes deux le nuage. À l'œil, impossible de dire laquelle est la meilleure.
4. **La fonction de coût.** Le coût d'une droite est la moyenne des écarts au carré entre les points et la droite. A : 0,78. B : 0,50.
5. **Le départ.** Une droite horizontale, y = 7,74. À droite, le coût pour chaque valeur de w : une parabole. Le gradient est la pente de cette parabole au point où l'on se trouve.
6. **Itération 1.** `nouveau w = w - LR × gradient`, avec un taux d'apprentissage (LR) de 0,05. w passe de 0 à 0,79.
7. **Itération 2.** Même formule, avec le gradient du nouveau point. w passe à 1,16.
8. **Itération 3.** w passe à 1,34. Les pas raccourcissent.
9. **Itération 10.** Le gradient est presque nul, w ne bouge plus : y = 1,50 x + 1,00.
10. **Le taux d'apprentissage.** Le même départ avec un LR de 0,001, puis de 0,2.

## À observer

- Le coût baisse à chaque itération : 12,08, puis 2,94, 0,88, 0,42, et 0,28 au creux de la parabole.
- Plus on approche du creux, plus le gradient est faible, et plus le pas est court.
- Avec un LR de 0,001, le coût baisse encore, mais il faut 428 itérations pour atteindre le creux, contre 7 avec 0,05.
- Avec un LR de 0,2, chaque pas saute par-dessus le creux : le coût monte, de 12,1 à 14,6, puis 17,6.

## Un réglage propre à ce dessin

Pour que le coût se dessine comme une parabole, on ne règle qu'un seul paramètre, w : la droite pivote autour du centre du nuage, et b s'en déduit. Avec deux paramètres libres, le coût serait une cuvette. Toutes les valeurs du dessin sont calculées sur les huit points.
