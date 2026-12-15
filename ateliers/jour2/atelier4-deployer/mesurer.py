# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mesure le temps de réponse de votre API : vingt fois la même photo.

    uv run mesurer.py                      la photo du chat Bombay, API sur le port 8000
    uv run mesurer.py ma_photo.jpg         une autre photo
    uv run mesurer.py ma_photo.jpg 8001    une API sur un autre port
"""
import statistics
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

NOMBRE = 20


def requete_photo(adresse, photo):
    """Prépare l'envoi d'une photo comme un formulaire web, champ « image »."""
    frontiere = uuid.uuid4().hex
    corps = (("--%s\r\nContent-Disposition: form-data; name=\"image\"; filename=\"%s\"\r\n"
              "Content-Type: application/octet-stream\r\n\r\n" % (frontiere, photo.name)).encode()
             + photo.read_bytes() + ("\r\n--%s--\r\n" % frontiere).encode())
    return urllib.request.Request(adresse, data=corps, method="POST",
                                  headers={"Content-Type": "multipart/form-data; boundary=" + frontiere})


def main(arguments):
    photo = Path(arguments[0]) if arguments else Path(__file__).resolve().parent / "api" / "photos" / "Bombay_104.jpg"
    port = arguments[1] if len(arguments) > 1 else "8000"
    adresse = "http://localhost:%s/predire" % port
    if not photo.is_file():
        print("Photo introuvable : %s" % photo)
        return

    print("%d envois de %s à %s" % (NOMBRE, photo.name, adresse))
    temps = []
    for _ in range(NOMBRE):
        debut = time.perf_counter()
        try:
            with urllib.request.urlopen(requete_photo(adresse, photo), timeout=60) as reponse:
                texte = reponse.read().decode("utf-8")
        except urllib.error.HTTPError as erreur:
            print("L'API répond %d : %s" % (erreur.code, erreur.read().decode("utf-8", "replace")))
            return
        except (urllib.error.URLError, ConnectionError):
            print("L'API ne répond pas sur le port %s. Est-elle démarrée ?" % port)
            return
        temps.append((time.perf_counter() - debut) * 1000)

    print("Réponse : %s" % texte)
    print("Temps de chaque requête, en millisecondes :")
    print("  " + "  ".join("%.0f" % t for t in temps))
    print("Médiane : %.0f ms, plus rapide : %.0f ms, plus lente : %.0f ms"
          % (statistics.median(temps), min(temps), max(temps)))


if __name__ == "__main__":
    main(sys.argv[1:])
