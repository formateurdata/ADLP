# Application web de prédiction

## Commandes
- Lancer l'API : cd api && uv run uvicorn api:app --port 8000
- Lancer l'application : cd app && uv run app.py (port 5001)
- L'application appelle l'API : http://localhost:8000/predire

## Conventions
- Tout le texte affiché est en français
- Une page : une route dans app/app.py, un gabarit dans app/templates/

## Interdits
- Ne pas changer l'adresse de l'API sans demander
