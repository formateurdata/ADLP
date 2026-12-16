---
name: write-query
description: Écrit une requête SQL lisible à partir d'une demande en français, pour Oracle, PostgreSQL, SQL Server ou autre. À utiliser pour interroger une base ou un inventaire.
---
# Écrire une requête SQL

La demande décrit les données voulues. Les requêtes produites lisent les données : n'écris ni modification, ni suppression, sauf demande explicite.

## 1. Avant d'écrire

- **La base** : si ni la demande ni le projet ne disent laquelle, pose la question.
- **Les tables** : cherche leur définition dans le projet (fichiers `.sql`, documentation). N'invente aucun nom de table ou de colonne. S'il en manque, demande-les.
- **Le résultat** : colonnes attendues, filtres, regroupements, ordre.

## 2. En écrivant

- Nomme les colonnes utiles, jamais `SELECT *`.
- Découpe une requête longue en étapes nommées avec `WITH`.
- Filtre au plus tôt.
- Vérifie qu'une jointure ne multiplie pas les lignes avant de faire une somme.
- Commente le pourquoi d'un filtre qui ne va pas de soi.

## 3. Si la base est Oracle

- Limiter les lignes : `FETCH FIRST 10 ROWS ONLY` à partir de la version 12c. Avant, `ROWNUM` autour d'une sous-requête triée.
- Une chaîne vide vaut `NULL` : `colonne = ''` ne renvoie jamais rien, écris `colonne IS NULL`.
- Remplacer une valeur absente : `NVL` ou `COALESCE`.
- Dates : `DATE '2026-01-31'` plutôt qu'une chaîne convertie implicitement. Le type `DATE` contient aussi l'heure.
- Valeurs fournies par un programme : variables liées (`:nom`), jamais de texte collé dans la requête.
- **Licences** : les vues `DBA_HIST_*` et `V$ACTIVE_SESSION_HISTORY` relèvent du Diagnostics Pack, une option payante. Ne les utilise pas sans avoir signalé ce point et reçu un accord.

## 4. Répondre

1. La requête complète, dans un bloc SQL.
2. Ce que fait chaque étape, en une phrase.
3. Ce que tu as supposé, et la façon de vérifier le résultat sur un petit cas connu.

Si tu n'as pas exécuté la requête, dis-le.

---
Adapté du skill `write-query` d'Anthropic (dépôt `knowledge-work-plugins`, licence Apache 2.0) : traduit, raccourci, partie Oracle ajoutée.
