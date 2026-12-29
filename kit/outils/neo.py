"""Encodage hors ligne des tuiles FIX et sprites. Pas de vue mémorisée."""
import numpy as np

def planes(src):
    # Deux moitiés de 8 pixels, celle de droite est stockée en premier.
    a=src.reshape(-1,16,2,8).transpose(0,2,1,3)[:,::-1,:,:]
    dst=np.empty((*a.shape[:-1],4),dtype=np.uint8)
    for i,shift in enumerate((0,2,1,3)):
        dst[...,i]=np.packbits((a>>shift)&1,axis=-1,bitorder="little")[...,0]
    return dst.tobytes()

def sprites(raw):
    return planes(np.frombuffer(raw,dtype=np.uint8))

def fix(raw):
    src=np.frombuffer(raw,dtype=np.uint8).reshape(-1,8,8)
    pairs=src[:,:,::2]|(src[:,:,1::2]<<4)
    return pairs.transpose(0,2,1)[:,[2,3,0,1],:].tobytes()

def zoom5(buf):
    # Même format intermédiaire et mêmes colonnes que la version Rust.
    count,n=buf[:2]
    if (count,n)!=(25,30):raise ValueError("Format des profils")
    offset=2+count*6*4096
    tex=np.frombuffer(buf,np.uint8,count=count*6*4096,offset=2).reshape(count,6,64,64)
    out=bytearray()
    u=np.arange(64)[:,None]
    col=np.array([2,4,8,12,14])
    for i in range(0,n,2):
        h=256 if i<24 else 512
        stride=6+5*h
        tile=np.zeros((count,64,h,16),dtype=np.uint8)
        for side in range(2):
            pos=offset+side*stride
            p=np.frombuffer(buf,np.uint8,count=stride,offset=pos)
            for x,dx in enumerate(p[1:6]):
                y=p[6+x*h:6+(x+1)*h]
                band=tex[:,p[0],y&63,(u+int(dx))&63]
                band[:,:,y>=64]=0
                tile[:,:,:,15-col[x] if side else col[x]]=band
        out.extend(planes(tile))
        offset+=2*stride
    edges=np.frombuffer(buf,np.uint8,offset=offset).reshape(-1,16,5)
    masks=np.zeros((len(edges)//2,16,16),dtype=np.uint8)
    masks[:,:,col]=edges[::2]
    masks[:,:,15-col]=edges[1::2]
    out.extend(planes(masks))
    return out
