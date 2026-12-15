# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Vérifie les questions et les observations de l'atelier 4.

    uv run verifier.py api              les questions 1 à 3, puis une requête à votre API
    uv run verifier.py app              la question 4, puis une requête à votre application
    uv run verifier.py observation 1 B  votre réponse à une observation

Si votre API n'est pas sur le port 8000, ajoutez son port : uv run verifier.py api 8001
Si votre application n'est pas sur le port 5001 : uv run verifier.py app 5002
"""
import html
import re
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
PHOTO = ICI / "api" / "photos" / "Bombay_104.jpg"

# Pour chaque question : la ligne à lire, les trois propositions, la bonne, les explications.
QUESTIONS = {
    "Question 1": {
        "fichier": ICI / "api" / "api.py",
        "motif": r'^@app\.(.+?)\(\s*"/predire"',
        "propositions": {"A": "get", "B": "post", "C": "put"},
        "bonne": "B",
        "explications": {
            "A": "GET sert à lire, sans rien envoyer. La photo voyage dans la requête : "
                 "une route en GET répond 405, méthode non autorisée, à chaque envoi.",
            "B": "POST sert à envoyer des données au serveur : ici, la photo.",
            "C": "PUT sert à déposer un document à une adresse fixe, pas à demander un calcul. "
                 "Le client envoie la photo en POST : la route répond 405, méthode non autorisée.",
        },
    },
    "Question 2": {
        "fichier": ICI / "api" / "api.py",
        "motif": r"^\s+modele = (.+?)\s*$",
        "propositions": {"A": "MODELE", "B": "charger_modele()", "C": "models.resnet18(num_classes=37)"},
        "bonne": "A",
        "explications": {
            "A": "MODELE est chargé une seule fois, au démarrage du serveur. "
                 "Chaque requête réutilise le modèle déjà en mémoire.",
            "B": "La réponse reste juste, mais chaque requête relit le fichier de 45 Mo et reconstruit le réseau. "
                 "Sur le poste du formateur : 237 ms par requête au lieu de 15, environ quinze fois plus lent.",
            "C": "Un ResNet18 neuf, sans les poids appris, reconstruit à chaque requête : il répond une race "
                 "au hasard, différente à chaque envoi, avec une probabilité autour de 0,05. "
                 "Le modèle chargé au démarrage ne sert jamais.",
        },
    },
    "Question 3": {
        "fichier": ICI / "api" / "api.py",
        "motif": r"^\s+reseau\.(\w*)\(\)\s*$",
        "propositions": {"A": "eval", "B": "train", "C": "cpu"},
        "bonne": "A",
        "explications": {
            "A": "eval() passe le réseau en mode inférence. Les couches de normalisation du ResNet18 "
                 "utilisent alors ce qu'elles ont appris à l'entraînement.",
            "B": "train() laisse le réseau en mode entraînement : les couches de normalisation se calculent "
                 "sur la seule photo reçue. Sur Bombay_104.jpg : Bengal à 0,058 au lieu de Bombay à 0,984.",
            "C": "cpu() place le réseau sur le processeur, où il est déjà ; le mode ne change pas. "
                 "Un réseau qui vient d'être construit est en mode entraînement : même résultat que train(), "
                 "Bengal à 0,058 au lieu de Bombay à 0,984.",
        },
    },
    "Question 4": {
        "fichier": ICI / "app" / "app.py",
        "motif": r'^ADRESSE_API = "(.*)"',
        "propositions": {"A": "http://localhost:8000/predire", "B": "http://localhost:5001/predire",
                         "C": "http://localhost:8000/docs"},
        "bonne": "A",
        "explications": {
            "A": "L'adresse de la route de votre API : le port de l'API, 8000, puis /predire.",
            "B": "Le port 5001 est celui de l'application elle-même : elle s'enverrait la photo, "
                 "et répondrait 404, adresse introuvable.",
            "C": "/docs est la page de documentation de l'API, faite pour le navigateur : "
                 "elle répond 405, méthode non autorisée, à l'envoi d'une photo.",
        },
    },
}

OBSERVATIONS = {
    "1": {
        "bonne": "A",
        "explications": {
            "A": "Le modèle est chargé une fois, au démarrage. Chaque requête prépare la photo et fait le calcul, "
                 "toujours le même : le temps reste stable. Pour le vérifier, essayez la proposition B de la question 2, "
                 "relancez l'API et mesurez à nouveau, puis revenez à la proposition A.",
            "B": "Rien dans api.py ne garde de réponse : la route appelle classer() à chaque requête, "
                 "et le réseau refait le calcul à chaque fois.",
            "C": "mesurer.py envoie les requêtes sans navigateur. Et rien dans api.py ne garde de réponse : "
                 "le réseau refait le calcul à chaque requête.",
        },
    },
    "2": {
        "bonne": "B",
        "explications": {
            "A": "FastAPI ne regarde pas le contenu du fichier : la route reçoit le texte et le passe à Pillow. "
                 "C'est Pillow qui échoue en ouvrant le fichier.",
            "B": "Pillow ne sait pas ouvrir le fichier et lève UnidentifiedImageError. La route attrape cette erreur "
                 "et répond 400 : la faute vient du fichier envoyé, pas du serveur. Sans ce try, l'API "
                 "répondrait 500, une erreur du serveur, sans dire pourquoi.",
            "C": "Pillow ne fabrique pas d'image : il lève une erreur, UnidentifiedImageError, "
                 "que la route attrape pour répondre 400.",
        },
    },
    "3": {
        "bonne": None,   # pas de réponse unique : elle dépend de votre photo
        "explications": {
            "A": "Le modèle reconnaît une photo prise ailleurs que dans le jeu Oxford-IIIT Pet : "
                 "il a appris la race, pas les photos. Essayez une photo plus difficile : "
                 "un animal de dos, deux animaux, un dessin.",
            "B": "Le modèle hésite, et la probabilité le montre. Vérifiez que la race fait partie des 37 du jeu : "
                 "une race absente ne peut pas être reconnue. Une application peut s'appuyer sur la probabilité : "
                 "sous un seuil, répondre « je ne sais pas ».",
            "C": "Le cas le plus gênant : le modèle se trompe avec assurance. Il répond toujours l'une des 37 races, "
                 "même pour une race qu'il ne connaît pas ou une photo très différente de celles du jeu. "
                 "Une probabilité élevée n'est pas une garantie : c'est pour cela qu'on surveille un modèle en service.",
        },
    },
}

SANS_REPONSE = "___"


def lire_choix(nom):
    """Rend la lettre choisie pour une question, ou None si elle n'a pas encore de réponse."""
    question = QUESTIONS[nom]
    texte = question["fichier"].read_text(encoding="utf-8")
    trouve = re.search(question["motif"], texte, re.MULTILINE)
    if trouve is None:
        print("%s : sa ligne est introuvable dans %s. Rétablissez-la telle qu'elle était, avec ___."
              % (nom, question["fichier"].name))
        return None
    ecrit = trouve.group(1).replace(" ", "")
    if ecrit == SANS_REPONSE:
        print("%s : pas encore de réponse. Remplacez ___ par l'une des trois propositions." % nom)
        return None
    for lettre, proposition in question["propositions"].items():
        if ecrit == proposition.replace(" ", ""):
            return lettre
    # Question 4 : une API démarrée sur un autre port que 8000 garde la même route
    if nom == "Question 4":
        autre_port = re.fullmatch(r"http://localhost:(\d+)/(predire|docs)", ecrit)
        if autre_port and autre_port.group(1) != "5001":
            return "A" if autre_port.group(2) == "predire" else "C"
    print("%s : « %s » n'est aucune des trois propositions. Recopiez l'une d'elles telle quelle." % (nom, ecrit))
    return None


def verifier_question(nom):
    """Affiche si le choix convient, et pourquoi. Rend la lettre choisie."""
    lettre = lire_choix(nom)
    if lettre is not None:
        question = QUESTIONS[nom]
        verdict = "convient." if lettre == question["bonne"] else "ne convient pas."
        print("%s : %s %s %s" % (nom, lettre, verdict, question["explications"][lettre]))
    return lettre


def envoyer_photo(adresse, champ):
    """Envoie la photo comme un formulaire web. Rend le code de réponse et le texte reçu."""
    frontiere = uuid.uuid4().hex
    corps = (("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
              "Content-Type: image/jpeg\r\n\r\n" % (frontiere, champ, PHOTO.name)).encode()
             + PHOTO.read_bytes() + ("\r\n--%s--\r\n" % frontiere).encode())
    requete = urllib.request.Request(adresse, data=corps, method="POST",
                                     headers={"Content-Type": "multipart/form-data; boundary=" + frontiere})
    try:
        with urllib.request.urlopen(requete, timeout=60) as reponse:
            return reponse.status, reponse.read().decode("utf-8")
    except urllib.error.HTTPError as erreur:
        return erreur.code, erreur.read().decode("utf-8", "replace")


def verifier_api(port):
    choix = {nom: verifier_question(nom) for nom in ("Question 1", "Question 2", "Question 3")}
    if None in choix.values():
        print("\nRépondez aux trois questions, relancez l'API, puis vérifiez à nouveau.")
        return
    tous_bons = all(choix[nom] == QUESTIONS[nom]["bonne"] for nom in choix)

    adresse = "http://localhost:%s/predire" % port
    print("\nEnvoi de %s à %s ..." % (PHOTO.name, adresse))
    try:
        code, texte = envoyer_photo(adresse, "image")
    except (urllib.error.URLError, ConnectionError):
        print("L'API ne répond pas sur le port %s. Démarrez-la dans un autre terminal, depuis le dossier api :" % port)
        print("    uv run uvicorn api:app --port %s" % port)
        return
    print("Code %d : %s" % (code, texte))

    if code == 200 and '"race":"Bombay"' in texte and tous_bons:
        print("\nVos trois choix conviennent et l'API répond Bombay : la partie B est terminée.")
    elif tous_bons:
        print("\nVos trois choix conviennent, mais l'API n'a pas cette réponse : elle tourne encore avec "
              "une version précédente du fichier. Arrêtez-la (Ctrl+C dans son terminal), relancez-la, "
              "puis vérifiez à nouveau.")
    else:
        print("\nC'est la conséquence d'un choix qui ne convient pas. Essayez une autre proposition, "
              "relancez l'API (Ctrl+C, puis la commande de démarrage), puis vérifiez à nouveau.")


def verifier_app(port):
    lettre = verifier_question("Question 4")
    if lettre is None:
        return
    adresse = "http://localhost:%s/" % port
    print("\nEnvoi de %s à l'application, %s ..." % (PHOTO.name, adresse))
    try:
        code, texte = envoyer_photo(adresse, "photo")
    except (urllib.error.URLError, ConnectionError):
        print("L'application ne répond pas sur le port %s. Démarrez-la dans un autre terminal, "
              "depuis le dossier app :" % port)
        print("    uv run app.py")
        return
    race = re.search(r'class="race">(.*?)<', texte)
    probabilite = re.search(r"probabilité : (.*?)<", texte)
    erreur = re.search(r'class="erreur">(.*?)<', texte, re.DOTALL)
    if race:
        print("L'application affiche : %s, probabilité %s." % (html.unescape(race.group(1)),
                                                              html.unescape(probabilite.group(1))))
        if lettre == QUESTIONS["Question 4"]["bonne"]:
            print("\nL'application est branchée sur votre API : la partie D se poursuit avec votre propre photo.")
    elif erreur:
        print("L'application affiche : %s" % html.unescape(erreur.group(1).strip()))
        if lettre == QUESTIONS["Question 4"]["bonne"]:
            print("\nVotre choix convient, mais l'application n'a pas encore cette adresse, ou l'API est arrêtée. "
                  "Relancez l'application (Ctrl+C, puis uv run app.py), vérifiez que l'API tourne, "
                  "puis vérifiez à nouveau.")
        else:
            print("\nC'est la conséquence de votre choix. Essayez une autre proposition, "
                  "relancez l'application, puis vérifiez à nouveau.")
    else:
        print("Code %d : réponse inattendue de l'application." % code)


def verifier_observation(numero, lettre):
    if numero not in OBSERVATIONS:
        print("Les observations sont numérotées 1, 2 et 3.")
        return
    lettre = lettre.strip().upper()
    observation = OBSERVATIONS[numero]
    if lettre not in observation["explications"]:
        print("Observation %s : répondez A, B ou C." % numero)
        return
    if observation["bonne"] is None:
        print("Observation %s : %s. %s" % (numero, lettre, observation["explications"][lettre]))
    else:
        verdict = "convient." if lettre == observation["bonne"] else "ne convient pas."
        print("Observation %s : %s %s %s" % (numero, lettre, verdict, observation["explications"][lettre]))


def main(arguments):
    if arguments[:1] == ["api"]:
        verifier_api(arguments[1] if len(arguments) > 1 else "8000")
    elif arguments[:1] == ["app"]:
        verifier_app(arguments[1] if len(arguments) > 1 else "5001")
    elif arguments[:1] == ["observation"] and len(arguments) == 3:
        verifier_observation(arguments[1], arguments[2])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
