"""Contrôler la cartouche P49 du projet avec ses réglages par défaut."""
import argparse
import hashlib
from pathlib import Path
import struct

from kit.reconstruire import AES, P49, AES48, AES47, P48, AES46, P47, AES45, IR68, R31, P44, P45, P46
C_P49 = "b307a0f8dc2ed71e1e7ce0632d6a43cf661e4e3fe9b0a68963679591a33a2e00"
C_P44 = "7cabb95a390ae67b9f656c51f81041ecadd29a4fe449c822c01d6b4b3e083fda"
C_SHA256 = "ac77699b17228d4f873c95285a92aa635431c1d4b28b74bcbc2fdd2a2f047f70"

def verify(path, expected=P49):
    with path.open("rb") as stream:
        header = stream.read(4096)
        if len(header) != 4096 or header[:4] != b"NEO\x01" or header[44:57] != b"Wolf3D-NeoGeo":
            raise ValueError("En-tête de cartouche inattendu")
        sizes = struct.unpack_from("<6I", header, 4)
        if sum(sizes)+4096 != path.stat().st_size or sizes[-1] != 64 << 20:
            raise ValueError("Taille de cartouche ou de banque C incorrecte")
        stream.seek(-sizes[-1], 2)
        if hashlib.file_digest(stream, "sha256").hexdigest() != (C_P49 if expected in (AES, P49) else C_P44 if expected in (AES48, AES47, P48, AES46, P47, AES45, P44, P45, P46) else C_SHA256):
            raise ValueError("Banque C différente de celle de la révision demandée")
        stream.seek(0)
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("La ROM diffère de la version de référence avec les réglages par défaut")
    label = {AES: "P49 AES", P49: "P49 MVS", AES48: "P48 AES", P48: "P48 MVS", AES47: "P47 AES", P47: "P47 MVS", AES46: "P46 AES", P46: "P46 MVS", AES45: "P45 AES", P45: "P45 MVS", P44: "P44", R31: "R31", IR68: "R31 IR68"}[expected]
    print(f"Wolf3D-NeoGeo {label} · Banque C de 64 Mio · SHA-256", expected)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    variante = parser.add_mutually_exclusive_group()
    variante.add_argument("--aes", action="store_true", help="Exiger la P49 de salon")
    variante.add_argument("--aes48", action="store_true", help="Exiger la P48 AES")
    variante.add_argument("--p48", action="store_true", help="Exiger la P48 MVS")
    variante.add_argument("--aes47", action="store_true", help="Exiger la P47 AES")
    variante.add_argument("--p47", action="store_true", help="Exiger la P47 MVS")
    variante.add_argument("--aes46", action="store_true", help="Exiger la P46 AES")
    variante.add_argument("--p46", action="store_true", help="Exiger la P46 MVS")
    variante.add_argument("--aes45", action="store_true", help="Exiger la P45 AES")
    variante.add_argument("--p45", action="store_true", help="Exiger la P45 MVS")
    variante.add_argument("--r31", action="store_true", help="Exiger la R31 originale")
    variante.add_argument("--ir68", action="store_true", help="Exiger la reconstruction IR68 consolidée")
    variante.add_argument("--p44", action="store_true", help="Exiger la P44 originale")
    args = parser.parse_args()
    try:
        verify(args.rom, AES if args.aes else IR68 if args.ir68 else R31 if args.r31 else P44 if args.p44 else P45 if args.p45 else AES45 if args.aes45 else AES46 if args.aes46 else P46 if args.p46 else P47 if args.p47 else AES47 if args.aes47 else AES48 if args.aes48 else P48 if args.p48 else P49)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
