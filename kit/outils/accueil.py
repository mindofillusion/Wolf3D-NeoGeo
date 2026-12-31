"""Adaptation de la couche FIX depuis VGAGRAPH, VGADICT et la palette WL1."""
from PIL import Image,ImageDraw
import struct
import numpy as np
from atlas import word
from images import encode
from wlart import u16

# Séquence d'entrées de manette par rendu, sans états du monde ni vues.
PAD=bytes.fromhex("00000101010101484848484820000101200001010101010120000101010101012000010101010101010101010101010101010101010104040404040404040404040400040804080408040804080408040804080408040804080408041108040404000408040804080408040804080408040804080408040804080408040804080408044848484848484848484848484848484848080808080808080808080808080808000804080408040804080408040804080408040804080408010120000101010101010120000101010101012000010101010101010101010101010101010101010101010101010101444444444444444444444444444444444444444444444444444444444444444444444444440404040404040404040404040404040004080408040804080408040804080408040804080408040101200001010101010101200001010101010120000101010101010101010101011111010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101012000010120000101010101010120000101010101012000010101010101010101444444444444010101010101010101014444444444444444444444040404040404040404040404000408040804080408040804080408040004080400080808080808080808081010040404040404040404040410100401010101010808080808080808080011111111111111111111110400101010101010101010040404040404040004080408040804080408040804080408040804444444444444444444010101010101010101010101010101010404040404040404040404040404040004080408040804080408040804080408040804080408040101200001010101010120000101010101012000010101010101010101010101010111111111111111010101010101010101010101010101010101010101010101010002020202020202020202020202020202020202020202020202")
RED=(136,0,0); SHADE=(88,12,4); BLACK=(0,0,0); LIGHT=(204,196,188)
GOLD=(252,232,72); RIM=(184,44,28); DARK=(48,0,0); PAPER=(248,248,232)
TEXT=[BLACK,SHADE,RED,GOLD,LIGHT,PAPER,RIM,DARK,(240,116,28),(132,124,116),(32,28,24),(96,92,88),(224,44,24),(64,56,48),(156,152,152)]

def render(r,p,compact,cache,aes=False):
 def intern(raw):
  if raw not in cache:
   cache[raw]=len(compact)//64
   compact.extend(raw)
  return cache[raw]
 def store(addr,words):
  struct.pack_into('>'+str(len(words))+'H',p,addr,*words)
 def pal(addr,colors):store(addr+2,[word(c) for c in colors])
 def font(ch,no=2):
  raw=fonts[no];n=ord(ch);h=u16(raw,0);w=raw[514+n];pos=u16(raw,2+n*2)
  return Image.frombytes('L',(w,h),bytes(255 if i else 0 for i in raw[pos:pos+w*h]))
 fonts={n:r.chunk(n) for n in (1,2)}
 def text(im,s,y,color=LIGHT,x=None,no=2):
  chars=[font(ch,no) for ch in s]
  if x is None:x=(320-sum(ch.width for ch in chars))//2
  for ch in chars:
   im.paste(BLACK,(x+1,y+1),ch);im.paste(color,(x,y),ch);x+=ch.width
 def box(draw,a,b,c,d):
  draw.rectangle((a,b,c,d),fill=SHADE)
  draw.line([(a,d),(a,b),(c,b)],fill=DARK,width=2)
  draw.line([(a,d),(c,d),(c,b)],fill=RIM,width=2)
 def plate(pic):
  im=Image.new('RGB',(320,224),RED);d=ImageDraw.Draw(im)
  d.rectangle((0,10,319,45),fill=BLACK)
  logo=r.pic(pic)
  im.paste(logo,((320-logo.width)//2,(56-logo.height)//2))
  return im,d
 def footer(im):
  d=ImageDraw.Draw(im)
  d.rectangle((0,200,319,223),fill=BLACK)
  d.line((0,200,319,200),fill=RIM)
  d.line((0,201,319,201),fill=DARK)
  for a in (8,224):
   d.line((a,211,a+87,211),fill=RED);d.line((a,212,a+87,212),fill=DARK)
 def exact(im):
  pix=np.array(im,dtype=np.int32).reshape(-1,3)
  col,idx=np.unique(pix,axis=0,return_inverse=True)
  match=np.argmin(((col[:,None,:]-np.array(TEXT))**2).sum(axis=2),axis=1)+1
  data=match[idx.ravel()].astype('uint8').reshape(im.height,im.width)
  return [intern(data[y:y+8,x:x+8].tobytes()) for x in range(0,im.width,8) for y in range(0,im.height,8)]
 def screen(im,n):
  # Quinze palettes locales affectées à la tuile. La palette 0 reste
  # identique pour les champs variables et le clignotement.
  addr=0x1e8000+n*4096;pal(addr+0x900,list(map(encode,TEXT)))
  a=(np.asarray(im,dtype=np.int32)*31+127)//255
  cells=a.reshape(28,8,40,8,3).transpose(2,0,1,3,4).reshape(1120,64,3)
  colors,idx=np.unique(cells.reshape(-1,3),axis=0,return_inverse=True)
  idx=idx.reshape(-1,64);hist=np.zeros((1120,len(colors)),np.int32)
  np.add.at(hist,(np.arange(1120)[:,None],idx),1)
  dist=((colors[:,None,:]-colors)**2*np.array([2,4,1],np.int32)).sum(2,dtype=np.int32)
  def choose(freq):
   keep=[int(freq.argmax())];loss=dist[:,keep[0]]
   for _ in range(14):
    if not (freq*loss).any():break
    j=int((freq*loss).argmax());keep.append(j);loss=np.minimum(loss,dist[:,j])
   return keep
  groups=[choose(hist.sum(0))]
  for _ in range(13 if n==6 else 14):
   loss=np.stack([hist@dist[:,g].min(1) for g in groups],1).min(1)
   if not loss.max():break
   groups.append(choose(hist[loss.argmax()]))
  for step in range(5):
   err=np.stack([hist@dist[:,g].min(1) for g in groups],1)
   ids=err.argmin(1)
   if step<4:groups=[choose(hist[ids==i].sum(0)) if np.any(ids==i) else g for i,g in enumerate(groups)]
  maps=[]
  for i,g in enumerate(groups):
   pal(addr+0x920+32*i,colors[g].tolist());maps.append((dist[:,g].argmin(1)+1).astype('uint8'))
  store(addr,[intern(maps[k][row].tobytes())|((int(k)+1)<<12) for i,(k,row) in enumerate(zip(ids,idx)) if n not in (0,1,3) or i%28<25])
  if n>=4:
   from atlas import rgb
   base=struct.unpack_from('>256H',p,addr+0x900)
   for step in (1,2,3,5,6,7):
    def tone(c):
     if step<4:return tuple(v*step//4 for v in c)
     return tuple(min(31,v+(step-4)*v//12) for v in c)
    store(0x1d6000+(n-4)*4096+512*step,[word(tone(rgb(q))) for q in base])
  print('Ecran',n,len(groups),'palettes',len(compact)//64,flush=True)
 title=Image.new('RGB',(320,224));title.paste(r.pic(99),(0,0));footer(title);screen(title,0)
 im,d=plate(102);box(d,24,58,295,195)
 for x,n in [(65,51),(146,50),(231,52)]:
  pic=r.pic(n);im.paste(pic,(x,64))
 d.line((36,76,283,76),fill=DARK);d.line((36,77,283,77),fill=RIM)
 for i in range(5):text(im,str(i+1)+'.',81+i*24,GOLD,39)
 footer(im);screen(im,1)
 im,d=plate(102);box(d,22,60,297,190)
 text(im,'Nouveau record !',67,GOLD)
 text(im,'Score',89,LIGHT,105)
 for x in [104,144,184]:box(d,x,108,x+31,139)
 text(im,'Haut / Bas : lettre     A : valider',151,LIGHT,no=1)
 text(im,'Gauche : corriger',167,GOLD,no=1)
 screen(im,2)
 def heading(label):
  im=Image.new('RGB',(320,224),RED);d=ImageDraw.Draw(im)
  d.rectangle((0,10,319,45),fill=BLACK)
  d.rectangle((80,3,239,52),fill=DARK,outline=RIM)
  d.rectangle((82,5,237,50),fill=BLACK,outline=(90,86,80))
  for x in (88,231):
   for y in (10,45):d.ellipse((x-1,y-1,x+1,y+1),fill=LIGHT)
  text(im,label,22,RIM)
  text(im,label,20,PAPER)
  return im,d
 im,d=heading('Commandes')
 box(d,12,56,307,195)
 for i,(l,v) in enumerate([('Haut / Bas','Avancer / Reculer'),('Gauche / Droite','Tourner')]):
  text(im,l,62+15*i,GOLD,27,1);text(im,v,62+15*i,LIGHT,164,1)
 d.line((25,91,294,91),fill=DARK);d.line((25,92,294,92),fill=RIM)
 for i,(button,colour,v) in enumerate([('A',(228,42,30),'Tirer / Couteau'),('B',(252,211,20),'Porte / Secret / Ascenseur'),('C',(42,167,72),'Maintenir + G/D   Pas lateral'),('D',(42,106,210),'Arme suivante')]):
  y=96+i*19
  d.ellipse((35,y+1,51,y+17),fill=BLACK)
  d.ellipse((35,y,51,y+15),fill=colour,outline=PAPER)
  text(im,button,y+2,BLACK if i==1 else PAPER,40,1)
  text(im,v,y+2,LIGHT,91,1)
 d.rounded_rectangle((24,173,77,189),radius=6,fill=BLACK,outline=PAPER)
 text(im,'START',176,GOLD,32,1);text(im,'Credit / Jouer / Continuer',176,PAPER,91,1)
 footer(im);screen(im,3)
 for n,name in enumerate(['Etage termine','Passage secret','Evasion reussie'],4):
  im,d=plate(13);box(d,16 if n==6 else 24,59,303 if n==6 else 295,190)
  text(im,name,65,GOLD,x=79 if n==4 else None)
  if n==6:
   d.line((101,87,101,181),fill=DARK);d.line((102,87,102,181),fill=RIM)
   text(im,'EPISODE 1',88,GOLD,27,1)
  for j,l in enumerate(('Temps (s)','Ennemis','Secrets','Tresors','Score')):
   if n==6:text(im,l,[91,115,131,155,171][j],GOLD if j==4 else LIGHT,112,1)
   else:text(im,l,[89,113,129,153,169][j],GOLD if j==4 else LIGHT,44)
  text(im,'A   Continuer',201,PAPER);screen(im,n)
  if n==6:
   sheet=Image.new('RGB',(64,512),SHADE)
   for i in range(8):
    pic=r.sprite(408+i)
    sheet.paste(pic,(0,i*64),pic)
   quant=sheet.quantize(colors=15,dither=Image.Dither.NONE)
   colors=quant.getpalette()
   pal(0x1eeae0,[encode(tuple(colors[j:j+3])) for j in range(0,45,3)])
   pixels=np.asarray(quant,dtype=np.uint8)+1
   for i in range(8):
    block=pixels[i*64:i*64+64]
    store(0x1db000+128*i,[0xf000|intern(block[y:y+8,x:x+8].tobytes()) for x in range(0,64,8) for y in range(0,64,8)])
   # Les fondus calculés avant le chargement de la palette 15 doivent
   # reprendre les mêmes teintes que le dessin animé.
   for step in (1,2,3,5,6,7):
    at=0x1d8000+512*step+480
    p[at:at+32]=p[0x1eeae0:0x1eeb00]
 # Tables complémentaires à partir de $2d2000.
 for k,col in enumerate((LIGHT,GOLD)):
  for j,ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ-/ '):
   im=Image.new('RGB',(8,16),SHADE);g=font(ch,2)
   if g.width>8:g=g.resize((8,g.height),Image.Resampling.NEAREST)
   x=(8-g.width)//2
   im.paste(BLACK,(x+1,2),g);im.paste(col,(x,1),g)
   store(0x1d2000+k*256+j*4,exact(im))
  for j in range(26):
   im=Image.new('RGB',(16,16),SHADE);g=font(chr(j+65))
   x=(16-g.width)//2;im.paste(BLACK,(x+1,2),g);im.paste(col,(x,1),g)
   store(0x1d2200+k*256+j*8,exact(im))
 for k in range(6):
  im=Image.new('RGB',(320,224));footer(im)
  if k&1:text(im,'PRESS START' if aes else 'INSERT COIN',205,GOLD)
  im.paste(BLACK,(8,204,96,220));im.paste(BLACK,(224,204,312,220))
  text(im,'B  Aide' if k<2 else 'B  Retour',208,LIGHT,22,1)
  text(im,'A  Jouer' if k>=4 else 'C  Scores',208,LIGHT,240,1)
  store(0x1da000+k*256,exact(im.crop((0,200,320,224))))
 im=Image.new('RGB',(320,16),BLACK)
 text(im,'DEMO',4,LIGHT,22,1);text(im,'ETAGE 2',4,LIGHT,241,1)
 store(0x1d2600,exact(im))
 for j in (0,1):
  im=Image.new('RGB',(24,16),SHADE)
  if j:im.paste(r.pic(23),(0,0))
  store(0x1d2700+16*j,exact(im))
 store(0x1d3000,[16+x*5+y-23 if y>=23 else 0 for x in range(40) for y in range(28)])
 store(0x1d3900,[0]*(40*23))
 for i,pad in enumerate([PAD,bytes.fromhex("00000101010101010101010804080008040804080408040804080408040804080408040804080408040800111111111111111111111010101010040804000408040804080408040804080408040804080408040804040004080408041010080844440101010101010101010101010101010101012000010120000101010101010120000101010101012000010101010101010101444444440404040404040404040404040004080408040804080408040804080408040804080400040804111111111111110400040804080408040804080408040804080408040804080408040804080408040804080408044444010101010101010101010101010101010101010101010101010101010101010101014848484848200001012000010101010101200001010101010120000101010101010101010101010101010101010101040404040404040404040404040004080408040804080408040804080408040804080408040811110404000408040804080408040804080408040804080408040804080408040804080408040804020248484848484848484848484848484848080808080808080808080808080808000804080408040804080408040804080408040804080408010120000101010101010120000101010101012000010101010101010101010101010101010101010101010101010101444444444444444444444444444444444444444444444444444444444444444444444444444404040404040404040404040404040400040804080408040804080408040804080408040804080401012000010101010101012000010101010101200001010101010101010101010111111111111111010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010120000101200001010101010101200001010101010120000101010101010101014444444444010101010101010101014444444444444444444444440404040404040404040404"),bytes.fromhex("00002000010101010101200001010101010120000101010101010101010101010101080008040804080408040804080408040804080408040804080408040804080400040804080411111111111111010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101010101012000010120000101010101010120000101010101012000010101010101010101444444444444010101010101010101014444444444444444440404040404040404040404040004080408040804080408040804080408040804080408040804111111111104080408040804080408040804080408040804080408040804080400101008080808080808080808080808080808080808111004040404040404040404040404040004080408040804080408040804080408040804080408041111111111101010101010101010101010101010101010101010100808080808080808080808080808080808111111111010101010101010101010101010101010101010101010040404040404000408040804080408040202020202020202024444444444444444444444444444444444444444444444440808080808080808080808080808080808080808080808080808080808080800080408040804080101200001010101010120000101010101012000010101010101010101010101010101111111111111110101010101010101010101010101010101010101010101010100020202020202020202020202020202020404040404040404040404040404040404040404040404040004000408040804080408040804111110101010100404040404040001010101010101010101010101010120000101200001010101010101200001010101010120000101010101010101014848484848484848484848484848484848484848484848484848484848484848484848484848480101010101010101010101010101010101010101010101010101010101040404001008080008040804")]):
  assert len(pad)==745
  at=0x1d5000+1024*i
  p[at:at+len(pad)]=pad

 if aes:
  # FIX opaque. Les quatre lignes partagent les mêmes glyphes. Une palette
  # par ligne permet de déplacer la surbrillance sans redessiner le texte.
  if any(p[0x1dc000:0x1dd200]):raise ValueError("Zone du menu AES occupée")
  im,d=heading('Nouvelle partie')
  text(im,'Difficulte',58,GOLD)
  box(d,27,79,293,188)
  box(d,252,107,283,148)
  for i,label in enumerate(("Can I play, Daddy?", "Don't hurt me.", "Bring 'em on!", "I am Death incarnate!")):
   text(im,label,89+i*24,LIGHT,64)
  text(im,'A ou Start   Jouer       B   Retour',198,PAPER,no=1)
  cells=exact(im)
  for x in range(8,32):
   for y in range(11,23):cells[x*28+y]|=(1+(y-11)//3)<<12
  store(0x1dc000,cells)
  for i in range(4):
   addr=0x1dca00+i*512
   for bank in range(5):
    pal(addr+32*bank,[encode(GOLD if bank==1+i and c==LIGHT else c) for c in TEXT])
   face=r.pic(31+i).quantize(colors=15,dither=Image.Dither.NONE)
   colors=face.getpalette()[:45]
   pal(addr+160,[encode(tuple(colors[j:j+3])) for j in range(0,len(colors),3)])
   pixels=np.array(face,dtype=np.uint8)+1
   store(addr+192,[0x5000|intern(pixels[y:y+8,x:x+8].tobytes()) for x in range(0,24,8) for y in range(0,32,8)])
   cursor=Image.new('RGB',(24,96),SHADE)
   cursor.paste(r.pic(23),(0,i*24))
   store(addr+216,exact(cursor))
