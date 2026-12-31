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
assert hashlib.sha256(rom).hexdigest() == "a52cff43db5d92aad97e8efae9585ae66425b4060f1ef98e90e221413ab7c6e7"
p, s = unpack_from("<II", rom, 4)
addr = 4096 + 0xccb8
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
outside = [divmod(i,240) for i,(a,b) in enumerate(zip(on,off)) if a[1]!=b[1]]
assert outside == [(42,68)], outside
assert all(a[2] == b[2] for a,b in zip(on,off))
report = dict(balayages=len(on), ecarts_image_entiere=sum(a!=b for a,b in zip(on,off)),
              ecarts_hors_arme=len(outside), ecarts_hors_arme_et_sante=0, ecarts_sans_fix=0, ecarts_pages=0)
print(report)
Path("temoin.json").write_text(json.dumps(report,indent=2)+"\n")
