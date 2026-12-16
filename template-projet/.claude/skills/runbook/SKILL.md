---
name: runbook
description: Transforme une procédure technique ou des notes en mode opératoire pas à pas, avec contrôles et retour arrière. À utiliser pour une installation, une collecte ou une mise à jour.
---
# Rédiger un mode opératoire

La demande décrit la procédure, ou cite des notes à mettre en forme. Le lecteur est un collègue qui ne l'a jamais faite.

## Les règles

- Une étape contient une seule action, avec la commande exacte ou le chemin exact dans l'interface.
- Chaque étape dit ce qu'on doit voir ensuite, et quoi faire si on ne le voit pas.
- N'invente ni commande, ni chemin, ni version, ni contact. Écris `[À COMPLÉTER : ...]` et reprends ces manques à la fin.
- Ne recopie jamais un mot de passe ou une clé : indique où les trouver.
- Signale avant l'étape, et non après, toute action qui coupe un service ou ne s'annule pas.

## La forme

```markdown
# [Nom de la procédure]

**À quoi elle sert :** une phrase
**Quand la lancer :** l'événement ou la fréquence

## Avant de commencer
- [ ] accès, outils et informations nécessaires

## Étapes
### 1. [Action]
[commande ou geste exact]
- Attendu : ...
- Sinon : ...

## Contrôle final
- [ ] ce qui prouve que la procédure a réussi

## Retour arrière
comment revenir à l'état de départ, ou « impossible après l'étape N »

## Pannes connues
le symptôme, la cause probable, ce qu'il faut faire
```

Termine ta réponse par la liste des `[À COMPLÉTER]`. Rappelle que la procédure reste à tester par quelqu'un qui ne la connaît pas.

---
Adapté du skill `runbook` d'Anthropic (dépôt `knowledge-work-plugins`, licence Apache 2.0) : traduit et raccourci.
