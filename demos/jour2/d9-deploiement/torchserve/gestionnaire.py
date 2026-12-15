"""Le gestionnaire de l'archive : prépare la photo comme à l'entraînement et met la réponse en forme.

Il reprend le gestionnaire de classification d'images fourni par TorchServe. Deux choses changent,
pour être les mêmes que dans api.py : la préparation de la photo, et la réponse (espèce, race, probabilité).
"""
import json
import os

from torchvision import transforms
from ts.torch_handler.image_classifier import ImageClassifier


class Gestionnaire(ImageClassifier):
    topk = 1   # la race la plus probable

    image_processing = transforms.Compose([
        transforms.Resize(224),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

    def initialize(self, context):
        """Au chargement du modèle : lit aussi l'espèce de chaque race, rangée dans l'archive."""
        super().initialize(context)
        with open(os.path.join(context.system_properties["model_dir"], "especes.json"), encoding="utf-8") as f:
            self.especes = json.load(f)

    def postprocess(self, data):
        """TorchServe donne {race: probabilité} pour chaque photo ; on répond comme api.py."""
        reponses = []
        for prediction in super().postprocess(data):
            race, probabilite = next(iter(prediction.items()))
            reponses.append({"espece": self.especes[race], "race": race, "probabilite": round(probabilite, 3)})
        return reponses
