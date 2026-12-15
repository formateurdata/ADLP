"""Utilitaire de la démonstration D7 : ce qui n'est pas le sujet du notebook.

Le chargement des photos et des deux modèles, le calcul de Grad-CAM et l'affichage des cartes.
Fabriqué par les scripts de formateur/outils/ à partir de outils_notebooks.py."""
import os, time, random
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
from PIL import Image
from torchvision.datasets import OxfordIIITPet

BLEU, MARINE, BLEU_MOYEN, GRIS = "#1674DC", "#0C1A37", "#7FB2EE", "#56627A"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 90})

if torch.cuda.is_available():
    APPAREIL = "cuda"
    print("Calcul sur le GPU :", torch.cuda.get_device_name(0))
elif torch.backends.mps.is_available():
    APPAREIL = "mps"
    print("Calcul sur le processeur graphique de ce poste")
else:
    APPAREIL = "cpu"
    print("ATTENTION : aucun GPU. Menu Exécution > Modifier le type d'exécution > GPU T4,")
    print("puis relancez cette cellule. Sans GPU, chaque entraînement dure plus de dix minutes.")


def fr(valeur, decimales=3):
    """Un nombre écrit à la française : 0,523."""
    return ("%.*f" % (decimales, valeur)).replace(".", ",")


def charger_jeu(taille=64, dossier="donnees"):
    """Télécharge Oxford-IIIT Pet au premier appel, redimensionne chaque photo une seule fois
    et garde tout en mémoire : les entraînements suivants démarrent tout de suite."""
    cache = os.path.join(dossier, "cache-%d.pt" % taille)
    if os.path.exists(cache):
        return torch.load(cache, weights_only=True)
    debut = time.time()
    officiel = OxfordIIITPet(dossier, split="trainval", download=True)
    base = os.path.join(dossier, "oxford-iiit-pet")
    noms, races, especes = [], [], []
    for fichier in ("trainval.txt", "test.txt"):
        for ligne in open(os.path.join(base, "annotations", fichier)):
            nom, race, espece, _ = ligne.split()
            noms.append(nom); races.append(int(race) - 1); especes.append(int(espece) - 1)
    images = torch.empty((len(noms), 3, taille, taille), dtype=torch.uint8)
    for i, nom in enumerate(noms):
        photo = Image.open(os.path.join(base, "images", nom + ".jpg"))
        photo.draft("RGB", (2 * taille, 2 * taille))
        photo = photo.convert("RGB")
        largeur, hauteur = photo.size
        echelle = taille / min(largeur, hauteur)
        photo = photo.resize((max(taille, round(largeur * echelle)), max(taille, round(hauteur * echelle))),
                             Image.BILINEAR)
        largeur, hauteur = photo.size
        gauche, haut = (largeur - taille) // 2, (hauteur - taille) // 2
        photo = photo.crop((gauche, haut, gauche + taille, haut + taille))
        images[i] = torch.from_numpy(np.asarray(photo).copy()).permute(2, 0, 1)
        if (i + 1) % 2000 == 0:
            print("  %d photos préparées" % (i + 1))
    jeu = {"images": images, "races": torch.tensor(races), "especes": torch.tensor(especes),
           "noms_races": list(officiel.classes), "taille": taille}
    torch.save(jeu, cache)
    print("Jeu prêt : %d photos de %d × %d pixels, en %d s" % (len(noms), taille, taille, time.time() - debut))
    return jeu


def decouper(jeu, graine=42):
    """Trois jeux qui ne se mélangent jamais : 70 % entraînement, 15 % validation, 15 % test.
    Chaque race garde la même part dans les trois."""
    hasard = random.Random(graine)
    par_race = {}
    for i, race in enumerate(jeu["races"].tolist()):
        par_race.setdefault(race, []).append(i)
    parts = {"entraînement": [], "validation": [], "test": []}
    for race in sorted(par_race):
        indices = par_race[race]
        hasard.shuffle(indices)
        n = len(indices); a, b = round(0.70 * n), round(0.85 * n)
        parts["entraînement"] += indices[:a]; parts["validation"] += indices[a:b]; parts["test"] += indices[b:]
    return {nom: torch.tensor(indices) for nom, indices in parts.items()}


def montrer_photos(jeu, indices=None, legendes=None, colonnes=8, titre=None):
    """Affiche des photos du jeu avec leur étiquette."""
    if indices is None:
        hasard = random.Random(1)
        indices = hasard.sample(range(len(jeu["images"])), 16)
    lignes = (len(indices) + colonnes - 1) // colonnes
    figure, axes = plt.subplots(lignes, colonnes, figsize=(1.6 * colonnes, 1.9 * lignes))
    axes = np.atleast_1d(axes).ravel()
    for axe in axes:
        axe.axis("off")
    for k, i in enumerate(indices):
        axes[k].imshow(jeu["images"][int(i)].permute(1, 2, 0).cpu().numpy())
        if legendes is not None:
            texte = legendes[k]
        else:
            texte = "%s\n%s" % (("chat", "chien")[int(jeu["especes"][int(i)])], jeu["noms_races"][int(jeu["races"][int(i)])])
        axes[k].set_title(texte, fontsize=8, color=MARINE)
    if titre:
        figure.suptitle(titre, fontsize=11, color=MARINE)
    plt.tight_layout(); plt.show()


def compter(jeu, parts=None):
    """Compte les chats et les chiens, dans tout le jeu puis dans chaque part."""
    def ligne(nom, especes):
        n = len(especes); chiens = int(especes.sum()); chats = n - chiens
        print("%-14s %5d photos : %5d chats, %5d chiens, soit %s %% de chiens"
              % (nom, n, chats, chiens, fr(100 * chiens / n, 1)))
    ligne("jeu complet", jeu["especes"])
    if parts:
        for nom, indices in parts.items():
            ligne(nom, jeu["especes"][indices])


def echantillon(parts, donnees, part="test", combien=8, graine=3):
    """Quelques photos tirées au hasard dans une part : leurs indices, leurs images, leurs étiquettes."""
    tirage = torch.randperm(len(parts[part]), generator=torch.Generator().manual_seed(graine))[:combien]
    images, etiquettes = donnees[part]
    return parts[part][tirage], images[tirage.to(images.device)], etiquettes[tirage.to(images.device)]


def lots(images, etiquettes, taille_lot=64, melanger=True, augmenter=False):
    """Sert les images lot par lot. Les valeurs des pixels arrivent entre 0 et 1."""
    n = len(images)
    ordre = torch.randperm(n) if melanger else torch.arange(n)
    ordre = ordre.to(images.device)
    for debut in range(0, n, taille_lot):
        i = ordre[debut:debut + taille_lot]
        x = images[i]
        if x.dtype == torch.uint8:
            x = x.float() / 255
        if augmenter:
            x = augmenter_lot(x)
        yield x, etiquettes[i]


def augmenter_lot(x):
    """Augmentation de données : miroir, recadrage, légère rotation, luminosité.
    Chaque image du lot reçoit sa propre transformation, tirée au hasard."""
    n, appareil = len(x), x.device
    angle = (torch.rand(n, device=appareil) - 0.5) * 0.4
    zoom = 0.8 + 0.2 * torch.rand(n, device=appareil)
    miroir = torch.where(torch.rand(n, device=appareil) < 0.5, -1.0, 1.0)
    dx = (torch.rand(n, device=appareil) - 0.5) * 0.2
    dy = (torch.rand(n, device=appareil) - 0.5) * 0.2
    cos, sin = torch.cos(angle) * zoom, torch.sin(angle) * zoom
    theta = torch.stack([torch.stack([cos * miroir, -sin, dx], 1), torch.stack([sin * miroir, cos, dy], 1)], 1)
    grille = F.affine_grid(theta, list(x.shape), align_corners=False)
    x = F.grid_sample(x, grille, mode="bilinear", padding_mode="zeros", align_corners=False)
    lumiere = 0.8 + 0.4 * torch.rand(n, 1, 1, 1, device=appareil)
    return (x * lumiere).clamp(0, 1)


def mesurer(modele, images, etiquettes, preparer=None):
    """Coût moyen et accuracy du modèle sur un jeu, sans toucher à ses poids."""
    en_entrainement = modele.training
    modele.eval()
    cout_total, bons = 0.0, 0
    with torch.no_grad():
        for x, y in lots(images, etiquettes, 256, melanger=False):
            if preparer:
                x = preparer(x)
            sortie = modele(x)
            if y.dtype == torch.float32:      # deux classes : une probabilité
                cout_total += F.binary_cross_entropy(sortie, y, reduction="sum").item()
                bons += ((sortie > 0.5) == (y > 0.5)).sum().item()
            else:                             # plusieurs classes : un score par classe
                cout_total += F.cross_entropy(sortie, y, reduction="sum").item()
                bons += (sortie.argmax(1) == y).sum().item()
    modele.train(en_entrainement)
    return cout_total / len(images), bons / len(images)


class Suivi:
    """Note, époque après époque, le coût et l'accuracy sur l'entraînement et sur la validation."""

    def __init__(self, donnees, nom="", preparer=None, reference=None):
        self.donnees, self.nom, self.preparer, self.reference = donnees, nom, preparer, reference
        self.cout = {"entraînement": [], "validation": []}
        self.accuracy = {"entraînement": [], "validation": []}
        self.debut = time.time()

    def noter(self, modele):
        for part in ("entraînement", "validation"):
            c, a = mesurer(modele, *self.donnees[part], preparer=self.preparer)
            self.cout[part].append(c); self.accuracy[part].append(a)
        print("époque %2d   entraînement : coût %s, accuracy %s %%   |   validation : coût %s, accuracy %s %%"
              % (len(self.cout["validation"]), fr(self.cout["entraînement"][-1]),
                 fr(100 * self.accuracy["entraînement"][-1], 1), fr(self.cout["validation"][-1]),
                 fr(100 * self.accuracy["validation"][-1], 1)))

    def bilan(self):
        print("Entraînement terminé en %d s. Accuracy de validation : %s %%"
              % (time.time() - self.debut, fr(100 * self.accuracy["validation"][-1], 1)))

    def tracer(self, titre=None):
        tracer_suivis([self], titre)


def tracer_suivis(suivis, titre=None):
    """Courbes du coût et de l'accuracy. Entraînement en bleu, validation en marine.
    Avec deux suivis, le second est tracé en pointillés."""
    figure, (axe_cout, axe_acc) = plt.subplots(1, 2, figsize=(11, 3.6))
    for k, suivi in enumerate(suivis):
        style = "-" if k == 0 else "--"
        epoques = range(1, len(suivi.cout["validation"]) + 1)
        suffixe = " (%s)" % suivi.nom if suivi.nom and len(suivis) > 1 else ""
        for part, couleur in (("entraînement", BLEU), ("validation", MARINE)):
            axe_cout.plot(epoques, suivi.cout[part], style, color=couleur, label=part + suffixe)
            axe_acc.plot(epoques, [100 * a for a in suivi.accuracy[part]], style, color=couleur, label=part + suffixe)
    reference = suivis[0].reference
    if reference:
        axe_acc.axhline(100 * reference[1], color=GRIS, linestyle=":", label=reference[0])
    axe_cout.set_title("Coût", color=MARINE); axe_acc.set_title("Accuracy (%)", color=MARINE)
    for axe in (axe_cout, axe_acc):
        axe.set_xlabel("époque"); axe.legend(fontsize=8, frameon=False)
    if titre:
        figure.suptitle(titre, fontsize=11, color=MARINE)
    plt.tight_layout(); plt.show()


def decrire(modele, entree):
    """Fait traverser le modèle à un lot et affiche la forme du tenseur après chaque couche."""
    x = entree
    print("%-12s %s" % ("entrée", tuple(x.shape)))
    with torch.no_grad():
        for couche in modele:
            x = couche(x)
            print("%-12s %s" % (type(couche).__name__, tuple(x.shape)))
    print("Poids à apprendre : %s" % format(sum(p.numel() for p in modele.parameters()), ",").replace(",", " "))


class ReponseManquante(Exception):
    """Arrête la cellule avec un message d'une ligne, sans trace d'erreur."""

    def _render_traceback_(self):
        return [str(self)]


from torchvision import models

MOYENNE = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
ECART = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
PHOTOS = os.path.join("donnees", "oxford-iiit-pet", "images")


def telecharger_photos(dossier="donnees"):
    """Télécharge Oxford-IIIT Pet au premier appel. Les photos restent dans leur taille d'origine."""
    OxfordIIITPet(dossier, split="trainval", download=True)
    print("Photos prêtes dans", PHOTOS)


def ouvrir(nom, taille, rapide=True):
    """Une photo réduite puis recadrée au centre en carré, comme au chargement du jeu."""
    photo = Image.open(os.path.join(PHOTOS, nom + ".jpg"))
    if rapide:
        photo.draft("RGB", (2 * taille, 2 * taille))
    photo = photo.convert("RGB")
    largeur, hauteur = photo.size
    echelle = taille / min(largeur, hauteur)
    photo = photo.resize((max(taille, round(largeur * echelle)), max(taille, round(hauteur * echelle))),
                         Image.BILINEAR)
    largeur, hauteur = photo.size
    gauche, haut = (largeur - taille) // 2, (hauteur - taille) // 2
    return photo.crop((gauche, haut, gauche + taille, haut + taille))


def en_tenseur(photo):
    return torch.from_numpy(np.asarray(photo).copy()).permute(2, 0, 1).float().unsqueeze(0) / 255


def photo_64(nom):
    """La photo telle que la voit le CNN de l'atelier 2 : 64 x 64 pixels, valeurs entre 0 et 1."""
    return en_tenseur(ouvrir(nom, 64)).to(APPAREIL)


def photo_224(nom):
    """La photo telle que la voit le ResNet18 : 224 x 224 pixels, normalisée comme ImageNet."""
    return ((en_tenseur(ouvrir(nom, 224)) - MOYENNE) / ECART).to(APPAREIL)


def charger_cnn(fichier):
    """Le CNN de l'atelier 2, et ses poids enregistrés."""
    modele = nn.Sequential(
        nn.Conv2d(3, 32, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(32, 64, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(64, 128, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Dropout(0.3), nn.Linear(128 * 6 * 6, 1), nn.Sigmoid())
    modele.load_state_dict(torch.load(fichier, weights_only=True, map_location="cpu"))
    return modele.to(APPAREIL).eval()


def charger_resnet(fichier):
    """Le ResNet18 des 37 races de la démonstration D4, et la liste des races."""
    contenu = torch.load(fichier, weights_only=True, map_location="cpu")
    reseau = models.resnet18(weights=None)
    reseau.fc = nn.Linear(reseau.fc.in_features, len(contenu["races"]))
    reseau.load_state_dict(contenu["poids"])
    return reseau.to(APPAREIL).eval(), contenu["races"]


def predire(modele, x, races=None):
    """La classe prédite, sa probabilité, et la cible à passer à grad_cam."""
    with torch.no_grad():
        if races is None:                 # CNN chat contre chien : une probabilité « chien »
            p = modele(x).item()
            return ("chien", p, "chien") if p > 0.5 else ("chat", 1 - p, "chat")
        probas = modele(x).softmax(1)[0]  # ResNet18 : une probabilité par race
        k = int(probas.argmax())
        return races[k], float(probas[k]), k


def grad_cam(modele, couche, x, cible):
    """Carte Grad-CAM de la photo x, pour la classe cible, sur la couche donnée.
    Les quatre étapes de la slide : prédire, remonter, pondérer, puis superposer (fonction montrer)."""
    memoire = {}
    h1 = couche.register_forward_hook(lambda m, entree, sortie: memoire.update(cartes=sortie))
    h2 = couche.register_full_backward_hook(lambda m, g_entree, g_sortie: memoire.update(gradients=g_sortie[0]))
    modele.zero_grad()
    # 1. Prédire : le score de la classe cible, avant la sigmoïde ou le softmax
    if isinstance(cible, str):
        logit = modele[:-1](x)[0, 0]
        score = logit if cible == "chien" else -logit
    else:
        score = modele(x)[0, cible]
    # 2. Remonter : le gradient du score jusqu'à la couche choisie
    score.backward()
    h1.remove(); h2.remove()
    cartes, gradients = memoire["cartes"][0], memoire["gradients"][0]
    # 3. Pondérer : chaque carte reçoit la moyenne de ses gradients ; on additionne, on garde le positif
    poids = gradients.mean(dim=(1, 2))
    carte = F.relu((poids[:, None, None] * cartes).sum(0))
    return (carte / (carte.max() + 1e-8)).detach().cpu()


def montrer(nom, cartes, cote=256):
    """4. Superposer : la photo, puis chaque carte agrandie et colorée sur la photo.
    En rouge, ce qui a le plus fait monter le score ; en bleu, ce qui n'a pas compté."""
    photo = np.asarray(ouvrir(nom, cote, rapide=False)).astype(float) / 255
    figure, axes = plt.subplots(1, 1 + len(cartes), figsize=(3.6 * (1 + len(cartes)), 3.9))
    axes[0].imshow(photo); axes[0].set_title(nom, fontsize=10, color=MARINE)
    for axe, (titre, carte) in zip(axes[1:], cartes):
        grande = F.interpolate(carte[None, None], size=(cote, cote), mode="bilinear", align_corners=False)[0, 0]
        chaleur = plt.get_cmap("jet")(grande.numpy())[..., :3]
        axe.imshow(0.55 * photo + 0.45 * chaleur)
        axe.set_title("%s\ncarte de %d × %d" % (titre, carte.shape[0], carte.shape[1]), fontsize=10, color=MARINE)
    for axe in axes:
        axe.axis("off")
    plt.tight_layout(); plt.show()
