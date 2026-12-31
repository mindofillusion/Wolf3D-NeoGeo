"""Tester chaque difficulté dans un processus neuf du banc Geolith."""
from geolith import aes,run,state,d,w,c,sys
def inject(i,x):
 c.memmove(w+2*i,x.to_bytes(2,'big'),2)
def until(mode,n=400,k=0,j=0):
 for _ in range(n):
  q=run(1,k,j)
  if q[39]==mode:return q
 raise AssertionError((mode,q[39],q[6],q[38]))
def tap(k):
 run(6,k)
 return run(6)
level=int(sys.argv[2])
q=run(12)
assert q[39]==6 and q[54]==3
if aes:
 assert q[55]==2 and run(20,j=1)[39]==12
 run()
 assert tap(32)[39]==6 and tap(16)[39]==12
 for i in [3,0,1,2]:assert tap(2)[55]==i
 for i in [1,0,3,2]:assert tap(1)[55]==i
 if level==2:
  assert tap(32)[39]==6
  assert tap(64)[39]==7 and tap(16)[39]==12
  assert tap(32)[39]==6 and tap(32)[39]==11 and tap(16)[39]==12
  assert tap(32)[39]==6
  for _ in range(3700):
   q=run(1)
   if q[98]==1:break
  assert q[98]==1
  assert run(45,j=1)[39]==12 and state()[98]==0
  run()
 while state()[55]!=level:tap(2)
q=run(45,16 if aes and level%2 else 0,0 if aes and level%2 else 1)
assert q[39]==0 and q[38]==3 and q[55]==q[36]==level and q[57]==q[59],(level,q)
initial=q[2:5]
count=q[34]
run(22,1)
assert run(25,j=1)[38]==6
run(10)
for _ in range(34):
 run(5,j=1);run(5)
assert state()[38]==99
# Mort ordinaire puis dernière vie forcées. Aucune injection de position.
inject(38,2);inject(6,0)
assert until(1)[38]==1
until(5)
assert until(0)[2:5]==initial
run(320);run(24,1);run(8)
assert state()[2:5]!=initial
inject(6,0)
q=until(2)
assert q[38]==0
at=q[2:5];score=q[10]
q=until(5,j=1)
assert q[2:5]==at and q[38]==3
q=until(0,k=9,j=1)
assert q[2:4]==at[:2] and q[4]!=at[2] and q[38]==3 and q[55]==level and q[10]==score
assert 294<=q[44]<=296
assert run(25,j=1)[38]==3
assert run(300)[44]==0 and d.errors25()==0
print(sys.argv[1],level,'ennemis',count,'position',at[:2],'angle',at[2],q[4],'protection',q[44],'OK')
