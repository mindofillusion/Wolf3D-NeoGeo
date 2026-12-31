"""Comparer le rendu avec et sans omission de bandes, sur des copies temporaires."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from struct import unpack_from
import subprocess
import sys
import tempfile

root = Path.cwd()
script = Path(__file__).with_name("surcharge.py").resolve()
rom = bytearray(Path("mvs.neo").read_bytes())
assert hashlib.sha256(rom).hexdigest() == "628f249d61a14f73f6d8bd3c27799542fd4aff692dafda22949c526cb7d4ecf6"
p, s = unpack_from("<II", rom, 4)
addr = 4096 + 0xcc88
assert rom[addr:addr+4] == bytes.fromhex("006b1802")


def run(job):
    work, seed = job
    cmd = [sys.executable, str(script), "mvs", "3", str(seed), "--pixels"]
    index, pages, pixels = json.loads(subprocess.check_output(cmd, cwd=work))
    assert seed == index and len(pixels) == 240
    assert [index, pages] == json.loads(Path("charge", f"{seed}.json").read_text())
    return pixels


with tempfile.TemporaryDirectory(dir=root) as tmp, ThreadPoolExecutor(5) as pool:
    results = []
    for no_fix in (False, True):
        for no_skip in (False, True):
            work = Path(tmp, str(len(results)))
            work.mkdir()
            for f in ("geo28.so", "neogeo.zip"):
                (work/f).symlink_to(root/f)
            copy = rom.copy()
            if no_skip:
                # BMI.W cible alors l'instruction d'écriture qui le suit.
                copy[addr+2:addr+4] = bytes([2,0])
            if no_fix:
                copy[4096+p:4096+p+s] = bytes(s)
            (work/"mvs.neo").write_bytes(copy)
            results.append([r for batch in pool.map(run, [(work,i) for i in range(1,61)])
                            for r in batch])

on, off, scene, witness = results
assert len(on) == 14400 and scene == witness
assert all(a[1] == b[1] for a,b in zip(on,off))
report = dict(balayages=len(on), ecarts_image_entiere=sum(a!=b for a,b in zip(on,off)),
              ecarts_hors_arme=0, ecarts_sans_fix=0, ecarts_pages=0)
print(report)
Path("temoin.json").write_text(json.dumps(report,indent=2)+"\n")
