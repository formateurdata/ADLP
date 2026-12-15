"""Démonstration D9, étape 5 : la même API, servie par ONNX Runtime, sans PyTorch.

    uv run uvicorn api:app --port 8001

Ce qui change par rapport à ../api.py : le chargement (ONNX Runtime lit races37.onnx)
et la préparation de la photo (Pillow et NumPy remplacent torchvision).
La route et la réponse sont les mêmes.
"""
import json

import numpy as np
import onnxruntime
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

# au démarrage du serveur, une seule fois
session = onnxruntime.InferenceSession("races37.onnx")
with open("races.json", encoding="utf-8") as f:
    RACES = json.load(f)
with open("especes.json", encoding="utf-8") as f:
    ESPECES = json.load(f)     # l'espèce de chaque race : chat ou chien

MOYENNE = np.array([0.485, 0.456, 0.406], dtype=np.float32)   # ceux d'ImageNet
ECART = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def preparer(photo):
    """Ce que faisait torchvision : Resize(224), CenterCrop(224), ToTensor, Normalize."""
    largeur, hauteur = photo.size
    if largeur < hauteur:     # le petit côté passe à 224 pixels
        largeur, hauteur = 224, int(224 * hauteur / largeur)
    else:
        largeur, hauteur = int(224 * largeur / hauteur), 224
    photo = photo.resize((largeur, hauteur), Image.BILINEAR)
    gauche = int(round((largeur - 224) / 2))   # le carré du centre
    haut = int(round((hauteur - 224) / 2))
    photo = photo.crop((gauche, haut, gauche + 224, haut + 224))
    x = (np.asarray(photo, dtype=np.float32) / 255 - MOYENNE) / ECART
    return x.transpose(2, 0, 1)[np.newaxis]   # une photo, 3 couleurs, 224 x 224


def classer(fichier):
    photo = Image.open(fichier).convert("RGB")
    x = preparer(photo)
    scores = session.run(None, {"image": x})[0][0]
    probas = np.exp(scores - scores.max())     # le softmax
    probas = probas / probas.sum()
    k = int(probas.argmax())
    return ESPECES[k], RACES[k], round(float(probas[k]), 3)


app = FastAPI()


@app.post("/predire")
def predire(image: UploadFile):
    try:
        espece, race, probabilite = classer(image.file)
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Le fichier envoyé n'est pas une image")
    return {"espece": espece, "race": race, "probabilite": probabilite}
