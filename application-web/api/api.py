"""Atelier 4 : le ResNet18 des 37 races derrière une API web.

Répondez aux trois questions, puis démarrez l'API depuis ce dossier :

    uv run uvicorn api:app --port 8000

Chaque question porte sur une ligne avec ___ : remplacez ___ par l'une des trois
propositions écrites juste au-dessus, recopiée telle quelle.
"""
import torch
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
from torchvision import models, transforms

MOYENNE, ECART = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]   # ceux d'ImageNet

preparer = transforms.Compose([
    transforms.Resize(224),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(MOYENNE, ECART)])


def charger_modele():
    """Lit le fichier du modèle et rend le ResNet18 prêt à prédire."""
    fichier = torch.load("races37_resnet18.pt", weights_only=True)
    reseau = models.resnet18(num_classes=37)
    reseau.load_state_dict(fichier["poids"])

    # Question 3 : le mode du réseau. Remplacez ___ par l'une des propositions :
    #   A.  eval
    #   B.  train
    #   C.  cpu
    reseau.eval()

    return reseau


# au démarrage du serveur, une seule fois
MODELE = charger_modele()
FICHIER = torch.load("races37_resnet18.pt", weights_only=True)
RACES = FICHIER["races"]
ESPECES = FICHIER["especes"]     # l'espèce de chaque race : chat ou chien
print("Modèle chargé :", len(RACES), "races")


def classer(modele, fichier):
    photo = Image.open(fichier).convert("RGB")
    x = preparer(photo).unsqueeze(0)
    with torch.no_grad():
        probas = modele(x).softmax(dim=1)[0]
    k = int(probas.argmax())
    return ESPECES[k], RACES[k], round(float(probas[k]), 3)


app = FastAPI()


# Question 1 : la méthode de la route. Remplacez ___ par l'une des propositions :
#   A.  get
#   B.  post
#   C.  put
@app.post("/predire")
def predire(image: UploadFile):

    # Question 2 : le modèle qui répond. Remplacez ___ par l'une des propositions :
    #   A.  MODELE
    #   B.  charger_modele()
    #   C.  models.resnet18(num_classes=37)
    modele = MODELE

    try:
        espece, race, probabilite = classer(modele, image.file)
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Le fichier envoyé n'est pas une image")
    return {"espece": espece, "race": race, "probabilite": probabilite}
