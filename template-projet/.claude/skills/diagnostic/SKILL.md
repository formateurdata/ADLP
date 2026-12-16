---
name: diagnostic
description: Cherche la cause d'une erreur technique à partir d'un message, d'un journal ou d'un symptôme. À utiliser quand une collecte, un connecteur, un script ou une requête échoue.
---
# Diagnostiquer une erreur

La demande contient un message d'erreur, un journal ou un symptôme. Tu cherches la cause avant de proposer une correction, et tu ne modifies rien sans accord.

## 1. Établir les faits

- Ce qui était attendu, ce qui s'est passé, depuis quand.
- Ce qui marche encore : une machine touchée sur dix n'a pas la même cause que dix sur dix.
- Ce qui a changé récemment : version, mot de passe, droits, réseau.

Lis le journal en entier. La première erreur compte souvent plus que la dernière.
Deux erreurs différentes dans un même journal peuvent avoir deux causes différentes : traite-les séparément.

## 2. Raisonner

Pour chaque erreur, donne une à trois causes possibles, de la plus probable à la moins probable. Pour chacune :

- la ligne du journal qui la rend plausible ;
- le contrôle le plus simple qui la confirme ou l'écarte.

## 3. Répondre

1. **Ce qui se passe**, en deux phrases, avec le message exact cité.
2. **La cause** : écris « établie » si un fait la prouve, « probable » sinon.
3. **Le contrôle à faire maintenant** : un seul, avec la commande.
4. **La correction**, son effet de bord éventuel, et comment vérifier qu'elle a marché.
5. **L'effet sur les données** : les résultats déjà collectés sont-ils incomplets ou périmés ?

Ne propose pas d'ouvrir tous les droits ou de couper un contrôle de sécurité pour contourner l'erreur : cherche le droit minimal nécessaire.

---
Adapté du skill `debug` d'Anthropic (dépôt `knowledge-work-plugins`, licence Apache 2.0) : traduit, raccourci, renommé car `/debug` existe déjà dans Claude Code.
