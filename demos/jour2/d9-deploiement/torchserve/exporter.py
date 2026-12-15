"""Prépare les pièces de l'archive TorchServe à partir du fichier du modèle.

    uv run exporter.py

Écrit poids.pt (les poids seuls), index_to_name.json (le numéro de chaque race et son nom)
et especes.json (le nom de chaque race et son espèce).
"""
import json

import torch

fichier = torch.load("../races37_resnet18.pt", weights_only=True)
torch.save(fichier["poids"], "poids.pt")
with open("index_to_name.json", "w", encoding="utf-8") as f:
    json.dump({str(k): race for k, race in enumerate(fichier["races"])}, f, ensure_ascii=False, indent=1)
with open("especes.json", "w", encoding="utf-8") as f:
    json.dump(dict(zip(fichier["races"], fichier["especes"])), f, ensure_ascii=False, indent=1)
print("poids.pt, index_to_name.json et especes.json écrits :", len(fichier["races"]), "races")
