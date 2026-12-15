"""Utilitaire de la démonstration D8 : ce qui n'est pas le sujet du notebook.

Chargement des photos, découpage, mesures, graphiques.
Fabriqué par formateur/outils/fabriquer_notebooks_j2.py à partir de outils_notebooks.py."""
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


def preparer_donnees(jeu, parts, cible="especes"):
    """Place les photos et leurs étiquettes sur le GPU, part par part."""
    images = jeu["images"].to(APPAREIL)
    if cible == "especes":        # chat ou chien : un nombre, 0 pour chat, 1 pour chien
        etiquettes = jeu["especes"].float().unsqueeze(1).to(APPAREIL)
    else:                         # la race : un numéro de 0 à 36
        etiquettes = jeu["races"].to(APPAREIL)
    return {nom: (images[indices.to(APPAREIL)], etiquettes[indices.to(APPAREIL)]) for nom, indices in parts.items()}


# MLflow signale des détails sans conséquence ici : on ne garde que les erreurs.
# À régler avant « import mlflow », qui lit cette variable.
os.environ["MLFLOW_LOGGING_LEVEL"] = "ERROR"

MOYENNE = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
ECART = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def comme_imagenet(x):
    """Met un lot d'images à l'échelle attendue par un réseau entraîné sur ImageNet."""
    return (x - MOYENNE.to(x.device)) / ECART.to(x.device)


def fiche_modele(modele):
    """L'architecture, lue dans le modèle lui-même : changer une couche dans la classe change la fiche.
    Une valeur par couche de convolution, dans l'ordre ; une seule si elle est la même partout."""
    def couches(*types):
        return [c for c in modele.modules() if isinstance(c, types)]

    def ecrire(valeurs):
        textes = [" x ".join(map(str, v)) if isinstance(v, tuple) else str(v) for v in valeurs]
        return textes[0] if len(set(textes)) == 1 else ", ".join(textes) or "aucun"

    def noms(liste):
        return ", ".join(dict.fromkeys(type(c).__name__ for c in liste)) or "aucun"

    convolutions, denses = couches(nn.Conv2d), couches(nn.Linear)
    poolings = couches(nn.MaxPool2d, nn.AvgPool2d, nn.AdaptiveAvgPool2d)
    entraines = [nom for nom, p in modele.named_parameters() if p.requires_grad]
    tous = len(list(modele.parameters()))
    return {
        "modele.classe": type(modele).__name__,
        "modele.couches_convolution": len(convolutions),
        "modele.filtres": ", ".join(str(c.out_channels) for c in convolutions),
        "modele.kernel": ecrire([c.kernel_size for c in convolutions]),
        "modele.stride": ecrire([c.stride for c in convolutions]),
        "modele.padding": ecrire([c.padding for c in convolutions]),
        "modele.pooling": noms(poolings),
        "modele.pooling_kernel": ecrire([c.kernel_size for c in poolings if hasattr(c, "kernel_size")]),
        "modele.pooling_stride": ecrire([c.stride for c in poolings if hasattr(c, "stride")]),
        "modele.activation": noms(couches(nn.ReLU, nn.LeakyReLU, nn.Tanh, nn.GELU)),
        "modele.activation_sortie": noms(couches(nn.Sigmoid, nn.Softmax)),
        "modele.batch_norm": len(couches(nn.BatchNorm2d)),
        "modele.dropout": ecrire([c.p for c in couches(nn.Dropout)]),
        "modele.couche_dense": ", ".join("%d -> %d" % (c.in_features, c.out_features) for c in denses),
        "modele.pre_entraine": getattr(modele, "pre_entraine", "non"),
        "modele.poids_total": sum(p.numel() for p in modele.parameters()),
        "modele.poids_a_entrainer": sum(p.numel() for p in modele.parameters() if p.requires_grad),
        "modele.couches_entrainees": "toutes" if len(entraines) == tous
                                     else ", ".join(dict.fromkeys(nom.rsplit(".", 1)[0] for nom in entraines)),
    }
