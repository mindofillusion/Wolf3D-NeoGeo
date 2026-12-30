"""Réassembler la P45 depuis une P45, une P44 ou une R32 de référence."""
import argparse
import struct
from hashlib import sha256
from pathlib import Path

R31 = "53792c870b06dec4527756bd17c9526e2f22568e4e8f49ff7dc69334615bff49"
IR68 = "c865d95419ea3a733f4454008f3af48c577ddb9ba8dcd91453e2fdb13da3c675"


R32 = "199ba47d3f79a4c1dc0362bdeb818e2a65889af20796aa6055039e789a8b50d5"
P44 = "772f776cbb0d59d0a03d11586e7d92447ad3c5ec3e69e1e4fd8255229f22b9f2"


P45 = "6bb3f7e01e77f65a7189a2a4441dd9421fd69a2e041aa7bc95e1779c8dae4ca7"

def reconstruire(source, sortie):
    moteur = Path(__file__).parent / "moteur"
    start = (moteur / "start.bin").read_bytes()
    rust = (moteur / "rust.bin").read_bytes()
    if len(start) > 4096 or len(rust) > 61440:
        raise ValueError("Programme trop grand pour la zone de code de P1")

    rom = bytearray(source.read_bytes())
    base = sha256(rom).hexdigest()
    if base not in (R32, P44, P45):
        raise ValueError("Il faut la cartouche P45, P44 ou R32 avec les réglages par défaut")

    # Même mise en page et mêmes options MVS que dans outils/pack.py.
    code = bytearray(start.ljust(4096, b"\0") + rust.ljust(61440, b"\0"))
    options = code.index(b"WOLF3D-NEOGEO   ") + 22
    code[options:options + 3] = bytes((0x14, 2, 2))
    code[::2], code[1::2] = code[1::2], code[::2]
    rom[4096:4096 + len(code)] = code
    if base == R32:
        # Les tables d'intersections introduites après R32 résident dans P1.
        if __package__:
            from .outils.ray39 import fill
        else:
            from outils.ray39 import fill
        program = rom[4096:4096 + (2 << 20)]
        program[::2], program[1::2] = program[1::2], program[::2]
        fill(program)
        program[::2], program[1::2] = program[1::2], program[::2]
        rom[4096:4096 + len(program)] = program
    # Le début de M1 suit P et S. Conserver les répertoires à partir de 0x700.
    taille_p, taille_s, taille_m = struct.unpack_from("<3I", rom, 4)
    debut = 4096 + taille_p + taille_s
    pilote = (moteur / "mute.bin").read_bytes()
    if not 0 < len(pilote) <= 0x700 <= taille_m:
        raise ValueError("Taille du pilote Z80 incompatible")
    rom[debut:debut + len(pilote)] = pilote
    if sha256(rom).hexdigest() != P45:
        raise ValueError("Le moteur ne reproduit pas la P45 validée")
    with sortie.open("xb") as fichier:
        fichier.write(rom)
    print("Wolf3D-NeoGeo P45 · SHA-256", P45)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Fichier .neo P45, P44 ou R32 avec réglages par défaut")
    parser.add_argument("sortie", type=Path, help="Nouveau fichier .neo")
    args = parser.parse_args()
    try:
        reconstruire(args.source, args.sortie)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
