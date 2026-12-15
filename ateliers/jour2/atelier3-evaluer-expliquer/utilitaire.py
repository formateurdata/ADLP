"""Utilitaire de l'atelier 3 : ce qui n'est pas le sujet du notebook.

Le chargement des photos et du modèle, le découpage, l'entraînement, les mesures, Grad-CAM, les graphiques, la vérification de vos réponses.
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


def preparer_donnees(jeu, parts, cible="especes"):
    """Place les photos et leurs étiquettes sur le GPU, part par part."""
    images = jeu["images"].to(APPAREIL)
    if cible == "especes":        # chat ou chien : un nombre, 0 pour chat, 1 pour chien
        etiquettes = jeu["especes"].float().unsqueeze(1).to(APPAREIL)
    else:                         # la race : un numéro de 0 à 36
        etiquettes = jeu["races"].to(APPAREIL)
    return {nom: (images[indices.to(APPAREIL)], etiquettes[indices.to(APPAREIL)]) for nom, indices in parts.items()}


def charger_cnn(fichier):
    """Le CNN de l'atelier 2 et ses poids. Le nombre de filtres se lit dans le fichier :
    un fichier enregistré avec d'autres filtres que 32, 64, 128 se recharge aussi."""
    poids = torch.load(fichier, weights_only=True, map_location="cpu")
    filtres = [poids["0.weight"].shape[0], poids["3.weight"].shape[0], poids["6.weight"].shape[0]]
    modele = construire_cnn(filtres)
    modele.load_state_dict(poids)
    return modele.eval()


def construire_cnn(filtres, dropout=0.0):
    """Le CNN de l'atelier 2 : trois blocs convolution, ReLU, max pooling, puis la couche dense."""
    f1, f2, f3 = filtres
    return nn.Sequential(
        nn.Conv2d(3, f1, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(f1, f2, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(f2, f3, kernel_size=3), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Dropout(dropout), nn.Linear(f3 * 6 * 6, 1), nn.Sigmoid()).to(APPAREIL)


def entrainer_rapide(modele, images, etiquettes, epoques, taux=0.001):
    """La boucle d'entraînement du jour 1, sans courbes : coût d'entropie croisée binaire, Adam."""
    cout = nn.BCELoss()
    optimiseur = torch.optim.Adam(modele.parameters(), lr=taux)
    debut = time.time()
    modele.train()
    for epoque in range(epoques):
        for x, y in lots(images, etiquettes):
            erreur = cout(modele(x), y)
            optimiseur.zero_grad(); erreur.backward(); optimiseur.step()
    modele.eval()
    print("Entraînement terminé en %d s" % (time.time() - debut))


def entrainer(modele, donnees, epoques, augmenter=False, nom="", garder_meilleure=False, taux=0.001):
    """La boucle d'entraînement du jour 1, avec les courbes d'entraînement et de validation.
    garder_meilleure : l'arrêt anticipé, on garde les poids de l'époque où la validation était la meilleure."""
    cout = nn.BCELoss()
    optimiseur = torch.optim.Adam(modele.parameters(), lr=taux)
    part_chiens = float(donnees["validation"][1].mean())      # l'accuracy de la réponse « toujours chien »
    suivi = Suivi(donnees, nom, reference=("toujours « chien »", part_chiens))
    meilleure, meilleurs_poids = None, None
    modele.train()
    for epoque in range(epoques):
        for images, etiquettes in lots(*donnees["entraînement"], augmenter=augmenter):
            erreur = cout(modele(images), etiquettes)
            optimiseur.zero_grad(); erreur.backward(); optimiseur.step()
        suivi.noter(modele)
        if garder_meilleure and (meilleure is None or suivi.cout["validation"][-1] < meilleure):
            meilleure = suivi.cout["validation"][-1]
            meilleurs_poids = {k: v.clone() for k, v in modele.state_dict().items()}
            suivi.meilleure_epoque = epoque + 1
    if garder_meilleure:
        modele.load_state_dict(meilleurs_poids)
        print("Arrêt anticipé : on garde les poids de l'époque %d" % suivi.meilleure_epoque)
    modele.eval()
    suivi.bilan()
    return suivi


def probabilite_chien(modele, images):
    """La probabilité « chien » que le modèle donne à chaque photo, sans toucher à ses poids."""
    modele.eval()
    vide = torch.zeros(len(images), 1, device=images.device)
    with torch.no_grad():
        return torch.cat([modele(x) for x, _ in lots(images, vide, 256, melanger=False)]).squeeze(1)


def compter_cas(modele, images, etiquettes):
    """Les quatre cases de la matrice de confusion, la classe chat en premier."""
    predit_chien = probabilite_chien(modele, images) > 0.5
    vrai_chien = etiquettes.squeeze(1) == 1
    return (int((~vrai_chien & ~predit_chien).sum()), int((~vrai_chien & predit_chien).sum()),
            int((vrai_chien & ~predit_chien).sum()), int((vrai_chien & predit_chien).sum()))


def ratio(a, b):
    return a / b if b else 0.0


def scores_par_classe(vp, fn, fp, vn):
    """Précision, rappel et F1 de chaque classe, à partir des quatre cases."""
    resultat = {}
    for classe, trouves, oublies, annonces_a_tort in (("chat", vp, fn, fp), ("chien", vn, fp, fn)):
        precision = ratio(trouves, trouves + annonces_a_tort)
        rappel = ratio(trouves, trouves + oublies)
        resultat[classe] = {"précision": precision, "rappel": rappel, "F1": ratio(2 * precision * rappel, precision + rappel)}
    return resultat


def afficher_matrice(vp, fn, fp, vn, titre):
    """La matrice de confusion, comme sur la slide : une ligne par vraie classe, une colonne par classe prédite."""
    cases = [[(vp, "chats reconnus"), (fn, "chats pris\npour des chiens")],
             [(fp, "chiens pris\npour des chats"), (vn, "chiens reconnus")]]
    figure, axe = plt.subplots(figsize=(5.6, 4.4))
    for ligne in range(2):
        for colonne in range(2):
            nombre, legende = cases[ligne][colonne]
            axe.add_patch(plt.Rectangle((colonne + 0.04, 1 - ligne + 0.04), 0.92, 0.92, color="#E3EEFB"))
            axe.text(colonne + 0.5, 1 - ligne + 0.62, str(nombre), ha="center", va="center",
                     fontsize=22, fontweight="bold", color=MARINE)
            axe.text(colonne + 0.5, 1 - ligne + 0.3, legende, ha="center", va="center", fontsize=10, color=MARINE)
    axe.set_xlim(0, 2); axe.set_ylim(0, 2)
    axe.set_xticks([0.5, 1.5]); axe.set_xticklabels(["prédit chat", "prédit chien"], fontsize=11)
    axe.set_yticks([1.5, 0.5])
    axe.set_yticklabels(["vrai chat\n%d" % (vp + fn), "vrai chien\n%d" % (fp + vn)], fontsize=11)
    axe.xaxis.tick_top()
    for cote in axe.spines.values():
        cote.set_visible(False)
    axe.tick_params(length=0)
    axe.set_title(titre, color=MARINE, fontsize=12, pad=28)
    plt.tight_layout(); plt.show()


BASE = os.path.join("donnees", "oxford-iiit-pet")


def noms_photos():
    """Le nom de chaque photo du jeu, dans l'ordre de charger_jeu."""
    noms = []
    for fichier in ("trainval.txt", "test.txt"):
        for ligne in open(os.path.join(BASE, "annotations", fichier)):
            noms.append(ligne.split()[0])
    return noms


def masque_animal(nom, taille=64):
    """Le contour de l'animal, fourni avec le jeu : 1 sur l'animal, 0 sur le fond.
    Il subit le même recadrage que la photo."""
    masque = Image.open(os.path.join(BASE, "annotations", "trimaps", nom + ".png"))
    largeur, hauteur = masque.size
    echelle = taille / min(largeur, hauteur)
    masque = masque.resize((max(taille, round(largeur * echelle)), max(taille, round(hauteur * echelle))), Image.NEAREST)
    largeur, hauteur = masque.size
    gauche, haut = (largeur - taille) // 2, (hauteur - taille) // 2
    masque = np.asarray(masque.crop((gauche, haut, gauche + taille, haut + taille)))
    return torch.from_numpy(((masque == 1) | (masque == 3)).astype(np.float32))


def sans_carte(couche):
    """Vrai si la couche ne produit pas de cartes : une couche dense sort des nombres, sans hauteur ni largeur."""
    return isinstance(couche, (nn.Linear, nn.Flatten, nn.Sigmoid, nn.Dropout))


def grad_cam(modele, couche, x):
    """Carte Grad-CAM de la photo x, pour la classe que le modèle prédit, sur la couche donnée.
    Les étapes de la slide : prédire, remonter, pondérer."""
    memoire = {}
    h1 = couche.register_forward_hook(lambda m, entree, sortie: memoire.update(cartes=sortie))
    h2 = couche.register_full_backward_hook(lambda m, g_entree, g_sortie: memoire.update(gradients=g_sortie[0]))
    modele.zero_grad()
    logit = modele[:-1](x)[0, 0]                       # 1. prédire : le score, avant la sigmoïde
    score = logit if logit > 0 else -logit             #    celui de la classe prédite
    score.backward()                                   # 2. remonter jusqu'à la couche
    h1.remove(); h2.remove()
    cartes, gradients = memoire["cartes"][0], memoire["gradients"][0]
    poids = gradients.mean(dim=(1, 2))                 # 3. pondérer chaque carte, additionner
    carte = F.relu((poids[:, None, None] * cartes).sum(0))
    return (carte / (carte.max() + 1e-8)).detach().cpu()


def part_sur_animal(carte, masque):
    """La part de la chaleur qui tombe sur l'animal, entre 0 et 1."""
    grande = F.interpolate(carte[None, None], size=masque.shape, mode="bilinear", align_corners=False)[0, 0]
    total = float(grande.sum())
    return float((grande * masque).sum()) / total if total > 0 else 0.0


def montrer_carte(photo, carte, masque, titre):
    """La photo, puis la carte superposée, avec le contour de l'animal en blanc."""
    image = photo.permute(1, 2, 0).cpu().numpy()
    grande = F.interpolate(carte[None, None], size=image.shape[:2], mode="bilinear", align_corners=False)[0, 0]
    chaleur = plt.get_cmap("jet")(grande.numpy())[..., :3]
    figure, axes = plt.subplots(1, 2, figsize=(7.2, 3.9))
    axes[0].imshow(image); axes[0].set_title("la photo", fontsize=10, color=MARINE)
    axes[1].imshow(0.55 * image + 0.45 * chaleur)
    axes[1].contour(masque.numpy(), levels=[0.5], colors="white", linewidths=1.2)
    axes[1].set_title(titre, fontsize=10, color=MARINE)
    for axe in axes:
        axe.axis("off")
    plt.tight_layout(); plt.show()


REPONSES = {
    "Question 1": ("C", {
        "A": "Le modèle a appris sur ces photos : il les connaît. Le score est flatteur et ne dit rien des photos nouvelles.",
        "B": "La validation a servi à choisir les réglages, hier : le modèle a été ajusté pour elle. Son score n'est plus celui de photos jamais vues.",
        "C": "Le jeu de test est resté de côté depuis le début : c'est lui qui dit ce que vaut le modèle sur des photos nouvelles."}),
    "Question 2": ("B", {
        "A": "L'accuracy est très haute : elle recopie la part des chiens dans le jeu. Elle cache le problème.",
        "B": "Le rappel chat dit combien de chats le modèle a trouvés : presque aucun. C'est lui qui révèle le problème.",
        "C": "Le coût d'entraînement est bas : le modèle a bien appris, à répondre « chien ». Il ne révèle rien."}),
    "Question 3": ("A", {
        "A": "Plus de filtres, c'est plus de capacité : les deux coûts descendent plus bas. Surveillez l'écart en fin d'entraînement : s'il se creuse, c'est le remède d'hier qui le corrige.",
        "B": "Le dropout et l'augmentation contraignent un modèle qui apprend par cœur. Celui-ci n'apprend déjà pas assez : on le contraint encore plus.",
        "C": "L'arrêt anticipé garde la meilleure époque de validation. Ici, la validation baisse jusqu'au bout : il ne change presque rien."}),
    "Question 4": ("B", {
        "A": "La première convolution voit des contours et des couleurs, partout dans la photo : sa carte ne dit rien de la classe.",
        "B": "La dernière convolution garde des cartes, avec une hauteur et une largeur, et voit des motifs proches de la décision.",
        "C": "La couche dense sort un seul nombre : il n'y a plus de hauteur ni de largeur, donc pas de carte."}),
    "Observation 2": ("A", {
        "A": "Les deux coûts restent hauts et proches l'un de l'autre : le modèle n'a pas assez de capacité pour apprendre.",
        "B": "En surapprentissage, le coût de validation remonterait pendant que celui d'entraînement continue de baisser.",
        "C": "Un modèle bien ajusté descendrait bien plus bas : regardez le niveau des deux coûts."}),
}
FAIT = {}


def lire_choix(question, choix, options="ABC"):
    choix = str(choix).strip().upper()
    if choix not in options:
        raise ReponseManquante("%s : remplacez le ? par %s, puis relancez la cellule." % (question, " ou ".join(", ".join(options).rsplit(", ", 1))))
    FAIT[question] = choix
    return choix


def verifier(question, choix):
    """Dit si le choix convient, et pourquoi. Un choix qui ne convient pas s'exécute quand même."""
    choix = lire_choix(question, choix)
    bonne, explications = REPONSES[question]
    if choix == bonne:
        print("%s : %s convient. %s" % (question, choix, explications[choix]))
    else:
        print("%s : %s ne convient pas. %s" % (question, choix, explications[choix]))
        if question.startswith("Question"):
            print("La suite s'exécute avec ce choix : observez le résultat, puis revenez en essayer un autre.")


def verifier_lecture(question, choix, bonne, explication, options="ABC"):
    """Une observation dont la réponse se lit sur vos propres résultats."""
    choix = lire_choix(question, choix, options)
    print("%s : %s %s %s" % (question, choix, "convient." if choix == bonne else "ne convient pas.", explication))


def exiger(*questions):
    """Arrête la cellule si une question dont elle dépend n'a pas encore de réponse."""
    for question in questions:
        if question not in FAIT:
            raise ReponseManquante("Répondez d'abord à la %s, plus haut, puis relancez cette cellule." % question.lower())


def exiger_bons(*questions):
    """Arrête la cellule tant qu'une des questions citées n'a pas la réponse qui convient."""
    exiger(*questions)
    for question in questions:
        if FAIT[question] != REPONSES[question][0]:
            raise ReponseManquante("La suite se lit avec la bonne réponse à la %s : revenez-y, puis relancez les cellules jusqu'ici."
                                % question.lower())
