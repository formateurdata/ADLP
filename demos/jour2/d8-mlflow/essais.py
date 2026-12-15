"""Démonstration D8 : rejoue les essais de l'atelier 2 et les note dans MLflow.

    uv run essais.py

À lancer avant la démonstration. Une réponse aux questions de l'atelier 2 donne un essai.
"""
from entrainer import entrainer

ESSAIS = [
    {"nom": "question 1 · sigmoïde", "activation": "sigmoide"},
    {"nom": "question 2 · 2, 4, 8 filtres", "filtres": (2, 4, 8)},
    {"nom": "question 3 · taux 1,0", "taux": 1.0},
    {"nom": "avant remède"},
    {"nom": "remède", "dropout": 0.3, "augmentation": True, "epoques": 40},
]

for essai in ESSAIS:
    entrainer(**essai)
