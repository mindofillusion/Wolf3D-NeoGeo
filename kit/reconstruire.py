"""Reconstruire la R31 IR68 à partir de la cartouche R31 officielle."""
import argparse
from hashlib import sha256
from pathlib import Path

R31 = "53792c870b06dec4527756bd17c9526e2f22568e4e8f49ff7dc69334615bff49"
IR68 = "c865d95419ea3a733f4454008f3af48c577ddb9ba8dcd91453e2fdb13da3c675"


def reconstruire(source, sortie):
    moteur = Path(__file__).parent / "moteur"
    start = (moteur / "start.bin").read_bytes()
    rust = (moteur / "rust.bin").read_bytes()
    if len(start) > 4096 or len(rust) > 61440:
        raise ValueError("Programme trop grand pour la zone de code de P1")

    rom = bytearray(source.read_bytes())
    if sha256(rom).hexdigest() != R31:
        raise ValueError("Il faut la cartouche R31 d’origine avec les réglages par défaut")

    # Même mise en page et mêmes options MVS que dans outils/pack.py.
    code = bytearray(start.ljust(4096, b"\0") + rust.ljust(61440, b"\0"))
    options = code.index(b"WOLF3D-NEOGEO   ") + 22
    code[options:options + 3] = bytes((0x14, 2, 2))
    code[::2], code[1::2] = code[1::2], code[::2]
    rom[4096:4096 + len(code)] = code
    if sha256(rom).hexdigest() != IR68:
        raise ValueError("Le moteur ne reproduit pas la R31 IR68 validée")
    with sortie.open("xb") as fichier:
        fichier.write(rom)
    print("Wolf3D-NeoGeo R31 IR68 · SHA-256", IR68)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Fichier .neo de la R31 originale")
    parser.add_argument("sortie", type=Path, help="Nouveau fichier .neo")
    args = parser.parse_args()
    try:
        reconstruire(args.source, args.sortie)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
