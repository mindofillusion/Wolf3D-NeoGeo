"""Recalcul hors émulateur des intervalles de présentation P48, depuis les traces."""
from collections import Counter,deque
from pathlib import Path
import struct,json,hashlib,sys

def cadence(rows):
 # Ne pas franchir un changement de carte, une mort ou une pause.
 prev=None
 tick=None
 gaps=Counter()
 games=changes=pixels=sim=0
 win=deque(maxlen=59)
 windows=[]
 fights=[]
 slow=[]
 peak=0
 for i,r in enumerate(rows):
  if r[3] or prev is None or r[2]!=prev[2]:
   tick=None
   win.clear()
  else:
   games+=1
   changed=r[0]!=prev[0]
   changes+=changed
   pixels+=r[1]!=prev[1]
   sim+=r[4]!=prev[4]
   peak=max(peak,r[9])
   win.append((changed,r[9]>0))
   if len(win)==59:
    n=sum(v[0] for v in win)
    windows.append(n)
    if sum(v[1] for v in win)>=30:fights.append(n)
   if changed:
    if tick is not None:
     gaps[i-tick]+=1
     if i-tick>2:slow.append([r[2],i,i-tick])
    tick=i
  prev=None if r[3] else r
 def rate(n):return round(59.185*n/games,3)
 return dict(pages_s=rate(changes),pixels_s=rate(pixels),simulation_s=rate(sim),
             intervalles=dict(sorted(gaps.items())),min_59=min(windows),fenetres=len(windows),
             sous_30=sum(v<30 for v in windows),combat_min_59=min(fights) if fights else None,
             combat_fenetres=len(fights),pic_actifs=peak,retards=slow)

def campagne(name):
 trace=Path(name+'.trace').read_bytes()
 rows=list(struct.iter_unpack('>HI9H',trace))
 pad=Path(name+'-pad.bin').read_bytes()
 assert len(rows)*2==len(pad)
 assert rows[-1][3]==9 and {r[2] for r in rows if r[3]==0}==set(range(1,11))
 assert rows[-1][5]*10=={'mvs2':42400,'mvs3':65300}[name]
 info=dict(balayages=len(rows),score=rows[-1][5]*10,reprises=rows[-1][7],
           manette=hashlib.sha256(pad).hexdigest(),trace=hashlib.sha256(trace).hexdigest(),
           campagne=cadence(rows),etages={})
 for i in range(1,11):
  level=[r for r in rows if r[2]==i]
  c=cadence(level)
  # Écarter les compteurs transitoires du chargement.
  c['ennemis']=Counter(r[8] for r in level if r[3]==0).most_common(1)[0][0]
  info['etages'][i]=c
 return info

def surcharge():
 gaps=Counter()
 windows=[]
 total=0
 for seed in range(1,61):
  index,pages=json.loads(Path('charge',str(seed)+'.json').read_text())
  assert seed==index and len(pages)==240
  diffs=[a!=b for a,b in zip(pages,pages[1:])]
  changes=[i for i,v in enumerate(diffs) if v]
  gaps.update(b-a for a,b in zip(changes,changes[1:]))
  total+=len(changes)
  windows.extend(sum(diffs[i:i+59]) for i in range(len(diffs)-58))
 assert set(gaps) == {1,2} and len(windows) == 10860 and min(windows) >= 35, gaps
 return dict(essais=60,pages_s=round(59.185*total/(60*239),3),intervalles=dict(sorted(gaps.items())),
             min_59=min(windows),fenetres=len(windows),sous_30=sum(i<30 for i in windows))

if __name__=='__main__':
 for name in sys.argv[1:] or ('mvs2','mvs3','charge'):
  info=surcharge() if name=='charge' else campagne(name)
  print(name,str(info.get('campagne',info))[:400])
  Path(name+'-mesures.json').write_text(json.dumps(info,indent=2)+'\n')
