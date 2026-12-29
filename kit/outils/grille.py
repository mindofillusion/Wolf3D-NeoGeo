"""Adaptateur de format de grille. Aucun code ni contenu du jeu PC.
Documentation du conteneur https://vpoupet.github.io/wolfenstein/docs/files.html
"""
import struct,zipfile,os
from pathlib import Path
def u16(b,i=0):return struct.unpack_from('<H',b,i)[0]
def expand(blob,tag):
 end=u16(blob)
 if end<2 or end&1:raise ValueError('Longueur de mots')
 seq=[];i=2
 while 2*len(seq)<end:
  head=u16(blob,i);i+=2;n=head&255;op=head>>8
  if op not in (167,168):seq.append(head);continue
  if not n:seq.append(op*256+blob[i]);i+=1;continue
  if op==167:off=len(seq)-blob[i];i+=1
  else:off=u16(blob,i);i+=2
  if off<0 or off>=len(seq) or 2*(len(seq)+n)>end:raise ValueError('Renvoi Carmack')
  for j in range(n):seq.append(seq[off+j])
 if seq[0]!=8192:raise ValueError('Taille de grille')
 out=[];it=iter(seq[1:])
 for word in it:
  if word!=tag:out.append(word)
  else:
   n=next(it);value=next(it)
   if n>4096-len(out):raise ValueError('RLEW')
   out.extend([value]*n)
 if len(out)!=4096:raise ValueError('Grille tronquée')
 return out
def levels(head,data):
 tag=u16(head)
 for p, in struct.iter_unpack('<I',head[2:]):
  if p in (0,0xffffffff):continue
  a,b,_,na,nb,_,w,h=struct.unpack_from('<III5H',data,p)
  if (w,h)!=(64,64):raise ValueError('Dimensions')
  yield expand(data[a:a+na],tag),expand(data[b:b+nb],tag)
def read_pair(src):
 if Path(src).is_dir():
  files={p.name.upper():p for p in Path(src).iterdir()}
  read=lambda p:p.read_bytes()
 else:
  z=zipfile.ZipFile(src);files={Path(k).name.upper():k for k in z.namelist()};read=z.read
 try:
  for ext in ('.WL1','.WL6'):
   if 'MAPHEAD'+ext in files:
    return read(files['MAPHEAD'+ext]),read(files['GAMEMAPS'+ext])
  raise ValueError('Paire MAPHEAD / GAMEMAPS absente')
 finally:
  if not Path(src).is_dir():z.close()
# (identifiant de face IR68, page horizontale, page verticale)
# Le code 32 est traversable dans ir68_fps. Le douzième motif emploie 34.
WALL={1:2,2:4,3:6,4:8,5:18,6:20,7:22,8:24,9:26,10:28,11:30,12:34,21:16,13:36,15:40,16:42,17:44,18:46,19:48,20:50,25:52}
PAGES={f:(t-1)*2 for t,f in WALL.items()}
PAGES.update({10:98,12:102,14:100,56:104})
# Les pages 2 à 49 de cette édition représentent les objets 23 à 70.
def convert(world,things):
 grid=bytearray(32768);start=[]
 def wall(j,here):
  if not 0<=j<4096:return 2
  t=world[j]
  if t in (100,101):return 12
  if t in (92,93,94,95):return 56
  if t in (90,91):return 10
  if t in WALL:
   if 90<=here<=101:return 14
   return WALL[t] | (64 if things[j]==98 else 0)
  if t<106:raise ValueError(('case inconnue',t))
  return 0
 for j,val in enumerate(things):
  x=j%64;y=63-j//64;off=8*(x+64*y)
  for face,d in enumerate([-64,1,64,-1]):
   grid[off+face]=2 if (face==1 and x==63) or (face==3 and x==0) else wall(j+d,world[j])
  if 19<=val<=22:start.append((x*256+128,y*256+128,(64*(20-val))%256))
  if 23<=val<=70:
   grid[off+7]=val-21
   # Bidon, mobilier, lampadaire, végétation, vase, armure, puits, drapeau.
   if val-21 in (3,4,5,10,13,14,15,18,37,38,39,41):grid[off+4]=2
   grid[off+5]={43:8,44:9,47:10,48:10,49:11,50:11,51:11,52:12,53:12,54:12,55:12}.get(val,0)
  if 43<=val<=56:
   grid[off+5]={43:8,44:9,47:14,48:10,49:11,50:15,51:16,52:17,53:18,54:19,55:20,56:21}.get(val,0)
  if val==29:grid[off+5]=13
  if val in (57,61):grid[off+5]=23
  if val==99:grid[off+4]=3
  if val==124:grid[off+7]=95
  if 108<=val<=115 or 144<=val<=151 or 180<=val<=187:
   grid[off+5]=3;grid[off+7]=50;grid[off+6]=(val&3)+1
  if 126<=val<=133 or 162<=val<=169 or 198<=val<=205:
   grid[off+5]=4;grid[off+7]=138
  if val==214:grid[off+5]=5;grid[off+7]=190
  if 134<=val<=141 or 170<=val<=177 or 206<=val<=213:
   grid[off+5]=2;grid[off+7]=99
 for v in range(4096):
  x=v%64;y=v//64
  for i,on_edge in enumerate((y==63,x==63,y==0,x==0)):
   face=grid[8*v+i]
   if (on_edge and face!=2) or (face and (face&62) in (0,32,38,54)):raise ValueError(('Face invalide',v,i,face))
 if len(start)!=1:raise ValueError('Départ')
 return struct.pack('>4H',*start[0],0),grid
