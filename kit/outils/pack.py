"""Production de la cartouche depuis la démo WL1 fournie pour ce projet."""
from pathlib import Path
import math,sys,struct,subprocess,json,hashlib
from PIL import Image
from grille import read_pair,levels,convert,PAGES
from wlart import Resources
from images import quantize,encode,paired_palette
import atlas,neo

source=Path(sys.argv[1] if len(sys.argv)>1 else 'wolf3dsw.zip')
r=Resources(source)
p=bytearray((Path('start.bin').read_bytes().ljust(4096,b'\0')+Path('rust.bin').read_bytes()).ljust(1048576,b'\0'))
if len(Path('rust.bin').read_bytes())>61440:raise ValueError("Code P1")
# Valeurs par défaut du menu MVS, avant inversion des octets de P1.
opt=p.index(b'WOLF3D-NEOGEO   ')+22
life=int(sys.argv[2]) if len(sys.argv)>2 else 3
aes=len(sys.argv)>5 and sys.argv[5]=='aes'
difficulty=int(sys.argv[3]) if len(sys.argv)>3 else 2
if not (2<=life<=5 and 0<=difficulty<=3):raise ValueError("Options MVS")
mute=int(sys.argv[4]) if len(sys.argv)>4 else 0
if mute not in (0,1):raise ValueError("Son de la démo")
p[opt+2]=2+16*mute
p[opt:opt+2]=bytes([((life-2)<<4)|4,2 if aes else (difficulty<<4)|4])
worlds=list(levels(*read_pair(source)))
assert len(worlds)==10
p.extend(bytes(1<<20))
objects=set()
floors=[]
for floor,(world,things) in enumerate(worlds):
 spawn,grid=convert(world,things)
 objects.update(grid[7::8])
 addr=0x100000+floor*0xc000
 p[addr:addr+32768]=grid
 # Les sols physiquement contigus communiquent. Une porte n'est jamais un sol.
 rooms=[0]*4096
 nr=0
 for j,t in enumerate(world):
  if t<106 or rooms[j]:continue
  nr+=1
  stack=[j];rooms[j]=nr
  while stack:
   a=stack.pop()
   for k in (a-1,a+1,a-64,a+64):
    if 0<=k<4096 and abs(k%64-a%64)<=1 and world[k]>=106 and not rooms[k]:
     rooms[k]=nr;stack.append(k)
 if nr>127:raise ValueError(('secteurs',nr))
 for j,(t,v) in enumerate(zip(world,things)):
  cell=j^4032
  p[addr+0xa000+cell]=rooms[j]
  if t==107:p[addr+0xb000+cell]=8
  if t==106 or v==214:p[addr+0xb000+cell]=4
  if 90<=t<=101:
   step=1 if t%2==0 else 64
   p[addr+0xa000+cell]=rooms[j-step]
   p[addr+0x9000+cell]=rooms[j+step]
  if 90<=v<=97:p[addr+0x8000+cell]=v-89
  if t in (92,93):p[addr+0xb000+cell]=1
  if t in (94,95):p[addr+0xb000+cell]=2
  if 0<grid[8*cell+5]<8:
   base=134 if grid[8*cell+5]==2 else 126 if grid[8*cell+5]==4 else 108
   level,facing=divmod(v-base,36)
   p[addr+0x9000+cell]=0 if v==214 else level*16+facing
 p[0x14002+floor*8:0x1400a+floor*8]=spawn
 foes=[i for i in range(4096) if 0<grid[8*i+5]<8]
 if len(foes)>120:raise ValueError("Trop d’adversaires")
 meta=0x11a00+floor*512
 struct.pack_into('>4H'+'H'*len(foes),p,meta,len(foes),things.count(98),sum(52<=v<=56 for v in things),nr,*foes)
 floors.append([len(foes),things.count(98),sum(52<=v<=56 for v in things)])
struct.pack_into(">H",p,0x14000,len(worlds))
p[0x15100:0x15108]=bytes((0,0,2,2,1,1,0,0))
for a in range(256):
 t=a*math.pi/128
 for base,radius in [(0x11000,52),(0x11400,4096)]:
  struct.pack_into('>hh',p,base+4*a,round(radius*math.cos(t)),round(radius*math.sin(t)))

def palette(n,cols):
 if len(cols)>15 or n>=128:raise ValueError(n)
 for j,col in enumerate(cols,1):
  struct.pack_into('>H',p,0x10000+32*n+2*j,atlas.word(col))
def quant(key,im,n,opaque=False):
 path=Path('planches')/(key+'.png')
 im.save(path)
 raw,colors,report=quantize(path,im.size,opaque)
 info[key]=report
 palette(n,colors)
 return raw,colors

Path('planches').mkdir(exist_ok=True)
info={}
# Réserver le préfixe C aux sprites et aux aplats. Les parois sont
# directement envoyées à la projection, sans matrice de colonnes temporaire.
c=bytearray(51200*256)
s=bytearray(8500*64)
def tile(n,f):
 c[n*256:n*256+256]=bytes(f(x,y) for y in range(16) for x in range(16))
def fix(n,f):
 s[n*64:n*64+64]=bytes(f(x,y) for y in range(8) for x in range(8))

ceiling=encode(r.color(0x1d));floor=encode(r.color(0x19))
palette(1,[ceiling,ceiling,floor,floor])
for j in range(6):tile(17200+j,lambda x,y:2)
walls={}
for face,page in PAGES.items():
 m=face//2-1
 bright=r.wall(page);dark=r.wall(page+1)
 if face==10:
  # Le métal et le laiton de cette porte n'occupent qu'une petite
  # fraction de sa surface. Conserver les couleurs des deux expositions.
  key='mur%02d'%page
  bright.save(Path('planches')/(key+'.png'))
  raw,light,shade,info[key]=paired_palette(bright,dark)
  palette(16+m,light);palette(48+m,shade)
  walls[m]=raw
  continue
 raw,cols=quant('mur%02d'%page,bright,16+m,True)
 # Encoder la deuxième exposition à partir de la page verticale d'origine.
 # Un même indice clair regroupe plusieurs texels proches.
 buckets=[[] for _ in cols]
 for k,col in zip(raw,dark.getdata()):buckets[k-1].append(encode(col))
 palette(48+m,[tuple(round(sum(z)/len(z)) for z in zip(*bucket)) if bucket else col for col,bucket in zip(cols,buckets)])
 walls[m]=raw
# Décors, objets, gardes et chiens rencontrés dans E1M1.
sprites=sorted((objects|set(range(50,58))|{58,66,74,82,91,92,93,94,95,96,97,98,99,107,115,123,131,132,133,134,135,136,137,28,29,30,22}|set(range(138,146))|{146,154,162,170,178,179,180,181,182,183,184,185,186}|set(range(190,201)))-{0})
sources={}
colors_by_actor={}
groups={}
for k in sprites:
 g=0 if 50<=k<=98 else 1 if 99<=k<=137 else 2 if 138<=k<=186 else 3 if k>=190 else k+4
 groups.setdefault(g,[]).append(k)
for i,ks in enumerate(groups.values()):
 sheet=Image.new("RGBA",(64,len(ks)*64))
 for j,k in enumerate(ks):sheet.paste(r.sprite(k+106 if k>=190 else k),(0,64*j))
 pixels,colors_by_actor[ks[0]]=quant('groupe%03d'%ks[0],sheet,78+i)
 for j,k in enumerate(ks):
  sources[k]=pixels[j*4096:(j+1)*4096]
  layer={16:1,6:2,95:3,134:3}.get(k,0)
  struct.pack_into('>HH',p,0x15200+4*k,layer,(78+i)<<8)
# Conserver les palettes de la P48, même pour les vues déjà importées.
walk=set(range(58,90))|set(range(146,178))
new_angles=sorted(walk-set(sprites))
for k in new_angles:
 base=50 if k<90 else 138
 pal=struct.unpack_from('>H',p,0x15202+4*base)[0]
 colors=colors_by_actor[base]
 pixels=list(r.sprite(k).getdata())
 if not any(a for _,_,_,a in pixels):raise ValueError(('Pose de marche absente',k))
 def nearest(col):
  if not col[3]:return 0
  return min((sum(w*(x-y)**2 for w,x,y in zip((2,4,1),encode(col),rgb)),i+1)
             for i,rgb in enumerate(colors))[1]
 lut={col:nearest(col) for col in set(pixels)}
 sources[k]=bytes(lut[col] for col in pixels)
 struct.pack_into('>HH',p,0x15200+4*k,0,pal)
sprites=sorted(sources)
sources=dict(sorted(sources.items()))
# Couche supérieure et projection au sol indépendantes. Les deux utilisent
# les mêmes coordonnées Q8 dans la grille, jamais les coordonnées de l'écran.
def bank(start,nx,ny,pixel):
 for x in range(nx):
  for y in range(ny):
   tile(start+x*ny+y,lambda u,v:pixel(16*x+u,16*y+v))

def part(src,x0,y0,w,h,nx,ny):
 def read(x,y):
  # Au-delà du zoom, le matériel peut répéter le dernier échantillon.
  if y==255:return 0
  u=x0+((2*x+1)*w)//(nx*32)
  v=y0+((2*y+1)*h)//(ny*32)
  return src[v*64+u]
 return read

# Les silhouettes suspendues et les halos partagent leur centre au sol.
# La largeur utile est symétrique par rapport à la colonne 32. On réserve
# seulement les bandes nécessaires à chaque distance, sans écrasement en X.
lights=[]
for k,base,start in [(16,17000,14500),(6,17100,15748)]:

 ink=[i for i,v in enumerate(sources[k][:32*64]) if v]
 radius=max(max(32-i%64,i%64-31) for i in ink)
 rows=1+max(ink)//64
 blocks=[0]
 for n in range(1,13):
  blocks.append(start)
  bank(start,n,16,part(sources[k],32-radius,0,2*radius,rows,n,16))
  start+=n*16
 lights.append((2*radius,rows,blocks))
# La lumière et les corps sont des images verticales ancrées au sol.
# La fenêtre horizontale se resserre uniquement après saturation des dix bandes.
# Un bloc par largeur utile. Un double de chaque bloc pour les variantes.
# 4 rangées suffisent pour les petits motifs et tous les halos.
def floor_banks(k,base,y0,limit):
 blocks=[0]*21
 for n in range(1,limit+1):
  rows=4 if n<=17 else 8
  blocks[n]=base
  bank(base,n,rows,part(sources[k],1,y0,62,64-y0,n,rows))
  base+=n*rows
 if base>20480:raise ValueError('Préfixe C')
 return tuple(blocks)
halo=floor_banks(16,17300,59,14)
floor_banks(6,17750,59,14)
body=floor_banks(95,18200,50,20)
floor_banks(134,19300,50,20)
# Évite une division entière pour chaque bande visible.
p[0x4b000:0x4b140]=bytes(x//5 for x in range(320))

from fixture import Surface,bake,view,project
def fixture(spec):
 width,rows,blocks=spec
 return Surface(False,width*4,rows*4,0,16,tuple(blocks))
views=[view(max(z,1),focal=atlas.FOCAL,horizon=92,eye=128,room=256) for z in range(4096)]
# Correction de profondeur des décors (1/8 de case). La grille et les
# tests d'occultation conservent la profondeur géométrique.
objects=[views[max(1,z-32)] for z in range(4096)]
bake(p,0xa0000,list(map(fixture,lights)),objects,viewport=184,far=4096)
for profile,blocks,rows in [(2,halo,5),(3,body,14)]:
 for z in range(16,4096):
  v=objects[z]
  if v.ground-max(2,round(v.scale*4*rows))>=184:continue
  bankrows=4 if round(v.scale*248)<=272 else 8
  surf=Surface(True,248,rows*4,0,bankrows,blocks)
  struct.pack_into('>8H',p,0xa0000+(profile<<16)+16*z,*project(v,surf,184))

# Le moteur choisit le cadrage d'après la distance et la largeur du dessin.
# Chaque banque découpe le même original avant zoom, jamais une vue du jeu.
# Chaque fenêtre est assez haute pour couvrir les 184 lignes de jeu dès
# le premier niveau du zoom suivant. Le demi-cadrage brutal créait un trou.
radii=(32,24,18,14,11,8,6,5)
# Les tuiles identiques de tous les cadrages se partagent le même numéro.
# Leurs indices 16 bits sont rangés dans P1, dans l'ordre des écritures SCB1.
# Les surfaces fixes utilisent des plages contiguës, mais certaines
# largeurs ne sont jamais projetées. Protéger toutes les plages réellement
# accessibles, les aplats et le motif vide de remise à zéro du LSPC.
reserved=set(range(16))|{16999}|set(range(17200,17206))
for profile in range(4):
 for z in range(16,4096):
  n,base,rows=struct.unpack_from('>3H',p,0xa0000+(profile<<16)+16*z)
  for offset in ((0,450) if profile==2 else (0,1100) if profile==3 else (0,)):
   reserved.update(range(base+offset,base+offset+n*rows))
free=iter(i for i in range(51200) if i not in reserved)
# Après la dernière paire de contours, la fin de la banque 7 est libre.
tail_first=0x7d000+len(atlas.borders()[1])//160
tail=bytearray()
unique={}
def intern(pattern):
 high=146<=k<178 and (k-146)%8 not in (2,6)
 key=(high,pattern)
 if key in unique:return unique[key]
 if high:
  t=tail_first+len(tail)//256
  if t>=0x80000:raise ValueError('Fin de C saturée')
  tail.extend(pattern)
 else:
  t=next(free,None)
  if t is None:raise ValueError('Préfixe C saturé')
  c[256*t:256*(t+1)]=pattern
 unique[key]=t&65535
 return t&65535

# Une pose supplémentaire prend 352 références au maximum. Les trois
# plages évitent le menu AES et le répertoire des tuiles FIX.
slots=iter(a for lo,hi in ((0x16000,0x19800),(0x1dd400,0x1e0000),(0x1e4400,0x1e8000))
           for a in range(lo,hi-703,704))
bases={k:next(slots) for k in new_angles}
cursors={0x80000:16,0x178000:16}
def columns(pixel,n):
 start=cursors.get(bank_at,0)
 limit={0x80000:65536,0x178000:0x5400}.get(bank_at,352)
 if start+n*16>limit:raise ValueError(('Références de pose',k))
 cursor=start
 for x in range(n):
  for row in range(16):
   pattern=bytes(pixel(16*x+u,16*row+v) for v in range(16) for u in range(16))
   struct.pack_into('>H',p,bank_at+2*cursor,intern(pattern))
   cursor+=1
 cursors[bank_at]=cursor
 return start+int(k in bases)
for k,raw in sources.items():
 bank_at=bases.get(k,0x80000 if k<138 else 0x178000)
 bus=bank_at+(0x100000 if bank_at>=0x100000 else 0)
 struct.pack_into('>I',p,0x15c00+4*k,bus-(2 if k in bases else 0))
 if 146<=k<178 and (k-146)%8 not in (2,6):p[0x15203+4*k]|=0x70
 if k in (6,16,95,134):continue
 xs=[j%64 for j,v in enumerate(raw) if v]
 extent=max(32-min(xs),max(xs)-31)
 if 50<=k<=57:extent=12
 for stage,radius in enumerate(radii):
  if stage>=2 and k in walk:continue
  if stage>=2 and k in (146,154,162,170,178,179,180,181,184,185,186,191,192,193,194,195,196,198,199,200):continue
  if k in (58,66,74,82,92,93,96,97,107,115,123,132,133,135,136,137) and stage>=2:continue
  span=min(extent,radius)
  a=0x7c000+(k*len(radii)+stage)*8
  # Un dessin étroit décentré par une ombre garde sa vraie origine.
  # Six bits pour le décalage, deux bits pour les quarts vides.
  trim=0
  shift=0
  if k<50 and not stage:
   trim=min(2,next(i for i,v in enumerate(raw) if v)//1024)
   if extent>20 and max(xs)-min(xs)<40 and min(xs)>=12:
    shift=min(min(xs)-12,12)
    if max(xs)<52+shift:
     span=20
    else:shift=0
  if k<50 and stage:
   # Les lignes sous la fenêtre centrée ne doivent plus élargir le dessin.
   visible=[j%64 for j,v in enumerate(raw) if v and 32-radius<=j//64<32+radius]
   if visible:span=min(span,max(32-min(visible),max(visible)-31))
  struct.pack_into('>H',p,a,span+(256*trim)+(shift<<10))
  if not any(raw[(32-radius)*64:]):continue
  for idx,n in enumerate((2,4,8,10)):
   if n==10 and not shift:continue
   if stage and n!=8:continue
   if n==8 and stage==0 and extent<=8:continue
   def sample(x,y):
    if y==255 and stage==0:return 0
    sy=32-radius+(2*y+1)*radius//256
    if trim:
     sy+=16*trim
     if sy>=64:return 0
    sx=32+shift-span+(2*x+1)*span//(16*n)
    return raw[sy*64+sx]
   struct.pack_into('>H',p,0x15a00+2*k if n==10 else a+2+2*idx,columns(sample,n))
# Les fenêtres de proximité prennent les rangées manquantes sous la fenêtre
# centrée à la demande. Les motifs identiques partagent le même numéro.
cursor2=0
for k,raw in sources.items():
 if k==91:cursor2=0
 if k in (6,16,95,134):continue
 for stage,radius in enumerate(radii):
  if not stage:continue
  desc=0x7c000+(k*8+stage)*8
  span=struct.unpack_from('>H',p,desc)[0]
  if not span or not struct.unpack_from('>H',p,desc+6)[0]:continue
  rows=round(144/radius)
  struct.pack_into('>HH',p,desc+2,cursor2,2*rows)
  for strip in range(8):
   for j in range(rows):
    pattern=bytearray(256)
    for v in range(16):
     y=256+j*16+v
     sy=32-radius+(2*y+1)*radius//256
     if sy>=64:break
     for u in range(16):
      sx=32-span+(2*(strip*16+u)+1)*span//128
      pattern[v*16+u]=raw[sy*64+sx]
    pattern=bytes(pattern)
    if cursor2>=(0xb000 if k<91 else 0x6400):raise ValueError('Références de proximité')
    struct.pack_into('>H',p,(0xe0000 if k<91 else 0x19a800)+2*cursor2,intern(pattern))
    cursor2+=1
print('Tuiles des objets',len(unique),'libres',sum(1 for _ in free),0x80000-tail_first-len(tail)//256)
for z in range(16,4096):
 height=views[z].height
 stage=next((i for i,r in enumerate(radii) if height*r<=8192),len(radii)-1)
 size=min(256,round(height*radii[stage]/32))
 if stage and size<186:raise ValueError(('Cadrage vertical',z,size))
 struct.pack_into('>HHH',p,0x72000+z*8,size,stage*8,min(8191,round(2048*views[z].scale)))
# Facteurs de distribution de la largeur. L'arrondi se fait à chaque limite.
for total in range(1,161):
 for i,n in enumerate((2,4,8,10)):
  struct.pack_into('>H',p,0x7b000+total*8+2*i,round(256*total/n))

# HUD du jeu DOS. Les chiffres sont remplacés à l'exécution dans la couche FIX.
status=r.pic(98)
status.paste(r.pic(104),(256,8))
status.paste(r.pic(107),(240,4));status.paste(r.pic(107),(240,20))
for x,text in [(2,' 1'),(6,'     0'),(14,'3'),(21,'100'),(26,'48')]:
 for j,ch in enumerate(text):status.paste(r.pic(110 if ch==' ' else 111+int(ch)),((x+j)*8,16))
base=status.copy()
# La zone du portrait a sa propre palette, conservée par plaque.
for x in range(16,21):
 for y in range(40):
  for j in range(8):base.putpixel((x*8+j,y),status.getpixel((52,30)))
raw,hudcolors=quant('barre',base,0,True)
for x in range(40):
 for y in range(5):fix(16+5*x+y,lambda u,v:raw[(8*y+v)*320+8*x+u])
digits=Image.new('RGB',(88,16))
for k in range(11):digits.paste(r.pic(110+k),(8*k,0))
raw,_=quant('chiffres',digits,4,True)
for k in range(11):
 for y in range(2):fix(220+2*k+y,lambda u,v:raw[(8*y+v)*88+8*k+u])
for i in range(8):
 portrait=status.crop((128,0,168,40))
 portrait.paste(r.pic(121+3*i if i<7 else 144),(8,4))
 raw,_=quant('portrait%d'%i,portrait,[2,3,5,6,9,10,11,12][i],True)
 for x in range(5):
  for y in range(5):fix(256+25*i+5*x+y,lambda u,v:raw[(8*y+v)*40+8*x+u])
for f in range(3):
 sheet=Image.new("RGBA",(64,256))
 for gun in range(4):sheet.paste(r.sprite(416+gun*5+(0,2,1)[f]),(0,64*gun))
 raw,_=quant('arme%d'%f,sheet,13+f)
 for gun in range(4):
  for x in range(16):
   for y in range(16):fix(4700+256*(3*gun+f)+16*x+y,lambda u,v:raw[(64*gun+4*y+v//2)*64+4*x+u//2])
sheet=Image.new("RGB",(80,32*16))
for gun in range(4):
 for key in range(4):
  im=status.crop((240,8,320,40))
  im.paste(r.pic(103+gun),(16,0))
  im.paste(r.pic(108 if key&1 else 107),(0,0));im.paste(r.pic(109 if key&2 else 107),(0,16))
  sheet.paste(im,(0,32*(gun*4+key)))
def match(rgb):
 return min(range(len(hudcolors)),key=lambda i:sum((a-b)**2 for a,b in zip(encode(rgb),hudcolors[i])))+1
lookup={c:match(c) for c in set(sheet.getdata())}
raw=bytes(lookup[c] for c in sheet.getdata())
for i in range(16):
 for x in range(10):
  for y in range(4):fix(7800+40*i+x*4+y,lambda u,v:raw[(32*i+8*y+v)*80+8*x+u])
# Couche FIX. Typographie 5 × 7 et cadres en tuiles, générés hors ligne.
# La palette 15 de l'arme est empruntée uniquement pendant l'interruption.
def arcade_tiles(fix,pal):
 from PIL import Image,ImageDraw
 chars={
 'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f',
 'D':'1e11111111111e','E':'1f10101e10101f','F':'1f10101e101010',
 'G':'0f10101711110f','H':'1111111f111111','I':'1f04040404041f',
 'J':'0702020212120c','K':'11121418141211','L':'1010101010101f',
 'M':'111b1515111111','N':'11191513111111','O':'0e11111111110e',
 'P':'1e11111e101010','Q':'0e11111115120d','R':'1e11111e141211',
 'S':'0f10100e01011e','T':'1f040404040404','U':'1111111111110e',
 'V':'11111111110a04','W':'11111115151b11','X':'11110a040a1111',
 'Y':'11110a04040404','Z':'1f01020408101f','?':'0e110102040004',
 '0':'0e11131319110e','1':'040c040404040e','2':'0e11010204081f',
 '3':'1e01010e01011e','4':'02060a121f0202','5':'1f10101e01011e',
 '6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e',
 '9':'0e11110f01010e','+':'0004041f040400','=':'00001f001f0000',
 ' ':'00000000000000'}
 for i,ink in enumerate((5,6,9)):
  for ch,rows in chars.items():
   bits=bytes.fromhex(rows)+bytes(1)
   fix(3650+i*128+ord(ch),lambda u,v:ink if 1<=u<=5 and bits[v]&(32>>u) else 1)
 def write(img,base):
  w,h=img.size
  data=img.tobytes()
  for i in range(w//8):
   for j in range(h//8):
    fix(base+i*(h//8)+j,lambda x,y:data[(8*j+y)*w+8*i+x])
 def lettering(img,s,y,n,col,x=None):
  if x is None:x=(img.width-(len(s)*6-1)*n)//2
  d=ImageDraw.Draw(img)
  for ch in s:
   for row,bits in enumerate(bytes.fromhex(chars[ch])):
    for i in range(5):
     if bits&(16>>i):
      u=x+i*n;v=y+row*n
      d.rectangle((u,v,u+n-1,v+n-1),fill=col)
   x+=6*n
 pal([(2,3,5),(4,6,9),(8,11,15),(15,19,21),(29,30,29),(31,23,6),
      (31,13,3),(20,4,3),(13,24,24),(0,1,2),(31,28,13)])
 for mode,title in enumerate(('VIE PERDUE','CONTINUE ?','GAME OVER')):
  im=Image.new('L',(256,136),1)
  d=ImageDraw.Draw(im)
  d.rectangle((0,0,255,135),outline=10,width=2)
  d.rectangle((2,2,253,133),outline=4,width=2)
  d.rectangle((4,4,251,131),outline=3,width=2)
  d.rectangle((7,7,248,128),fill=2)
  for x in (4,248):
   for y in (4,128):d.rectangle((x,y,x+3,y+3),fill=6)
  d.rectangle((10,10,245,40),fill=1)
  d.rectangle((10,41,245,42),fill=8)
  for x in (14,221):
   for i in range(3):d.polygon([(x+6*i,31),(x+6*i+4,31),(x+6*i+8,19),(x+6*i+4,19)],fill=7)
  lettering(im,title,17,3,8)
  lettering(im,title,15,3,5)
  if mode==1:
   d.rectangle((93,46,162,81),fill=1)
   for x in (25,166):
    d.rectangle((x,62,x+64,63),fill=3)
   for amount in range(2,6):
    band=Image.new("L",(208,24),1)
    ImageDraw.Draw(band).rectangle((2,2,107,21),fill=6)
    lettering(band,'START OU PIECE',9,1,1,14)
    lettering(band,'+'+str(amount)+' VIES',5,2,5,115)
    write(band,3300+(amount-2)*78)
  elif mode==0:
   lettering(im,'REPRISE AU DEPART',55,2,6)
   lettering(im,'VIES RESTANTES',79,1,9)
   # Les deux symboles de vie sont ajoutés en fonction du compteur.
  else:
   lettering(im,'PLUS DE VIE',58,2,9)
   d.rectangle((21,94,234,119),fill=1)
   d.rectangle((24,97,46,116),fill=6)
   lettering(im,'A',100,2,1,30)
   lettering(im,'NOUVELLE PARTIE',100,2,5,51)
  write(im,1280+mode*544)
 for i in range(10):
  im=Image.new('L',(24,32),1)
  lettering(im,str(i),3,4,7)
  lettering(im,str(i),1,4,11)
  write(im,3000+i*12)
 for on in (0,1):
  im=Image.new('L',(16,8),2);d=ImageDraw.Draw(im)
  d.rectangle((1,1,14,5),fill=7 if on else 3)
  if on:d.line((1,1,14,1),fill=6)
  write(im,3120+on*2)
 im=Image.new('L',(16,16),2)
 for y,row in enumerate(('0110110','1111111','1111111','0111110','0011100','0001000')):
  for x,c in enumerate(row):
   if c=='1':ImageDraw.Draw(im).rectangle((1+x*2,2+y*2,2+x*2,3+y*2),fill=7 if y<2 else 8)
 write(im,3130)
 # Visage WL1 et témoin de protection original. Cinq plaques FIX
 # partagent une seule palette. Le dessin du jeu reste fourni localement.
 sheet=Image.new("RGB",(40,200))
 for n in range(1,6):
  face=status.crop((128,0,168,40)).convert("RGB")
  face.paste(r.pic(121),(8,4))
  d=ImageDraw.Draw(face)
  d.rectangle((1,1,38,38),outline=(255,190,20),width=2)
  d.rectangle((3,3,36,36),outline=(255,247,153))
  d.polygon([(19,20),(29,17),(39,20),(39,30),(36,35),(29,39),(22,35),(19,30)],fill=(255,205,20))
  d.polygon([(21,21),(29,19),(37,21),(37,30),(34,34),(29,37),(24,34),(21,30)],fill=(0,22,72))
  for j,bits in enumerate(bytes.fromhex(chars[str(n)])):
   for i in range(5):
    if bits&(16>>i):d.rectangle((24+i*2,21+j*2,25+i*2,22+j*2),fill=(255,255,255))
  sheet.paste(face,(0,40*(n-1)))
 original=p[0x10180:0x101a0]
 pix,_=quant("protection",sheet,12,True)
 p[0x4c040:0x4c060]=p[0x10180:0x101a0]
 p[0x10180:0x101a0]=original
 for n in range(5):
  for x in range(5):
   for y in range(5):
    fix(3140+25*n+5*x+y,lambda u,v:pix[n*1600+(8*y+v)*40+8*x+u])
def overlay_palette(cols):
 for i,c3 in enumerate(cols,1):
  struct.pack_into('>H',p,0x4c000+2*i,atlas.word(c3))
arcade_tiles(fix,overlay_palette)

Path('walls.raw').write_bytes(c)
aes=len(sys.argv)>5 and sys.argv[5]=="aes"
# Sur AES, dédupliquer aussi les portraits du HUD via la table mapped().
first=256 if aes else 512
if aes and any(p[0x1e0200:0x1e0400]):raise ValueError("Table FIX des portraits occupée")
compact=bytearray(s[:first*64])
unique_fix={}
for i in range(first,8500):
 raw=bytes(s[i*64:(i+1)*64])
 if raw not in unique_fix:
  unique_fix[raw]=len(compact)//64;compact.extend(raw)
 idx=unique_fix[raw]
 struct.pack_into('>H',p,0x1e0000+i*2,idx)
 if 4700<=i<7772:
  j=i-4700
  struct.pack_into('>H',p,0x1d0000+j*2,idx|((13+(j//256)%3)<<12))
import accueil
accueil.render(r,p,compact,unique_fix,aes)
print("FIX",len(compact)//64,flush=True)
if len(compact)>4096*64:raise ValueError("FIX")
s=compact.ljust(4096*64,bytes(1))
Path('hud.raw').write_bytes(s)
Path('c.bin').write_bytes(neo.sprites(c))
Path('s.bin').write_bytes(neo.fix(s))
p[0x20000:0x40000]=Path('angles.bin').read_bytes()
atlas.apply(p,views)
profiles,lut,near=atlas.profiles()
center=Path('center.bin').read_bytes()
assert len(center)==25*1024+512 and len(near)==2048
assert not any(p[0x40000:0x47800])
p[0x40000:0x46400]=center[:-512]
p[0x47000:0x47800]=near
p[0x1c000:0x20000]=atlas.angles()
import ray39;ray39.fill(p)
for i,g in enumerate(atlas.GROUP):
 struct.pack_into('>H',p,0x15000+2*i,g*64)
 for side in range(2):
  struct.pack_into('>HH',p,0x15800+side*128+(i+1)*4,(0x3000 if side else 0x1000)+(i<<8),g*64)
assert not any(p[0x69000:0x69000+len(lut)])
p[0x69000:0x69000+len(lut)]=lut
# Une même courbe réversible d'abaissement, de teinte et de position
# de l'arme. Aucune image du niveau dans ces tables.
for phase in range(25):
 t=phase/24
 amount=t*t*(3-2*t)
 down=round(72*amount)
 struct.pack_into('>HH',p,0x68000+4*phase,down,round(16*amount))
 for stage,radius in enumerate(radii):
  skip=0 if not stage else round(2*down/radius)
  delta=round(4096*(down/(radius*8)-skip/16))
  struct.pack_into('>Hh',p,0x68100+32*phase+4*stage,skip,delta)
 if not phase:continue
 for zoom in range(2,255):
  attr=struct.unpack_from('>H',p,0x11800+2*zoom)[0]
  if not attr:continue
  first=max(1,(zoom+14)//16)
  half=(attr>>7)-412-first
  shift=round(half*down/128)
  struct.pack_into('>H',p,0x4d000+512*(phase-1)+2*zoom,(attr+(shift<<7))&65535)
p[::2],p[1::2]=p[1::2],p[::2]
pals=p[0x10000:0x11000]
expanded=atlas.expand(Path('c.bin').read_bytes(),pals,walls)
if any(expanded[tail_first*128:]):raise ValueError('Chevauchement des contours')
extra=neo.sprites(tail)
expanded=expanded[:tail_first*128]+extra+expanded[tail_first*128+len(extra):]
p[0x10000:0x11000]=pals
Path("graphismes.json").write_text(json.dumps(dict(etages=floors,source=hashlib.sha256(source.read_bytes()).hexdigest(),images=info,pages=PAGES,sprites=sprites,groupes=atlas.GROUP,profils=len(profiles),octets_C=len(expanded)),indent=2))
# Les extensions de chute sont dans le préfixe. Fin de C réservée aux contours.
assert len(expanded)==64<<20
for phase in range(1,25):
 t=phase/24
 opacity=.56*t*t*(3-2*t)
 base=0x50000+(phase-1)*4096
 for i in range(2048):
  col=struct.unpack_from('<H',pals,2*i)[0]
  if i//16 in (1,7,8,13,14) or i//16>=16:
   col=atlas.word(tuple(round(x+(y-x)*opacity) for x,y in zip(atlas.rgb(col),(28,1,1))))
  struct.pack_into('<H',p,base+2*i,col)
from audio import banks
m1,v1=banks(source,r,Path('mute.bin').read_bytes())
meta_report=json.loads(Path('graphismes.json').read_text())
meta_report['ym2610']=json.loads(Path('fm.json').read_text())
Path('graphismes.json').write_text(json.dumps(meta_report,indent=2))
from occlusion import prepare
prepare(p,expanded)
parts=[p,Path('s.bin').read_bytes(),m1,v1,b'',expanded]
h=bytearray(4096)
struct.pack_into('<4s10I',h,0,b'NEO\1',*map(len,parts),2026,1,0,0x729)
h[44:57]=b'Wolf3D-NeoGeo'
h[77:81]=b'IR68'
Path('Wolf3D-NeoGeo.neo').write_bytes(h+b''.join(parts))
