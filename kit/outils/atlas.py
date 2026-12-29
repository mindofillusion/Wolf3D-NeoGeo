"""Atlas Wolf3D-NeoGeo. Deux bandes par tuile, projection et filtrage spatial.
Les angles décrivent le rayon. Les tables ne contiennent aucune vue.
"""
import math,struct
from collections import Counter
from functools import lru_cache

TILTS=(0,1.05,-1.05,2.1,-2.1,3.1,-3.1,4.2,-4.2,5.55,-5.55,7.4,-7.4,10.4,-10.4)
MATS=tuple(range(15))+(16,17,19,20,21,22,23,24,25,27)
GROUP=tuple(MATS.index(i) if i in MATS else 0 for i in range(28))
R=115
FOCAL=219

# Noyer toutes les phases dans une même moyenne par filtre provoque des
# retours en U entre deux bandes proches. La priorité est la continuité de U.
# L'angle du contour reste indépendant et conserve les quinze pentes.
@lru_cache(None)
def profiles():
    stride=64*len(MATS)
    def sample(b,phase):
        # Quantification identique au noyau grid32. Unité de phase 1/8
        # de texel, centre du seau de profondeur sur 16 pas.
        step=16*b+8
        if step*100<=104*FOCAL:
            du=tuple(((2*phase+1)*FOCAL+16*j*step)//(16*FOCAL)
                     for j in range(-2,3))
            return du,0
        dx,f=min(((1.35,1),(1.85,2),(2.55,2),(3.35,3),(4.5,4),(6.5,5)),
                 key=lambda a:abs(step-FOCAL*a[0]))
        return tuple(round(i*dx) for i in range(-2,3)),f
    keys=[sample(b,p) for b in range(128) for p in range(8)]
    unique=list(dict.fromkeys(keys))
    rows=[(0,du,level) for du,level in unique]
    # Réserver six profils doubles pour les bandes au contact.
    # Les pentes des contours restent indépendantes du contenu intérieur.
    for du,level in unique[13:15]:
        rows.extend((s,du,level) for s in (-4.2,4.2))
    if len(rows)!=24 or (len(rows)//2+6)*stride+3200!=32000:
        raise ValueError("Capacité des profils")
    lut=bytearray()
    for tilt in TILTS:
        for key in keys:
            n=min((i for i,row in enumerate(rows) if row[1:]==key),
                  key=lambda i:abs(rows[i][0]-tilt))
            base=3200+stride*(n//2)
            lut.extend(struct.pack('>H',base|((n&1)<<15)))
    near=bytearray()
    for du,_ in keys:
        n=min(range(6),key=lambda i:sum((x-y)**2 for x,y in zip(du,rows[i][1])))
        base=(3200+stride*12)//2+stride*(n//2)
        near.extend(struct.pack('>H',base|((n&1)<<15)))
    return rows+rows[:6],lut,near

def angles():
    out=bytearray()
    def tag(a,b):
        gradient=a/b if abs(b)>.00001 else math.copysign(100,a)
        return min(range(len(TILTS)),key=lambda i:abs(gradient-TILTS[i]))
    for a in range(256):
        t=a*math.pi/128
        c,s=math.cos(t),math.sin(t)
        for x in range(64):
            k=(5*x-157.5)/FOCAL
            out.append(tag(s,c+s*k) | tag(-c,s-c*k)<<4)
    return out

def decode(base,m):
    def value(x,y):
        off=(m*64+x)*2048+(y//4)*128+(y%4)*16+64
        return sum((base[off+j]&1)<<i for i,j in enumerate((0,2,1,3)))
    return bytes(value(x,y) for y in range(64) for x in range(64))

def rgb(w):
    return tuple(((w>>(8-4*j))&15)*2+((w>>(14-j))&1) for j in range(3))
def word(v):
    r,g,b=v
    return ((r&1)<<14)|((g&1)<<13)|((b&1)<<12)|((r>>1)<<8)|((g>>1)<<4)|(b>>1)

def filtered(src,p,m):
    # Une somme de 16 compteurs de 12 bits fait une moyenne exacte des
    # indices (via leurs poids colorimétriques), sans moyenner les numéros.
    used=sorted(set(src));free=[j for j in range(1,16) if j not in used]
    unit=[1<<(12*j) for j in range(16)]
    hist=Counter()
    def smooth(k):
        n=len(k)//2
        a=[sum(w*unit[src[y*64+(x+i-n)%64]] for i,w in enumerate(k)) for y in range(64) for x in range(64)]
        b=[sum(w*a[min(63,max(0,y+i-n))*64+x] for i,w in enumerate(k)) for y in range(64) for x in range(64)]
        hist.update(b)
        return b
    # R32. Trois derniers paliers indépendants. Intégrer la surface
    # de chaque texel sous une empreinte de 3 1/3, 4 1/2 et 6 1/2 texels.
    # Les bords de la fenêtre reçoivent le poids de leur fraction visible.
    # 26² < 4096, les compteurs ne débordent pas. Le 68000 conserve
    # exactement les mêmes profils et les mêmes adresses de tuiles.
    layers=[smooth(k) for k in ((1,4,1),(1,2,1),(1,6,6,6,1),
                                (3,4,4,4,3),(3,4,4,4,4,4,3))]
    def colors(mat,shade):
        return [rgb(x) for x in struct.unpack_from('<16H',p,(mat+shade)*32)]
    def mix(h,c):
        weights=[(h>>(12*i))&4095 for i in used]
        return tuple(round(sum(c[i][j]*w for i,w in zip(used,weights))/sum(weights)) for j in range(3))
    def dist(a,b):return sum((u-v)**2 for u,v in zip(a,b))
    c=colors(m,16)
    means={h:mix(h,c) for h in hist}
    palette={j:c[j] for j in used}
    errors={h:min(dist(v,t) for t in palette.values()) for h,v in means.items()}
    for j in free:
        h=max(hist,key=lambda k:errors[k]*hist[k])
        if not errors[h]:break
        palette[j]=means[h]
        for mat,g in enumerate(GROUP):
            if MATS[g]!=m:continue
            for shade in (16,48):
                v=mix(h,colors(mat,shade))
                struct.pack_into('<H',p,32*(mat+shade)+2*j,word(v))
        for k,v in means.items():errors[k]=min(errors[k],dist(v,means[h]))
    code={h:min(palette,key=lambda i:dist(t,palette[i])) for h,t in means.items()}
    return [src]+[bytes(code[h] for h in layer) for layer in layers]

def expand(base,p,walls):
    import neo
    rows,_,_=profiles()
    buf=bytearray([len(MATS),len(rows)])
    for m in MATS:
        for image in filtered(walls[m],p,m):
            buf.extend(image)
    from pathlib import Path
    center_rows=Path('center.bin').read_bytes()[-512:]
    for index,(tilt,du,level) in enumerate(rows):
        buf.append(level)
        buf.extend(v&63 for v in du)
        for i in range(-2,3):
            if index>=24:
                buf.extend(center_rows)
                continue
            scale=R*(1+i*tilt/FOCAL)
            buf.extend(math.floor((y+.5-128)*32/scale+32)&255 for y in range(256))
    buf.extend(borders()[1])
    from pathlib import Path
    Path('atlas.dat').write_bytes(buf)
    packed=neo.zoom5(buf)
    rom=base[:51200*128]+packed
    if len(rom)>64<<20:raise ValueError("Taille de la ROM graphique")
    return rom.ljust(64<<20,bytes(1))

# Couverture des deux bords, sur 7 niveaux. La hauteur est exprimée
# en huitièmes de pixel par demi-mur, la pente en variation relative.
def rim(a,b):
    return int.from_bytes(bytes(a),'little')<<(40*b)

@lru_cache(None)
def borders():
    # Ordre d'insertion des lignes sur les deux tuiles extrêmes.
    order=[int(f'{(n^1):04b}'[::-1],2) for n in range(16)]
    fits={};vram=bytearray(512)
    for zoom in range(12,255):
        a,b=(zoom+14)//16,(zoom+1)//16
        inner=zoom-a-b
        if inner%2:continue
        m=inner//2
        fits[m]=(zoom,sorted(order[:a]),sorted(order[:b]))
        struct.pack_into('>H',vram,2*zoom,(((412+m+a)&511)<<7)|((zoom+15)//16))
    masks={};blocks=bytearray();table=bytearray()
    for slope in TILTS:
        for i in range(1024):
            h=min(112,max(7,i/8))
            heights=[h*(1+(j-2)*slope/219) for j in range(5)]
            m=min(max(fits),int(min(heights)))
            # Pour les pentes fortes, équilibrer les deux extrémités de
            # la bande si le zoom laisse trop peu de lignes de couverture.
            while m<max(fits):
                cap=min(len(fits[m][1]),len(fits[m][2]))
                if max(heights)-m-cap <= max(0,m+1-min(heights)):break
                m+=1
            zoom,top,bot=fits[m]
            def token(part):
                return tuple(max(0,min(7,round(7*(v-m-part)))) for v in heights)
            upper=0;lower=0
            for j,line in enumerate(reversed(top)):
                cov=token(j)
                if not any(cov):break
                upper|=rim(cov,line)
            for j,line in enumerate(bot):
                cov=token(j)
                if not any(cov):break
                lower|=rim(tuple(7+v if v else 0 for v in cov),line)
            mask=(upper,lower)
            if mask not in masks:
                masks[mask]=0xd000+len(blocks)//160
                blocks.extend(upper.to_bytes(80,'little'))
                blocks.extend(lower.to_bytes(80,'little'))
            table.extend(struct.pack('>HH',zoom,masks[mask]))
    if len(blocks)>12288*160:raise ValueError("Trop de masques")
    # Tailles lointaines. Réutiliser le masque entièrement transparent.
    for zoom in (3,5,7,9,11):
        struct.pack_into('>H',vram,2*zoom,((413+zoom//2)<<7)|1)
    return table,blocks,vram

def apply(p,views):
    table,blocks,vram=borders()
    if len(profiles()[0]) !=30:raise ValueError('Disposition des bandes')
    assert not any(p[0x1f0000:0x1f0000+len(table)])
    p[0x1f0000:0x1f0000+len(table)]=table
    p[0x11800:0x11a00]=vram
    for z in range(4096):
        half=min(896,views[z].wall_eighths)
        struct.pack_into('>H',p,0x19800+z*2,4*half)
    assert not any(p[0x47800:0x48800])
    clear=struct.unpack_from('>H',table,2)[0]
    assert not any(blocks[(clear-0xd000)*160:(clear-0xd000+1)*160])
    for j in range(128,1024):
        half=max(1,round(FOCAL*128/(j*32+16)))
        struct.pack_into('>HH',p,0x47800+j*4,2*half+1 if half<7 else 16,clear)
    # La tranche extérieure prolonge la couleur du matériau.
    # Les deux expositions du bois ont leur propre rampe de couverture.
    ramps={7:(1,2,4),8:(1,2,4),44:(10,7,3),45:(7,5,2)}
    for side in range(2):
        for i in range(len(GROUP)):
            pal=(44+side) if i in (13,16) else 7
            struct.pack_into('>H',p,0x15900+side*128+(i+1)*4,(pal<<8)|0x70)
    for pal,wall in ramps.items():
        floor=3
        for offset,src in [(0,2),(7,floor)]:
            col=rgb(struct.unpack_from('>H',p,0x10020+2*src)[0])
            for i in range(1,8):
                out=tuple(round((a*(7-i)+w*i)/7) for a,w in zip(col,wall))
                struct.pack_into('>H',p,0x10000+32*pal+2*(i+offset),word(out))
    print(len(blocks)//160,'paires de bords')

