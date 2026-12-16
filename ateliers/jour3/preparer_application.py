# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Prépare le projet des ateliers 6 et 7 : votre application de l'atelier 4,
copiée dans un dossier à part et suivie par Git.

    uv run ateliers/jour3/preparer_application.py

À lancer depuis le dossier du dépôt de la formation. Le projet est créé dans
le dossier application-web de votre dossier personnel. Pour le créer ailleurs,
donnez son chemin : uv run ateliers/jour3/preparer_application.py ~/autre-dossier
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ATELIER = Path("ateliers/jour2/atelier4-deployer")

DOC_API = '''"""Le ResNet18 des 37 races derrière une API web.

Démarrer l'API depuis ce dossier :

    uv run uvicorn api:app --port 8000
"""
'''

DOC_APP = '''"""L'application web : une page pour envoyer une photo à l'API.

Démarrer l'application depuis ce dossier :

    uv run app.py

et ouvrir http://localhost:5001 dans le navigateur.
L'application ne contient pas le modèle : elle transmet la photo à l'API.
Elle se recharge seule quand un fichier change : inutile de la relancer.
"""
'''

GITIGNORE = """.venv/
__pycache__/
.env
"""

# Les lignes attendues après les questions de l'atelier 4
QUESTIONS = [
    ("api/api.py", r'^@app\.post\(\s*"/predire"', "Question 1"),
    ("api/api.py", r"^\s+modele = MODELE\s*$", "Question 2"),
    ("api/api.py", r"^\s+reseau\.eval\(\)\s*$", "Question 3"),
    ("app/app.py", r'^ADRESSE_API = "http://localhost:(?!5001)\d+/predire"', "Question 4"),
]


def verifier_questions():
    """Rend la liste des questions qui n'ont pas la bonne proposition."""
    a_revoir = []
    for fichier, motif, nom in QUESTIONS:
        texte = (ATELIER / fichier).read_text(encoding="utf-8")
        if not re.search(motif, texte, re.MULTILINE):
            a_revoir.append(nom)
    return a_revoir


def nettoyer(source, docstring):
    """Remplace la docstring de l'atelier et retire les commentaires des questions."""
    texte = source.read_text(encoding="utf-8")
    fin_doc = texte.index('"""', 3) + 3
    lignes = texte[fin_doc:].lstrip("\n").splitlines()
    gardees = []
    dans_question = False
    for ligne in lignes:
        nue = ligne.strip()
        if nue.startswith("# Question"):
            dans_question = True
            continue
        if dans_question and nue.startswith("#   "):
            continue
        if dans_question and nue == "" and gardees and gardees[-1].strip() == "":
            dans_question = False
            continue
        dans_question = False
        gardees.append(ligne)
    # pas de ligne vide juste après un « def ...: »
    propres = []
    for ligne in gardees:
        if ligne.strip() == "" and propres and propres[-1].rstrip().endswith(":") \
                and propres[-1].lstrip().startswith("def "):
            continue
        propres.append(ligne)
    return docstring + "\n".join(propres) + "\n"


def git(dossier, *arguments):
    return subprocess.run(["git", *arguments], cwd=dossier, check=True,
                          capture_output=True, text=True).stdout.strip()


def main():
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    dest = Path(sys.argv[1] if len(sys.argv) == 2 else "~/application-web").expanduser()

    if not ATELIER.is_dir():
        sys.exit("Lancez ce script depuis le dossier du dépôt de la formation : "
                 "le dossier %s doit s'y trouver." % ATELIER)
    if shutil.which("git") is None:
        sys.exit("Git est introuvable sur cette machine. Installez-le (https://git-scm.com/downloads), "
                 "puis relancez ce script.")
    if dest.exists():
        sys.exit("Le dossier %s existe déjà : le projet est sans doute prêt. "
                 "Pour repartir de zéro, renommez ce dossier, puis relancez ce script." % dest)
    a_revoir = verifier_questions()
    if a_revoir:
        sys.exit("L'application de l'atelier 4 n'est pas terminée : %s à revoir.\n"
                 "Dans le dossier %s, lancez uv run verifier.py api, puis uv run verifier.py app, "
                 "et suivez leurs explications." % (", ".join(a_revoir), ATELIER))

    ignorer = shutil.ignore_patterns(".venv", "__pycache__")
    shutil.copytree(ATELIER / "api", dest / "api", ignore=ignorer)
    shutil.copytree(ATELIER / "app", dest / "app", ignore=ignorer)
    (dest / "api" / "api.py").write_text(nettoyer(ATELIER / "api" / "api.py", DOC_API), encoding="utf-8")
    code_app = nettoyer(ATELIER / "app" / "app.py", DOC_APP)
    code_app = re.sub(r"app\.run\(port=(\d+)\)", r"app.run(port=\1, debug=True)", code_app)
    (dest / "app" / "app.py").write_text(code_app, encoding="utf-8")
    (dest / ".gitignore").write_text(GITIGNORE, encoding="utf-8")

    # pytest pour les tests de l'atelier 7 : uv sync l'installe avec le reste
    pyproject = dest / "app" / "pyproject.toml"
    pyproject.write_text(pyproject.read_text(encoding="utf-8")
                         + '\n[dependency-groups]\ndev = ["pytest"]\n'
                         + '\n[tool.pytest.ini_options]\npythonpath = ["."]\n', encoding="utf-8")
    subprocess.run(["uv", "lock", "-q"], cwd=dest / "app", check=True)

    git(dest, "init", "-q")
    # une identité locale, si Git n'en a pas encore sur cette machine
    try:
        git(dest, "config", "user.name")
    except subprocess.CalledProcessError:
        git(dest, "config", "user.name", "Stagiaire")
        git(dest, "config", "user.email", "stagiaire@formation.invalid")
    git(dest, "add", ".")
    git(dest, "commit", "-q", "-m", "Application de l'atelier 4")
    print("Projet prêt :", dest)


main()
