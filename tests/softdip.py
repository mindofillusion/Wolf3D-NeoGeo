"""Lecture du choix du BIOS, des renforts WL1 et des réglages voisins."""
from geolith import aes,run,state,d,level
assert not aes
lives=run(12)[54]
q=run(45,j=1)
assert q[39]==0 and q[36]==level and q[38]==lives
assert q[34]==(11,11,20,37)[level]
run()
assert run(8,j=1)[38]==2*lives
assert d.errors25()==0 and d.overflow25()==0
print('Difficulté',level,'acteurs',q[34],'vies',lives,'démo muette',q[102],'OK')
