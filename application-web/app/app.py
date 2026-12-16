"""L'application web : une page pour envoyer une photo à votre API.

Répondez à la question 4, puis démarrez l'application depuis ce dossier :

    uv run app.py

et ouvrez http://localhost:5001 dans le navigateur.
L'application ne contient pas le modèle : elle transmet la photo à l'API.
"""
import base64

import requests
from flask import Flask, render_template, request

# Question 4 : l'adresse de votre API. Remplacez ___ par l'une des propositions :
#   A.  http://localhost:8000/predire
#   B.  http://localhost:5001/predire
#   C.  http://localhost:8000/docs
ADRESSE_API = "http://localhost:8001/predire"

app = Flask(__name__)


def pourcentage(probabilite):
    """0.984 devient « 98,4 % »."""
    return ("%.1f %%" % (probabilite * 100)).replace(".", ",")


@app.route("/", methods=["GET", "POST"])
def accueil():
    page = {"adresse": ADRESSE_API}
    if request.method == "GET":
        return render_template("index.html", **page)

    photo = request.files.get("photo")
    if photo is None or photo.filename == "":
        return render_template("index.html", erreur="Choisissez d'abord une image.", **page)

    contenu = photo.read()
    page["nom"] = photo.filename
    page["apercu"] = "data:%s;base64,%s" % (photo.mimetype, base64.b64encode(contenu).decode())

    # La photo part vers l'API, comme depuis la page /docs
    try:
        reponse = requests.post(ADRESSE_API, timeout=30,
                                files={"image": (photo.filename, contenu, photo.mimetype)})
    except requests.exceptions.RequestException:
        page["erreur"] = "L'API ne répond pas à l'adresse « %s ». Est-elle démarrée ?" % ADRESSE_API
        return render_template("index.html", **page)

    if reponse.status_code != 200:
        try:
            detail = reponse.json().get("detail", reponse.reason)
        except ValueError:
            detail = reponse.reason
        page["erreur"] = "L'API a répondu %d (%s) à l'adresse « %s »." % (
            reponse.status_code, detail, ADRESSE_API)
        return render_template("index.html", **page)

    resultat = reponse.json()
    page["espece"] = resultat["espece"]
    page["race"] = resultat["race"]
    page["probabilite"] = pourcentage(resultat["probabilite"])
    return render_template("index.html", **page)


if __name__ == "__main__":
    app.run(port=5001)
