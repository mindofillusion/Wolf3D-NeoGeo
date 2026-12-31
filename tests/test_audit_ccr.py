"""Exécuter sur le banc avec python3 tests/test_audit_ccr.py."""
import json
from pathlib import Path
import runpy
import tempfile
import unittest

import audit_ccr

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src/bool68.py"
SOURCE = MODULE.read_text(encoding="utf-8")
RULE = audit_ccr.first_rule(SOURCE)


class AuditCCR(unittest.TestCase):
    def test_branches(self):
        normalize = runpy.run_path(str(MODULE))["normalize"]
        for first in ("beq", "bne"):
            for last in ("blt", "bge", "bgt", "ble"):
                with self.subTest(first=first, last=last):
                    asm = (f"ancienne:\n\trts\nexemple:\n\t{first} .LBB10_2\n"
                           f"\tmove.l %d0, %d3\n.LBB10_2:\n\t{last} .LBB10_3\n")
                    site, = audit_ccr.sites(RULE, asm)
                    self.assertEqual((site["fonction"], site["ligne"]), ("exemple", 4))
                    self.assertIn(f"{last} .LBB10_3", site["extrait"])
                    self.assertEqual(normalize(asm).count("movem.l"), 2)
                    for other in (asm.replace("move.l", "move.w"),
                                  asm.replace("%d0", "%a0"),
                                  asm.replace(".LBB10_2:", ".LBB10_9:"),
                                  asm.replace(last, "bhi")):
                        self.assertEqual(list(audit_ccr.sites(RULE, other)), [])

    def test_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "bool68.py").write_text(SOURCE, encoding="utf-8")
            path = d / "normalisations"
            path.touch()
            with self.assertRaises(ValueError):
                audit_ccr.report(d)
            row = ["/build/bool68.py", "/build/adapter.py", "\trts\n"]
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            self.assertEqual(audit_ccr.report(d)[0]["nombre"], 0)
            row[0] = "/autre/bool68.py"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_ccr.report(d)

    def test_fail_closed(self):
        with self.assertRaises(ValueError):
            audit_ccr.first_rule(SOURCE.replace("movem.l", "move.l"))
        with self.assertRaises(ValueError):
            audit_ccr.instrument("pass")


if __name__ == "__main__":
    unittest.main()
