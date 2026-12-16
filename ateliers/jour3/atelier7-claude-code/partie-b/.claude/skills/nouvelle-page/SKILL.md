---
description: Ajoute une page à l'application web, avec sa route, son gabarit et un lien depuis l'accueil
argument-hint: <nom> <description>
disable-model-invocation: true
---
# Ajouter une page à l'application

Ajoute la page « $0 » à l'application web, à l'adresse `/$0`.
Elle affiche : $1

## Avant d'écrire

Lis `app/app.py` et `app/templates/index.html` : la nouvelle page doit ressembler à ce qui existe.

## Ce que tu crées

1. Une route `/$0` dans `app/app.py`, placée après les routes existantes.
2. Un gabarit `app/templates/$0.html`, sur le modèle de `index.html` : même en-tête, mêmes styles, un titre clair.
3. Un lien vers la page dans `index.html`, au-dessus du pied de page.

## Les règles à suivre

- Tout le texte affiché est en français, en phrases courtes, pour une personne qui ne connaît pas le code.
- N'écris que des informations que tu peux vérifier dans le code du projet. Si une information manque, ne l'invente pas : signale-le à la fin.
- Ne modifie pas le dossier `api/`, ni le fonctionnement des pages existantes.
- N'ajoute aucune bibliothèque.

## Vérifier

L'application tourne déjà sur le port 5001 et se recharge seule : ne la relance pas.

1. Ouvre http://localhost:5001/$0 avec curl : la page répond et affiche son titre.
2. Ouvre http://localhost:5001 avec curl : le lien vers la nouvelle page est présent.

Si une vérification échoue, corrige et recommence. Si tu ne peux pas la lancer, dis-le.

## Pour finir

Résume en quelques lignes : les fichiers modifiés, le résultat des deux vérifications, et les informations qui manquaient.
