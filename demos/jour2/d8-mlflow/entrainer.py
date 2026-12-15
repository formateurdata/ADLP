"""Démonstration D8 : entraîner le CNN de l'atelier 2 et noter l'essai dans MLflow.

    uv run entrainer.py --nom "remède" --dropout 0.3 --augmentation --epoques 40

Chaque lancement est un essai (un « run ») : ses réglages, ses scores époque par époque
et le modèle entraîné sont rangés dans mlflow.db et dans le dossier mlruns/.
"""
import argparse

import mlflow
import mlflow.pytorch
import torch
from torch import nn

from outils import APPAREIL, charger_jeu, decouper, fr, lots, mesurer

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("chat-chien-atelier-2")

ACTIVATIONS = {"relu": nn.ReLU, "sigmoide": nn.Sigmoid}


def construire_cnn(activation, filtres, dropout):
    """Le CNN de l'atelier 2 : trois blocs convolution, activation, max pooling, puis une couche dense."""
    f1, f2, f3 = filtres
    a = ACTIVATIONS[activation]
    return nn.Sequential(
        nn.Conv2d(3, f1, kernel_size=3), a(), nn.MaxPool2d(2),
        nn.Conv2d(f1, f2, kernel_size=3), a(), nn.MaxPool2d(2),
        nn.Conv2d(f2, f3, kernel_size=3), a(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Dropout(dropout), nn.Linear(f3 * 6 * 6, 1), nn.Sigmoid(),
    ).to(APPAREIL)


def entrainer(nom, activation="relu", filtres=(32, 64, 128), taux=0.001, epoques=20,
              dropout=0.0, augmentation=False):
    jeu = charger_jeu(64)
    parts = decouper(jeu)
    images = jeu["images"].to(APPAREIL)
    etiquettes = jeu["especes"].float().unsqueeze(1).to(APPAREIL)
    donnees = {part: (images[i.to(APPAREIL)], etiquettes[i.to(APPAREIL)]) for part, i in parts.items()}

    torch.manual_seed(0)
    modele = construire_cnn(activation, filtres, dropout)
    cout = nn.BCELoss()
    optimiseur = torch.optim.Adam(modele.parameters(), lr=taux)

    with mlflow.start_run(run_name=nom):
        mlflow.log_params({"activation": activation, "filtres": "-".join(str(f) for f in filtres),
                           "taux": taux, "epoques": epoques, "dropout": dropout, "augmentation": augmentation})
        for epoque in range(1, epoques + 1):
            modele.train()
            for x, y in lots(*donnees["entraînement"], augmenter=augmentation):
                erreur = cout(modele(x), y)
                optimiseur.zero_grad(); erreur.backward(); optimiseur.step()
            for part, cle in (("entraînement", "entrainement"), ("validation", "validation")):
                c, a = mesurer(modele, *donnees[part])
                mlflow.log_metric("cout_" + cle, c, step=epoque)
                mlflow.log_metric("accuracy_" + cle, a, step=epoque)
            print("%s · époque %2d : accuracy de validation %s %%" % (nom, epoque, fr(100 * a, 1)))
        une_photo = (donnees["validation"][0][:1].float() / 255).cpu().numpy()
        mlflow.pytorch.log_model(modele.cpu().eval(), name="modele", input_example=une_photo)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--nom", required=True)
    parser.add_argument("--activation", choices=sorted(ACTIVATIONS), default="relu")
    parser.add_argument("--filtres", type=int, nargs=3, default=[32, 64, 128])
    parser.add_argument("--taux", type=float, default=0.001)
    parser.add_argument("--epoques", type=int, default=20)
    parser.add_argument("--dropout", type=float, default=0.0)
    parser.add_argument("--augmentation", action="store_true")
    r = parser.parse_args()
    entrainer(r.nom, r.activation, tuple(r.filtres), r.taux, r.epoques, r.dropout, r.augmentation)
