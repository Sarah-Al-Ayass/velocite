"""Vérifie que le fichier de données est exactement celui de référence (empreinte md5).

Fonctionne partout (Linux, macOS, Windows, CI) : pas besoin de md5sum.
Créer l'empreinte la première fois :  python src/verifier_donnees.py --creer
"""
import hashlib
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "raw" / "releves.csv"   # À ADAPTER au nom réel du kit
EMPREINTE = DONNEES.with_name(DONNEES.name + ".md5")


def md5(chemin: Path) -> str:
    return hashlib.md5(chemin.read_bytes()).hexdigest()


if __name__ == "__main__":
    calcule = md5(DONNEES)
    if "--creer" in sys.argv:
        EMPREINTE.write_text(f"{calcule}  data/raw/{DONNEES.name}\n", encoding="utf-8")
        print(f"Empreinte écrite : {calcule}")
        sys.exit(0)
    attendu = EMPREINTE.read_text(encoding="utf-8").split()[0]
    if calcule != attendu:
        print(f"{DONNEES.name}: FAILED (attendu {attendu}, obtenu {calcule})")
        sys.exit(1)
    print(f"{DONNEES.name}: OK")
