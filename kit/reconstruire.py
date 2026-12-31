"""Réassembler la P48 depuis les cartouches de référence."""
import argparse
import struct
from hashlib import sha256
from pathlib import Path

R31 = "53792c870b06dec4527756bd17c9526e2f22568e4e8f49ff7dc69334615bff49"
IR68 = "c865d95419ea3a733f4454008f3af48c577ddb9ba8dcd91453e2fdb13da3c675"


R32 = "199ba47d3f79a4c1dc0362bdeb818e2a65889af20796aa6055039e789a8b50d5"
P44 = "772f776cbb0d59d0a03d11586e7d92447ad3c5ec3e69e1e4fd8255229f22b9f2"


P45 = "6bb3f7e01e77f65a7189a2a4441dd9421fd69a2e041aa7bc95e1779c8dae4ca7"

AES45 = "762ce92e3232ffc247ffb145456f53d7a55e383ed97765d9acb02d2cf9592093"

P46 = "b80e217f9d5498e76b95d92870766264cec26d52aec0f93086c51ff9e809a549"
AES46 = "8ed3420180b798f9853fa7fe782d71bafa27bacc9ff7e3acb495c3e27a2299b9"

P47 = "4c6e364dd927cf4c68ae5f84adc222e98cde74ddea4ba3245d058107935c334b"
AES47 = "824ee654e11cac3ca3f34b4848dd4306661a75624393e369df1e1bc924cbe80e"

P48 = "628f249d61a14f73f6d8bd3c27799542fd4aff692dafda22949c526cb7d4ecf6"
AES = "c164df5ac94f215399b8c186a8488aad7482f6a36ac04d1ad242a0fb995d4848"

def reconstruire(source, sortie):
    rom = bytearray(source.read_bytes())
    base = sha256(rom).hexdigest()
    if base not in (R32, P44, P45, P46, P47, P48, AES45, AES46, AES47, AES):
        raise ValueError("Il faut une AES P48, P47, P46 ou P45, ou une MVS P48, P47, P46, P45, P44 ou R32 avec les réglages par défaut")
    cible = AES if base in (AES45, AES46, AES47, AES) else P48
    moteur = Path(__file__).parent / ("moteur-aes" if cible == AES else "moteur")
    start = (moteur / "start.bin").read_bytes()
    rust = (moteur / "rust.bin").read_bytes()
    if len(start) > 4096 or len(rust) > 61440:
        raise ValueError("Programme trop grand pour la zone de code de P1")

    # Même mise en page et mêmes options MVS que dans outils/pack.py.
    code = bytearray(start.ljust(4096, b"\0") + rust.ljust(61440, b"\0"))
    options = code.index(b"WOLF3D-NEOGEO   ") + 22
    code[options:options + 3] = bytes((0x14, 2 if cible == AES else 0x24, 2))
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
    if __package__:
        from .outils.occlusion import prepare
    else:
        from outils.occlusion import prepare
    prepare(memoryview(rom)[4096:4096+(2 << 20)], memoryview(rom)[-(64 << 20):])
    # Le début de M1 suit P et S. Conserver les répertoires à partir de 0x700.
    taille_p, taille_s, taille_m = struct.unpack_from("<3I", rom, 4)
    debut = 4096 + taille_p + taille_s
    pilote = (moteur / "mute.bin").read_bytes()
    if not 0 < len(pilote) <= 0x700 <= taille_m:
        raise ValueError("Taille du pilote Z80 incompatible")
    rom[debut:debut + len(pilote)] = pilote
    if sha256(rom).hexdigest() != cible:
        raise ValueError("Le moteur ne reproduit pas la P48 validée")
    with sortie.open("xb") as fichier:
        fichier.write(rom)
    print("Wolf3D-NeoGeo P48", "AES" if cible == AES else "MVS", "· SHA-256", cible)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Fichier .neo P48, P47, P46, P45, P44 ou R32 avec réglages par défaut")
    parser.add_argument("sortie", type=Path, help="Nouveau fichier .neo")
    args = parser.parse_args()
    try:
        reconstruire(args.source, args.sortie)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
