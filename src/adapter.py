#!/usr/bin/env python3
"""Normalisation locale de deux extensions LLVM sur registre d'adresse."""
import os,sys,re
from pathlib import Path
src=Path(sys.argv[-1])
def fix(m):
 a=m[1]
 return f'\tmove.l {a},-(%sp)\n\tclr.w (%sp)\n\ttst.l (%sp)\n\tmovea.l (%sp)+,{a}'
s=re.sub(r'(?m)^[ \t]*and\.l\s+#65535,\s*(%a[0-6])[ \t]*$',fix,src.read_text())
from bool68 import normalize
from spill68 import repair
s=repair(normalize(s))
Path(__file__).with_name('assemble.s').write_text(s)
src.write_text(s)
os.execvp('m68k-linux-gnu-as',['m68k-linux-gnu-as',*sys.argv[1:]])
