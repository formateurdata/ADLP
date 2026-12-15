"""Démonstration D9, étape 5 : exporte le ResNet18 des 37 races au format ONNX.

    uv run --with onnx --with onnxscript exporter_onnx.py

Écrit onnx/races37.onnx (les calculs et les poids), onnx/races.json (la liste des races)
et onnx/especes.json (l'espèce de chaque race), lus par l'API du dossier onnx/, qui tourne sans PyTorch.
Les deux bibliothèques en plus servent à l'export seul : l'environnement de l'API PyTorch
garde sa taille.
"""
import json
import time

import torch
from torchvision import models

fichier = torch.load("races37_resnet18.pt", weights_only=True)
modele = models.resnet18(num_classes=37)
modele.load_state_dict(fichier["poids"])
modele.eval()

debut = time.time()
# le code de la slide ; verbose=False tait le détail des étapes de l'export
une_photo = torch.randn(1, 3, 224, 224)
torch.onnx.export(modele, (une_photo,), "onnx/races37.onnx",
                  input_names=["image"],
                  external_data=False,
                  verbose=False)
print("Export en %.1f s : onnx/races37.onnx" % (time.time() - debut))

for nom in ("races", "especes"):
    with open("onnx/%s.json" % nom, "w", encoding="utf-8") as f:
        json.dump(fichier[nom], f, ensure_ascii=False, indent=1)
print("onnx/races.json et onnx/especes.json :", len(fichier["races"]), "races")
