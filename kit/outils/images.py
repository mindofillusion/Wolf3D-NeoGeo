"""Adaptation de planches PNG fournies par le créateur du jeu."""
from pathlib import Path
import struct
from PIL import Image
from atlas import word

def encode(rgb):
    return tuple((v*31+127)//255 for v in rgb)

def quantize(path,size,opaque):
    with Image.open(path,formats=["PNG"]) as im:
        if im.size!=size or getattr(im,'n_frames',1)!=1:
            raise ValueError(f"{path} doit mesurer {size} en une image")
        pixels=list(im.convert("RGBA").getdata())
    if any(p[3] not in ((255,) if opaque else (0,255)) for p in pixels):
        raise ValueError(f"Alpha incompatible dans {path}")
    values=[encode(p[:3]) for p in pixels if p[3]]
    if not values:raise ValueError(f"{path} entièrement transparent")
    # Les pixels transparents ne consomment aucune couleur. Pas de tramage.
    colors=sorted(set(values))
    original=len(colors)
    if original>15:
        flat=Image.new("RGB",(len(values),1))
        flat.putdata([tuple(v*8 for v in c) for c in values])
        q=flat.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        colors=sorted(set(tuple((v+4)//8 for v in c) for c in q.convert("RGB").getdata()))
    lookup={}
    error=0
    for c in set(values):
        d,i=min((sum(w*(a-b)**2 for w,a,b in zip((2,4,1),c,k)),j+1) for j,k in enumerate(colors))
        lookup[c]=i
        error=max(error,d)
    raw=bytes(lookup[encode(p[:3])] if p[3] else 0 for p in pixels)
    return raw,colors,dict(couleurs_source_rgb5=original,couleurs_sortie=len(colors),erreur_max_ponderee=error)


def paired_palette(bright,dark,weight=55):
    """Deux orientations d'une paroi partagent les mêmes indices de tuile.

    On compresse les couples de couleurs en six dimensions et on donne
    un poids minimal aux nuances rares des petits éléments de décor.
    """
    from collections import Counter
    if bright.size!=dark.size or bright.mode!='RGB' or dark.mode!='RGB':
        raise ValueError('Paire de textures RGB incompatible')
    pixels=[encode(a)+encode(b) for a,b in zip(bright.getdata(),dark.getdata())]
    freq=Counter(pixels)
    colors=sorted(freq)
    factors=(2,4,1)*2
    def loss(a,b):
        return sum(w*(x-y)**2 for w,x,y in zip(factors,a,b))
    def mass(c):return freq[c]+(weight if family(c)!=2 else 1)
    def centroid(group):
        total=sum(mass(c) for c in group)
        return tuple((sum(c[j]*(mass(c)) for c in group)+total//2)//total for j in range(6))
    def error(group):
        mean=centroid(group)
        return sum((mass(c))*loss(c,mean) for c in group)
    # Fusion déterministe au moindre accroissement de l'erreur cumulée.
    # Familles de la porte WL1 : neutres, laiton et panneau cyan.
    def family(c):
        r,g,b=c[:3]
        if r==g==b:return 0
        return 1 if r>b else 2
    groups=[[c] for c in colors]
    while len(groups)>15:
        costs=list(map(error,groups))
        _,i,j=min((error(groups[i]+groups[j])-costs[i]-costs[j],i,j)
                  for i in range(len(groups)) for j in range(i) if family(groups[i][0])==family(groups[j][0]))
        groups[j]+=groups.pop(i)
    palette=list(map(centroid,groups))
    index={c:min(range(len(palette)),key=lambda i:(family(c)!=family(palette[i]),loss(c,palette[i]))) for c in colors}
    raw=bytes(1+index[c] for c in pixels)
    maximum=max(loss(c[:3],palette[index[c]][:3]) for c in colors)
    return raw,[v[:3] for v in palette],[v[3:] for v in palette],dict(
        couleurs_source_rgb5=len({c[:3] for c in colors}),
        couleurs_sortie=len(palette),erreur_max_ponderee=maximum,
        paires_source=len(colors),erreur_max_sombre=max(loss(c[3:],palette[index[c]][3:]) for c in colors))
