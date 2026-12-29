"""Inventaire local des cartes WL6. Ne contient aucune carte ou ressource commerciale."""
from pathlib import Path
import struct,hashlib,zipfile,collections
from grille import levels,convert,WALL

# Numéros affichés, de 1 à 10. Les identifiants sont lus dans les plans fournis.
SECRET_RETURN=(2,2,8,4,6,4)
def family(n):
 if n in (160,178,179,196,197,214,215):return 'boss' if n!=160 else 'leurre'
 if 224<=n<=227:return 'fantôme'
 for group,starts in [('garde',(108,144,180)),('officier',(116,152,188)),
                      ('SS',(126,162,198)),('chien',(134,170,206)),('mutant',(216,234,252))]:
  if any(k<=n<k+8 for k in starts):return group
 return 'inconnu'

def route(episode,floor):
 if not 1<=episode<=6 or not 1<=floor<=10:raise ValueError("Épisode ou étage invalide")
 return SECRET_RETURN[episode-1] if floor==10 else None if floor==9 else floor+1

def inspect(source,episode=None):
 if episode is not None and not 1<=episode<=6:raise ValueError('Épisode hors limites')
 src=Path(source)
 names=['MAPHEAD.WL6','GAMEMAPS.WL6']
 files={}
 def add(n,size,reader):
  name=n.replace('\\','/').rsplit('/',1)[-1].upper()
  if name not in names:return
  if name in files or size>16*1024*1024:raise ValueError(name+' ambigu ou trop grand')
  files[name]=reader()
 if src.is_dir():
  for p in src.iterdir():
   if p.is_file():add(p.name,p.stat().st_size,p.read_bytes)
 else:
  with zipfile.ZipFile(src) as z:
   for info in z.infolist():add(info.filename,info.file_size,lambda:z.read(info))
 if set(files)!=set(names):raise ValueError('Fournir MAPHEAD.WL6 et GAMEMAPS.WL6')
 head,data=[files[k] for k in names]
 if len(head)<242:raise ValueError('Table des 60 cartes tronquée')
 summary=[]
 for i in range(60):
  p=struct.unpack_from('<I',head,2+4*i)[0]
  if not p or p+38>len(data):raise ValueError('En-tête de carte '+str(i+1))
  x,y,_,a,b=struct.unpack_from('<IIIHH',data,p)
  if x+a>len(data) or y+b>len(data):raise ValueError('Plan hors limites')
  try:
   world,items=next(levels(head[:2]+head[2+4*i:6+4*i],data))
  except (IndexError,struct.error,StopIteration,RuntimeError) as err:raise ValueError('Plan invalide '+str(i+1)) from err
  if sum(19<=v<=22 for v in items)!=1:raise ValueError('Départ de carte '+str(i+1))
  if episode and i//10+1!=episode:continue
  walls=sorted(set(v for v in world if v<106 and v not in WALL and v not in (90,91,92,93,94,95,100,101)))
  actors=collections.Counter(v for v in items if v>=108 and v!=124)
  other=[v for v in actors if v!=214 and not any(n<=v<n+8 for n in (108,126,134,144,162,170,180,198,206))]
  problem=None
  try:convert(world,items)
  except ValueError as err:problem=str(err)
  groups=collections.Counter()
  for code,qty in actors.items():groups[family(code)]+=qty
  index=i//10+1;floor=i%10+1
  missing=sorted(set(t for t in world if 1<=t<90 and t not in WALL))
  # Un retour à dix étages et la détection d'un boss ne valident pas son IA.
  summary.append(dict(sortie_normale=route(index,floor),sortie_secrete=10 if floor==SECRET_RETURN[index-1]-1 else None,
                      fin_episode=floor==9,familles=groups,identifiants=dict(sorted(actors.items())),
                      pages_murales_manquantes=[(2*t-2,2*t-1) for t in missing],
                      empreinte_plans=hashlib.sha256(struct.pack('<8192H',*world,*items)).hexdigest(),episode=i//10+1,etage=i%10+1,murs_a_traiter=walls,acteurs_a_traiter=sorted(other),acteurs=sum(actors.values()),depasse_120=sum(actors.values())>120,portes=sum(90<=v<=101 for v in world),secrets=items.count(98),erreur_grille=problem))
 return dict(format='WL6',jouable=False,mode='inventaire uniquement',empreintes={k:hashlib.sha256(v).hexdigest() for k,v in files.items()},cartes=summary)
