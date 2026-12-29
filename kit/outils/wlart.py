"""Lecture des ressources graphiques de la démo fournie. Aucun code DOS exécuté."""
from pathlib import Path
import struct, zipfile, math
from PIL import Image
def u16(b,i):return struct.unpack_from("<H",b,i)[0]
def u32(b,i):return struct.unpack_from("<I",b,i)[0]

def palette(exe):
    # Flux LZEXE 0.91. Seule la palette de 256 entrées est retenue.
    if exe[28:32]!=b'LZ91':raise ValueError("Édition attendue LZ91")
    start=16*(u16(exe,8)+u16(exe,22))
    i=start-16*u16(exe,start+8)
    out=bytearray()
    count=16;bits=u16(exe,i);i+=2
    def bit():
        nonlocal bits,count,i
        v=bits&1;bits>>=1;count-=1
        if not count:bits=u16(exe,i);count=16;i+=2
        return v
    while len(out)<1048576:
        if bit():
            out.append(exe[i]);i+=1
            continue
        if not bit():
            length=bit()*2+bit()+2
            offset=exe[i]-256;i+=1
        else:
            lo,hi=exe[i:i+2];i+=2
            offset=lo+((hi&248)<<5)-8192
            length=(hi&7)+2
            if length==2:
                code=exe[i];i+=1
                if code==0:break
                if code==1:continue
                length=code+1
        for _ in range(length):out.append(out[offset])
    else:raise ValueError('Flux EXE trop grand')
    pos=out.index(bytes.fromhex('00000000002a002a00002a2a2a0000'))
    pal=out[pos:pos+768]
    if len(pal)!=768 or max(pal)>63:raise ValueError('Palette VGA')
    return bytes((v*255+31)//63 for v in pal)

class Resources:
    def __init__(self,path):
        with zipfile.ZipFile(path) as z:
            self.pal=palette(z.read("WOLF3D.EXE"))
            self.data=z.read("VSWAP.WL1")
            self.total,self.first,self.sound=struct.unpack_from("<3H",self.data)
            self.dict=z.read("VGADICT.WL1")
            self.gfx=z.read("VGAGRAPH.WL1")
            h=z.read("VGAHEAD.WL1")
            self.off=[int.from_bytes(h[i:i+3],"little") for i in range(0,len(h),3)]
        self.pics=list(struct.iter_unpack("<HH",self.chunk(0)))
    def page(self,n):
        if not 0<=n<self.sound:raise ValueError(n)
        pos=u32(self.data,6+4*n)
        size=u16(self.data,6+4*self.total+2*n)
        return self.data[pos:pos+size] if pos else b''
    def color(self,n):return tuple(self.pal[n*3:n*3+3])
    def picture(self,raw,size):
        im=Image.frombytes("P",size,bytes(raw));im.putpalette(self.pal)
        return im.convert("RGB")
    def wall(self,n):
        return self.picture(self.page(n),(64,64)).transpose(Image.Transpose.TRANSPOSE)
    def sprite(self,n):
        page=self.page(self.first+n)
        im=Image.new("RGBA",(64,64))
        if not page:return im
        left,right=struct.unpack_from("<HH",page)
        if not left<=right<64:raise ValueError((n,left,right))
        for x in range(left,right+1):
            ptr=u16(page,4+2*(x-left))
            while u16(page,ptr):
                stop,src,start=struct.unpack_from("<HHH",page,ptr);ptr+=6
                if not 0<=start<stop<=128:raise ValueError((n,x,start,stop))
                for y in range(start//2,stop//2):
                    im.putpixel((x,y),self.color(page[(src+y)&65535])+(255,))
        return im
    def chunk(self,n):
        i=self.off[n];size=u32(self.gfx,i);i+=4
        if size>262144:raise ValueError(size)
        out=bytearray();root=254
        while len(out)<size:
            bits=self.gfx[i];i+=1
            for j in range(8):
                v=u16(self.dict,4*root+2*((bits>>j)&1))
                if v<256:
                    out.append(v);root=254
                    if len(out)==size:break
                else:root=v-256
        return bytes(out)
    def pic(self,n):
        w,h=self.pics[n-3]
        data=self.chunk(n)
        if len(data)!=w*h:raise ValueError((n,w,h,len(data)))
        raw=bytearray(w*h)
        for k in range(4):raw[k::4]=data[k*w*h//4:(k+1)*w*h//4]
        return self.picture(raw,(w,h))
