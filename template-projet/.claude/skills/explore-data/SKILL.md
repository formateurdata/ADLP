---
name: explore-data
description: Examine un fichier de données ou un inventaire (CSV, Excel, table) et signale doublons, valeurs manquantes et anomalies. À utiliser avant tout calcul sur un fichier reçu.
---
# Examiner un fichier de données

La demande indique le fichier ou la table à examiner. Si elle ne l'indique pas, demande-le et arrête-toi là.

Tu lis et tu signales. Tu ne corriges pas le fichier et tu n'en crées pas de version nettoyée sans qu'on te le demande.

Reste sur le fichier demandé. Exprime les effets dans ses propres unités : lignes, serveurs, cœurs, utilisateurs. Le calcul des licences et la comparaison avec les droits se font ensuite, avec `/position-licences`.

## 1. Comprendre la structure

- Le format : séparateur et accents pour un CSV ; liste des feuilles, lignes et colonnes masquées pour un classeur Excel. Dis ce que tu as lu et ce que tu as laissé de côté.
- Le nombre de lignes et de colonnes.
- Ce que représente une ligne : un serveur, une installation, un utilisateur.
- La colonne, ou le groupe de colonnes, qui devrait identifier une ligne sans répétition.
- La période couverte par les dates.

Si le fichier est long, compte avec un script ou une requête plutôt qu'à la lecture.

## 2. Chercher les problèmes

- **Doublons** : compare les lignes sur l'identifiant trouvé à l'étape 1, sans tenir compte des majuscules, des espaces et du nom de domaine. `SRV-01` et `srv-01` désignent souvent la même machine. Dis si les autres colonnes sont identiques ou se contredisent.
- **Valeurs manquantes** : sépare ce qui manque de ce qui est sans objet. Une colonne vide pour tous les serveurs d'un produit ne le concerne sans doute pas : dis-le en une phrase. Une case vide alors que les lignes comparables sont remplies est un manque : donne la ligne. « N/A » et « inconnu » comptent comme des cases vides.
- **Dates anciennes** : une ligne collectée longtemps avant les autres décrit peut-être une machine arrêtée.
- **Valeurs suspectes** : zéro, « test », nombre négatif, unité différente des autres lignes.
- **Écritures multiples** : un même produit ou un même environnement écrit de plusieurs façons.

## 3. Répondre

1. **Le fichier en bref** : lignes, colonnes, ce que représente une ligne, période.
2. **Les problèmes**, du plus gênant au moins gênant : les lignes concernées, l'effet chiffré sur le total, la question à poser pour trancher.
3. **Le verdict**, en nommant le calcul visé :
   - exploitable tel quel : aucun problème ne change un total ;
   - exploitable avec réserves : les lignes en cause sont identifiées, le calcul reste possible en les signalant ;
   - à recollecter : l'identifiant ou une colonne nécessaire au calcul manque sur une grande partie du fichier.
4. **Les contrôles sans anomalie**, en une ligne.

Un doublon probable reste une hypothèse tant que personne ne l'a confirmé : présente-le ainsi.

---
Adapté du skill `explore-data` d'Anthropic (dépôt `knowledge-work-plugins`, licence Apache 2.0) : traduit, raccourci, orienté vers les inventaires.
