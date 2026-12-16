"""Hook PreToolUse : refuse toute modification d'un fichier du dossier api/.

Claude Code envoie l'action prévue en JSON sur l'entrée standard.
Code de sortie 2 : l'action est bloquée, et le message écrit sur la sortie
d'erreur est transmis à Claude. Code 0 : l'action continue.

Sur macOS et Windows, API/api.py et api/api.py désignent le même fichier : la
comparaison ignore donc les majuscules.
"""
import json
import os
import sys
from pathlib import Path

action = json.load(sys.stdin)
fichier = action.get("tool_input", {}).get("file_path", "")
projet = Path(os.environ.get("CLAUDE_PROJECT_DIR") or action.get("cwd", ".")).resolve()


def sans_majuscules(chemin):
    return Path(str(chemin).casefold())


api = sans_majuscules(projet / "api")

if fichier:
    chemin = sans_majuscules((projet / fichier).resolve())
    if chemin == api or api in chemin.parents:
        print("Le dossier api/ est protégé : ne le modifie pas. "
              "Si un changement de l'API est nécessaire, explique-le et demande.",
              file=sys.stderr)
        sys.exit(2)
