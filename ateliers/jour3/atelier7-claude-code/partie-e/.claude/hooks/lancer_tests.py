"""Hook Stop : lance les tests de l'application quand Claude veut s'arrêter.

Tests en échec : code de sortie 2, la sortie des tests est transmise à Claude,
qui reprend le travail. Tests réussis : code 0, Claude rend la main.

Deux cas laissent Claude s'arrêter sans lancer les tests :
- le Plan Mode : pendant que Claude planifie, le code n'existe pas encore ;
- aucun test dans le projet (pytest répond par le code 5).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

action = json.load(sys.stdin)
if action.get("permission_mode") == "plan":
    sys.exit(0)

projet = Path(os.environ.get("CLAUDE_PROJECT_DIR") or action.get("cwd", "."))
tests = subprocess.run(["uv", "run", "-q", "pytest", "-q"], cwd=projet / "app",
                       capture_output=True, text=True)
if tests.returncode in (0, 5):
    sys.exit(0)

print("Les tests échouent : corrige le code, sans modifier les tests.\n", file=sys.stderr)
print(tests.stdout[-3000:], tests.stderr[-1000:], file=sys.stderr)
sys.exit(2)
