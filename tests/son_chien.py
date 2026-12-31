"""Contrôle du son 11 à partir de la démo WL1 et de la cartouche P49."""
from pathlib import Path
from struct import unpack_from
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit" / "outils"))
from audio import adlib_effect, encode_pcm

with ZipFile(sys.argv[1]) as demo:
    swap = demo.read("VSWAP.WL1")
    total, _, sounds = unpack_from("<3H", swap)
    directory, = unpack_from("<I", swap, 6 + 4 * (total - 1))
    page, = unpack_from("<H", swap, directory + 16 * 4)
    offset, = unpack_from("<I", swap, 6 + 4 * (sounds + page))
    assert offset == 0
    pcm = adlib_effect(demo.read("AUDIOHED.WL1"), demo.read("AUDIOT.WL1"), 10)
    expected = encode_pcm(pcm)

rom = Path(sys.argv[2]).read_bytes()
p, s, m = unpack_from("<3I", rom, 4)
m1 = 4096 + p + s
start, end = unpack_from("<HH", rom, m1 + 0x740 + 4 * 11)
assert (start, end) == (0x16D, 0x17A), (start, end)
assert rom[m1 + m + start * 256:m1 + m + (end + 1) * 256] == expected
print("Mort du chien vérifiée, commande 0x2B,", len(expected), "octets ADPCM-A")
