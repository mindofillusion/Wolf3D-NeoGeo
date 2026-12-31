"""Comparer les relevés des deux ROM à partir du démarrage du premier étage."""
import json
from pathlib import Path
a,b=[Path(q+'.bin').read_bytes() for q in ('aes','mvs')]
assert len(a)==len(b)==66426*28
def ecarts(lo,hi):
 return sum(a[i+lo:i+hi]!=b[i+lo:i+hi] for i in range(10*28,len(a),28))
print('Images',ecarts(0,4),'États',ecarts(6,28),'Score, vies et mode',ecarts(22,28))
assert ecarts(22,28)==0
x,y=[json.loads(Path(q+'-campagne.json').read_text()) for q in ('aes','mvs')]
assert x['transitions'][1:]==y['transitions'][1:]
