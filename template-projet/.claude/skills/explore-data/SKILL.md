---
name: explore-data
description: Examine un fichier de données ou un inventaire (CSV, Excel, table) et signale doublons, valeurs manquantes et anomalies. À utiliser avant tout calcul sur un fichier reçu.
---
# Examiner un fichier de données

La demande indique le fichier ou la table à examiner. Si elle ne l'indique pas, demande-le et arrête-toi là.

Tu lis et tu signales. Tu ne corriges pas le fichier et tu n'en crées pas de version nettoyée sans qu'on te le demande.

## 1. Comprendre la structure

- Le nombre de lignes et de colonnes.
- Ce que représente une ligne : un serveur, une installation, un utilisateur.
- La colonne, ou le groupe de colonnes, qui devrait identifier une ligne sans répétition.
- La période couverte par les dates.

Si le fichier est long, compte avec un script ou une requête plutôt qu'à la lecture.

## 2. Chercher les problèmes

- **Doublons** : compare aussi sans tenir compte des majuscules, des espaces et du nom de domaine. `SRV-01` et `srv-01` désignent souvent la même machine.
- **Valeurs manquantes** : donne les lignes concernées, pas seulement un pourcentage.
- **Dates anciennes** : une ligne collectée longtemps avant les autres décrit peut-être une machine arrêtée.
- **Valeurs suspectes** : zéro, « N/A », « test », nombre négatif, unité différente des autres lignes.
- **Écritures multiples** : un même produit ou un même environnement écrit de plusieurs façons.

## 3. Répondre

1. **Le fichier en bref** : lignes, colonnes, ce que représente une ligne, période.
2. **Les problèmes**, du plus gênant au moins gênant : les lignes concernées, ce que cela fausse, la question à poser pour trancher.
3. **Le verdict** : exploitable tel quel, exploitable avec réserves, ou à recollecter.

Un doublon probable reste une hypothèse tant que personne ne l'a confirmé : présente-le ainsi.

---
Adapté du skill `explore-data` d'Anthropic (dépôt `knowledge-work-plugins`, licence Apache 2.0) : traduit, raccourci, orienté vers les inventaires.
