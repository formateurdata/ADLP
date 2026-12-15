# Démonstration D8 · Suivre ses expériences avec MLflow

## La situation

À l'atelier 2, chaque réponse aux questions a donné un entraînement : une activation, un nombre de filtres, un taux d'apprentissage, un remède.
Quelques jours plus tard, qui se souvient des réglages exacts du meilleur modèle, de ses scores, et du fichier qui va avec ?

MLflow note tout cela à notre place : chaque entraînement devient un essai, avec ses réglages, ses scores époque par époque et le modèle entraîné.

## Ce qu'on va faire

1. Ouvrir l'interface de MLflow : les essais de l'atelier 2 déjà enregistrés
2. Comparer trois essais : leurs réglages et leurs courbes, côte à côte
3. Enregistrer le meilleur dans le registre de modèles : il devient la version 1 du modèle « chat_chien »

La démonstration se fait sur le poste du formateur.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `entrainer.py` | Entraîne le CNN de l'atelier 2 avec les réglages donnés, et note l'essai dans MLflow : `start_run`, `log_params`, `log_metric`, `log_model` |
| `essais.py` | Rejoue les cinq essais de l'atelier 2 : sigmoïde, 2, 4, 8 filtres, taux 1,0, avant remède, remède |
| `outils.py` | Les outils des notebooks : chargement des photos, découpage, lots, mesures |
| `pyproject.toml` | Les dépendances : MLflow, PyTorch, torchvision |

Les essais sont rangés dans `mlflow.db` (réglages, scores, registre) et dans `mlruns/` (les modèles). Les photos préparées sont dans `donnees/` : en 64 × 64 pixels pour les scripts, en 224 × 224 pour le notebook `d8-mlflow.ipynb`.

## Les commandes, dans l'ordre

Depuis ce dossier. Les deux variables coupent l'envoi de statistiques d'usage à MLflow et des messages destinés aux assistants de code.

```bash
export MLFLOW_DISABLE_TELEMETRY=true MLFLOW_DISABLE_AGENT_HINT=1

# Avant la démonstration : les essais de l'atelier 2 (quelques minutes)
uv run essais.py

# Pendant la démonstration : l'interface, sur le port 5050
uv run mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5050
```

Puis ouvrir http://127.0.0.1:5050 dans le navigateur. Le port 5000, celui de MLflow par défaut, est pris par macOS.

Un essai de plus, avec d'autres réglages :

```bash
uv run entrainer.py --nom "64, 128, 256 filtres" --filtres 64 128 256
```

## Dans l'interface

1. **Ouvrir.** En haut à gauche, choisir *Model training*, puis l'expérience `chat-chien-atelier-2`. L'onglet *Runs* liste les cinq essais.
2. **Comparer.** Cocher `question 2 · 2, 4, 8 filtres`, `avant remède` et `remède`, puis *Compare* : réglages et scores côte à côte. Pour les courbes, revenir à *Runs* et choisir la vue en graphiques (deuxième icône) : `accuracy_validation`, `cout_validation`, époque par époque. L'œil devant un essai le masque : masquer `question 3 · taux 1,0`, dont le coût écrase l'échelle.
3. **Enregistrer.** Onglet *Models* de l'expérience, le modèle de l'essai `remède`, bouton *Register model*, nom `chat_chien`. Le registre (*Model registry*, à gauche) affiche la version 1.

## Repartir de zéro

Supprimer `mlflow.db` et `mlruns/`, puis relancer `uv run essais.py`.
