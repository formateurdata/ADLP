"""Démonstration D9 : le ResNet18 des 37 races derrière une API web.

    uv run uvicorn api:app --port 8001

Le code des slides, dans l'ordre : le chargement, la préparation, la route.
"""
import torch
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from torchvision import models, transforms

# au démarrage du serveur, une seule fois
fichier = torch.load("races37_resnet18.pt",
                     weights_only=True)
modele = models.resnet18(num_classes=37)
modele.load_state_dict(fichier["poids"])
modele.eval()
RACES = fichier["races"]
ESPECES = fichier["especes"]     # l'espèce de chaque race : chat ou chien

MOYENNE, ECART = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]   # ceux d'ImageNet

preparer = transforms.Compose([
    transforms.Resize(224),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(MOYENNE, ECART)])


def classer(fichier):
    photo = Image.open(fichier).convert("RGB")
    x = preparer(photo).unsqueeze(0)
    with torch.no_grad():
        probas = modele(x).softmax(dim=1)[0]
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
