"""Contrôler la cartouche R31 officielle du projet avec ses réglages par défaut."""
import argparse
import hashlib
from pathlib import Path
import struct

from kit.reconstruire import IR68, R31
C_SHA256 = "ac77699b17228d4f873c95285a92aa635431c1d4b28b74bcbc2fdd2a2f047f70"

def verify(path, expected=R31):
    with path.open("rb") as stream:
        header = stream.read(4096)
        if len(header) != 4096 or header[:4] != b"NEO\x01" or header[44:57] != b"Wolf3D-NeoGeo":
            raise ValueError("En-tête de cartouche inattendu")
        sizes = struct.unpack_from("<6I", header, 4)
        if sum(sizes)+4096 != path.stat().st_size or sizes[-1] != 64 << 20:
            raise ValueError("Taille de cartouche ou de banque C incorrecte")
        stream.seek(-sizes[-1], 2)
        if hashlib.file_digest(stream, "sha256").hexdigest() != C_SHA256:
            raise ValueError("Banque C différente de celle de la R31")
        stream.seek(0)
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("La ROM diffère de la version publiée avec les réglages par défaut")
    print("Wolf3D-NeoGeo R31 · Banque C de 64 Mio · SHA-256", expected)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--ir68", action="store_true", help="Exiger la reconstruction IR68 consolidée")
    args = parser.parse_args()
    try:
        verify(args.rom, IR68 if args.ir68 else R31)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
