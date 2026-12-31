#![no_std]
mod cadence;
mod coverage;
// Wolf3D-NeoGeo. Grille nord positif, Q8. Caméra reculée, portes au centre de la case.
use core::ptr::{read_volatile as rd,write_volatile as wr};
use ir68_2d::input::Profile;
use ir68_fps::{Map,Pages,slide,ready,index};
#[path="kernels.rs"] mod fixed;
extern "C" {
 fn ir68_candidates();
 fn ir68_snapshot();
 fn ir68_tag(a:i32);
 fn ir68_tracked(delta:i32)->i32;
 fn ir68_untag(a:i32);
 fn ir68_recall(pose:i32,angle:i32)->i32;
 fn ir68_store(pose:i32,angle:i32);
 fn ir68_tick_list();
 fn ir68_pursue(a:i32);
 fn ir68_walk(a:i32,stride:i32);
 fn ir68_open(x:i32,y:i32,xx:i32,yy:i32)->i32;
 fn ir68_gun(src:i32);
 fn ir68_emit(slot:i32,dest:i32,x:i32,step:i32,n:i32,z:i32,control:i32,zoom:i32,rows:i32,src:i32,palette:i32)->i32;
 fn ir68_aim(c:i32,d:i32);
 fn ir68_mobile();
 fn ir68_actor_late(z:i32)->i32;
 fn copy_grid(src:i32);
 fn grid32(map:i32,rays:i32,hits:i32,seen:i32,pose:i32);
 fn wall64(hits:i32,heights:i32,sizes:i32,page:i32,zoom_table:i32);
 fn divpos(n:i32,z:i32)->i32;
}
const BASE:i32=0x100210;
const MAP:i32=0x102000;
const PAGE:i32=0x100400;
const HITS:i32=0x100600;
const SEEN:i32=0x10a000;
const A:i32=0x3c0000;
const D:i32=A+2;
static PROFILE:Profile=Profile::preset(0);
#[inline(always)] unsafe fn h(a:i32)->i32{rd(a as *const u16) as i32}
#[inline(always)] unsafe fn b(a:i32)->i32{rd(a as *const u8) as i32}
#[inline(always)] unsafe fn put(a:i32,v:i32){wr(a as *mut u16,v as u16)}
#[inline(always)] unsafe fn pb(a:i32,v:i32){wr(a as *mut u8,v as u8)}
#[inline(always)] unsafe fn s(k:i32)->i32{h(BASE+2*k)}
#[inline(always)] unsafe fn w(k:i32,v:i32){put(BASE+2*k,v)}
#[inline(always)] unsafe fn pet(){pb(0x300001,0)}
#[inline(always)] unsafe fn fix(x:i32,y:i32,v:i32){put(A,ir68_2d::fix::address(x,y));put(D,v)}
#[inline(always)] fn mul(a:i32,b:i32)->i32{fixed::ir68_wide(a as i16,b as i16)}
#[inline(always)] unsafe fn pages()->&'static mut Pages{&mut *(PAGE as *mut Pages)}
#[inline(never)] unsafe fn load(n:i32){
 let level=if n<h(0x14000){n}else{0};
 let spawn=0x14002+(level<<3);
 pet();copy_grid(rom(level));pet();
 w(142,0);w(141,0);w(139,0);w(120,0);w(121,0);w(122,0);w(123,0);w(127,0);
 w(130,0);w(133,0);w(92,0);w(96,0);w(97,0);w(1,0);w(2,h(spawn));w(3,h(spawn+2));w(4,h(spawn+4));w(5,level);w(6,100);w(7,48);
 w(8,0);w(9,0);w(10,0);w(11,0);w(12,0);w(13,25);w(14,0);w(15,0);
 w(17,65535);w(29,65535);w(30,0);w(31,65535);
 if s(56)!=0{w(44,0);shield()}
 w(38,s(54));w(56,0);if s(98)!=2{w(39,0)}w(40,0);w(41,0);w(42,65535);w(43,0);w(44,0);w(45,65535);w(46,0);w(48,0);w(49,0);w(50,s(4));w(51,0);w(52,0);w(53,0);
 init_level();put(SEEN,0);w(19,2);spawn_actors();

}
// 64 entrées par page, sans hypothèse sur le contenu initial de la RAM.
#[inline(never)] unsafe fn reset_strips(){
 let mut i=0;
 while i<384{put(0x10b030+i,0);put(0x101e30+i,0);i+=6}
}
#[no_mangle] pub unsafe extern "C" fn ir68_init(){
 put(A+4,1);
 let mut c=0;
 while c<4096{put(0x400000+c,h(0x10000+c));c+=2}
 put(0x401ffe,h(0x10026));put(0x100204,h(0x10024));put(0x100206,h(0x10026));
 let mut p=0;
 while p<=96{
  let mut i=1;
  while i<=84{
   put(A,0x8400+p+i);
   if i<=20{
    put(D,(i-1)<<11);put(A,0x8000+p+i);put(D,4095);
    put(A,(p+i)<<6);let mut j=0;
    while j<14{put(D,17200+j);put(D,0x100);j+=1}
   }else{let x=i-21;put(D,((x<<2)+x)<<7)}
   i+=1
  }
  let mut q=21;
  while q<=94{
   put(A,((p+q)<<6)+if q<=84{32}else{20});
   let mut row=if q<=84{16}else{10};
   while row<32{put(D,16999);put(D,0);row+=1}
   q+=1;pet()
  }
  p+=96
 }
 let mut k=0;
 while k<96{put(PAGE+2+k*2,0);k+=1}
 put(PAGE,96);
 // Les entrées non affichées des bandes doivent rester transparentes
 // quand le zoom vertical lit au-delà du dernier texel utile.
 reset_strips();
 let mut band=192;
 while band<320{
  pb(0x100a00+band-192,0);put(A,band<<6);
  let mut n=0;
  while n<16{put(D,16999);put(D,0);n+=1}
  put(A,0x8200+band);put(D,0);band+=1;pet()
 }
 let mut x=0;
 while x<40{
  let mut y=0;
  while y<5{fix(x,23+y,16+mul(x,5)+y);y+=1}
  x+=1
 }
 // Les options simples suivent les six octets de réglages spéciaux.
 // Les lire une seule fois. La partie et les crédits utilisent le même lot.
 if cfg!(aes){w(54,3);w(55,2);w(102,0)}else{
 let v=b(0x10fd8a);
 w(54,if v<4{v+2}else{3});
 let difficulty=b(0x10fd8b);w(55,if difficulty>3{2}else{difficulty});
 w(102,if b(0x10fd8c)==1{1}else{0})}
 w(103,0);w(104,0);
 w(58,7);w(59,s(57));
 load(0);title();w(0,0x1717);
}
#[inline(never)] unsafe fn use_gate(){
 let a=HITS+32*8;
 let f=h(a+6)&62;
 let extra=if f==56||f>=10&&f<=12{128}else{0};
 if h(a)>310+s(21)+extra{return}
 if f==16{if s(98)==0{finish()}return}
 if f!=10&&f!=12&&f!=56&&h(a+6)&64==0{return}
 let e=h(a+4);let side=e&3;
 let step=if side==0{512}else if side==1{8}else if side==2{-512}else{-8};
 let cell=(e&!7)+step;
 if cell<512||cell>=32256||(cell&504)==0||(cell&504)==504{return}
 if f==10||f==12||f==56{
  let lock=b(rom(s(5))+0xb000+(cell>>3))&3;
  if lock==0||lock&s(8)!=0{request(cell,f)}else{sound(17)}
  return
 }
 push_wall(cell,step,f)
}
#[inline(never)] unsafe fn motion(key:i32,preview:bool){
 let mut a=s(4);
 let t=if key&4!=0{1}else if key&8!=0{-1}else{0};
 if key&64==0{
  a=(a+(t<<2))&255;
  if preview{w(126,(a-(t<<1))&255)}else{w(4,a)}
 }
 let front=if key&1!=0{1}else if key&2!=0{-1}else{0};
 let strafe=if key&64!=0{t}else{0};
 if front!=0||strafe!=0{
  let u=(0x11000+(a<<2)) as *const i16;
  let c=rd(u);let d=rd(u.add(1));
  let dx=(mul(c as i32,front)-mul(d as i32,strafe)) as i16;
  let dy=(mul(d as i32,front)+mul(c as i32,strafe)) as i16;
  let (x,y)=ir68_fps::contact::slide_body(&*(MAP as *const Map),(s(2) as u16,s(3) as u16),(dx,dy),48,radius,mul);
  if ir68_blocked(x as i32,y as i32)!=0{return}
  if preview{
   w(124,(s(2)+x as i32)>>1);w(125,(s(3)+y as i32)>>1);return
  }
  w(2,x as i32);w(3,y as i32);
  let loc=MAP+((index(x,y) as i32)<<3)+5;
  if b(loc-1)==3&&s(68)!=0{finish();return}
  let item=b(loc);
  if item>=8&&pickup(item){w(130,0);w(133,0);w(92,0);pb(loc,0);pb(loc+2,0)}
 }
}
// R31. Le fond bicolore est produit par interruption.
// Le contrôle par ligne conserve 32 bandes pour les deux groupes réunis.
const GROUND:i32=0x100800;
#[inline(always)] fn ground_page(page:i32)->i32{if page==0{192}else{256}}
extern "C"{fn ir68_scb3_100400_96_100800_64();}
// R29. Le LSPC facture une bande sur chaque ligne de sa hauteur SCB3,
// y compris les rangées transparentes. Le fond bicolore libère 20
// places au-dessus de l'horizon. Éviter de réserver une colonne
// sur toute l'image pour un objet qui n'en couvre que quelques lignes.
// Au plus neuf objets, deux intervalles par objet. 18 x 6 octets en RAM.
extern "C"{
 fn ir68_begin_spans();
 fn ir68_book(control:i32,n:i32,x:i32,step:i32,width:i32)->i32;
}
// Une commande par surface et profondeur, que la source soit en haut
// ou en bas. Le budget, les attributs de zoom et l'occultation sont communs.
#[inline(never)] unsafe fn part(page:i32,avail:i32,cx:i32,z:i32,k:i32,profile:i32)->i32{
 let param=0xa0000+(profile<<16)+(z<<4);
 let count=h(param);
 if count==0||count>avail{return avail}
 let first=avail-count;
 let mut base=h(param+2);
 if k==6&&profile==2{base+=450}

 if k==134{base+=1100}
 let rows=h(param+4);
 let mut control=h(param+6);
 if s(52)!=0{
  let z0=z-32;
  let shift=divpos(mul(219,s(52))+(z0>>1),z0);
  control+=shift<<7
 }
 let zoom=h(param+8);
 let total=h(param+10);
 let step=h(param+12);
 let pal=h(0x15202+(k<<2));
 if cx-(total>>1)>=320||cx+((total+1)>>1)<=0{return avail}
 if ir68_book(control,count,cx-(total>>1),step,total)==0{return avail}
 // Les 32 premières bandes sont réservées aux objets au sol.
 let idx=first+mul(32,1-(profile>>1));
 first+ir68_emit(ground_page(page)+idx,GROUND+idx*2,cx-(total>>1),step,count,z,control,zoom,rows,base,pal)
}
// Liste triée en RAM. La profondeur, le centre et la référence de cellule
// sont enregistrés ensemble avant la sélection des bandes disponibles.
const LIST:i32=0x100900;
#[inline(always)] unsafe fn visible(){
 let sparse=s(120)!=0 && h(LIST+64)>=2304;
 if sparse{ir68_candidates()}
 ir68_mobile();
 // La liste du pas principal est utilisable tant que ses neuf
 // premiers résultats sont tous proches. Sinon refaire la sélection
 // avec les positions à jour, y compris au bord du carré de recherche.
 if !sparse && s(120)!=0 && h(LIST+64)>=2304{ir68_candidates();ir68_mobile()}
}
#[inline(never)] unsafe fn orientation(cell:i32,dir:i32)->i32{
 let x=s(22)-h(cell);
 let y=s(23)-h(cell+2);
 let q=ir68_3d::octant::facing(x,y,mul);
 50+((q-dir)&7)
}
// Un seul rectangle par page. Les bandes rejetées par les murs ou le
// cadre ne doivent jamais contribuer à la couverture du premier plan.
const MASK:i32=0x100350;
#[inline(never)] unsafe fn remember(pos:i32,code:i32,x:i32,step:i32,size:i32){
 let radius=h(code);
 if radius==0{return}
 if h(pos)&h(pos+2)&h(pos+4)&h(pos+6)&h(pos+8)&h(pos+10)&h(pos+12)&h(pos+14)==0{return}
 put(MASK+2,x+((mul(step,h(code+2))+128)>>8));
 put(MASK+4,x+((mul(step,h(code+4))+128)>>8));
 put(MASK,coverage::safe_half(mul(size,radius)))
}
// Le dernier groupe réservé est le plus proche. Les objets recouvrent le sol.
#[inline(never)] unsafe fn upright(page:i32,avail:i32,cx:i32,z:i32,k:i32,bias:i32)->i32{
 let proj=0x72000+((z-bias)<<3);
 let size=h(proj);
 let stage=h(proj+2);
 let data=0x7c000+(k<<6)+stage;
 let meta=h(data);let span=meta&255;
 let scale=h(proj+4);
 let shift=meta>>10;
 let mut total=((mul(scale,span)+128)>>8).clamp(2,128);
 let mut center=cx;
 if shift!=0{
  center+= (mul(scale,shift)+256)>>9;
  total=((mul(scale,span)+128)>>8).clamp(2,160)
 }
 let mut n=8;
 let mut offset=4;
 if stage==0{
  if total>128{n=10;offset=6}
  if total<=64{n=4;offset=2}
  if total<=32{n=2;offset=0}
 }
 if n>avail{return avail}
 let mut tile=if n==10{h(0x15a00+(k<<1))}else{h(data+2+offset)};
 if tile==0{return avail}
 tile=rd((0x15c00+(k<<2)) as *const i32)+(tile<<1);
 let pal=h(0x15202+(k<<2));
 let step=h(0x7b000+(total<<3)+offset);
 let mut x=center-(total>>1);
 let mut acc=128;
 let mut i=0;
 let first=avail-n;
 let mut slot=ground_page(page)+32+first;
 let mut pos=GROUND+64+first*2;
 // Une bande de proximité glisse par rangées entières dans une
 // fenêtre prolongée. Le reliquat de projection se fait en pixels.
 let mut top=412+(size>>1);
 let mut skip=0;
 let mut more=0;
 let mut stride=0;
 if s(48)!=0{
  let v=0x68100+(s(48)<<5)+(stage>>1);
  skip=h(v);
  top+=(mul(size,rd((v+2) as *const i16) as i32)+2048)>>12;
  if skip>0{more=if k>=91{0x29a800}else{0xe0000}+(h(data+2)<<1);stride=h(data+4)}
 }
 // Les rangées transparentes retirées à la construction sont compensées
 // en pixels à la profondeur courante. L’ancrage du pied reste au sol.
 let trim=if meta&512!=0{size>>1}else if meta&256!=0{(size+2)>>2}else{0};
 let height=((top-trim)<<7)|((size-trim+15)>>4);
 if x>=320||x+total<=0{return avail}
 if ir68_book(height,n,x,step,total)==0{return avail}
 if skip==0{
  // En ordre décroissant, la première bande du groupe est la
  // seule directement réutilisable si elle est invisible.
  if s(143)<=0x1420{return first+ir68_emit(slot,pos,x,step,n,z,height,size-1,0,tile,pal)}
  // Ligne source 255 transparente sur le plan normal. Les tuiles
  // au-delà du dernier pixel du zoom ne contribuent donc pas.
  let mut stride_x=step;
  if stage==0&&trim==0&&size<128&&coverage::fits_height(h(MASK),size){
   stride_x+=65536
  }
  let result=first+ir68_emit(slot,pos,x,stride_x,n,z,height,size-1,0,tile,pal);
  if n==8&&size>=128&&h(MASK)==0&&s(48)==0&&x>=0&&x+total<=320{
   remember(pos,0xf6000+(k<<6)+stage,x,step,size)
  }
  return result
 }
 while i<n{
  acc+=step;let width=acc>>8;acc&=255;
  if x+width>0&&x<320{
   let sample=(x+(width>>1)).clamp(0,319);
   if z<=h(HITS+(b(0x4b000+sample)<<3)){
    put(A,0x8000+slot);put(D,((width-1)<<8)|(size-1));
    put(A,0x8400+slot);put(D,x<<7);
    // Le rendu décalé de la chute écrit directement dans les tuiles.
    put((if slot<256{0x10b030}else{0x101e30})+mul(6,slot&63),0);
    put(A,slot<<6);
    let mut row=0;
    {
     while row<16{
      let y=row+skip;
      let id=if y<16{h(tile+(y<<1))}else{h(more+((y-16)<<1))};
      put(D,id);
      put(D,pal);
      row+=1
     }
    }
    put(pos,height)
   }
  }
  x+=width;tile+=32;more+=stride;slot+=1;pos+=2;i+=1;
 }
 first
}
// Les rayons partent du joueur, indépendamment du recul optique et du tri vidéo.
#[inline(always)] fn radius(c:&[u8;8])->u16{
 if c[4]==2{return 64}
 if c[5]>0&&c[5]<8{if c[7]==99{40}else{48}}else{0}
}
// Q8 dans le monde, temps en tics de 1/70 s. Six portes simultanées.
// Porte : décalage, matériau, course (0..64), attente ou fermeture (301).
const DOOR:i32=0x100b00;
const MOB:i32=0x10c200;
const BUSY:i32=0x10b200;
#[inline(always)] fn cell(x:i32,y:i32)->i32{(x>>8)+((y>>8)<<6)}
#[inline(always)] fn mx(i:i32)->i32{((i&63)<<8)+128}
#[inline(always)] fn my(i:i32)->i32{((i>>6)<<8)+128}
#[inline(always)] unsafe fn endmob()->i32{MOB+(s(34)<<5)}
#[inline(never)] unsafe fn spawn_actors(){
 w(32,0);w(33,0);w(34,0);w(35,0x2175);w(36,s(55));w(37,0);
 let mut g=DOOR;
 while g<DOOR+48{put(g,0);g+=8}
 let mut i=0;
 while i<4096{pb(BUSY+i,0);i+=1}
 pet();i=0;
 let mta=meta();let src=rom(s(5));while i<h(mta){
  let j=h(mta+8+2*i);i+=1;
  let m=MAP+(j<<3);
  let id=b(m+5);let kind=if id==2{1}else if id==3{0}else{id-2};
  pb(m+7,0);pb(m+5,0);
  let f=b(src+0x9000+j);
  // Le plan WL1 encode les renforts moyen et difficile par paliers de 16.
  let skip=f>=if s(55)<2{16}else if s(55)==2{32}else{48};
  if skip||s(34)>=120{continue}
  let a=endmob();w(34,s(34)+1);
  put(a,mx(j));put(a+2,my(j));put(a+4,(f&3)<<1);put(a+6,if f&4==0{0}else{1});
  put(a+8,if kind==1{1}else if kind==2{100}else if kind==3{850+mul(s(55),100)+if s(55)==3{50}else{0}}else{25});put(a+10,0);put(a+12,0);put(a+14,kind);put(a+24,b(src+0xb000+j)&4);put(a+26,b(src+0xa000+j));put(a+28,0);
  put(a+16,j);put(a+18,0);put(a+20,0);put(a+22,0);pb(BUSY+j,1)
 }
 pet()
}
#[inline(never)] unsafe fn faces(o:i32,v:i32){
 w(130,0);w(133,0);w(92,0);let a=MAP+o;pb(a-512,v);pb(a+514,v);pb(a-7,v);pb(a+11,v);if v!=0{pb(a-506,128);pb(a+518,128);pb(a-2,128);pb(a+14,128)}
}
#[inline(never)] unsafe fn request(o:i32,f:i32){
 let mut g=DOOR;let mut free=0;
 while g<DOOR+48{
  if h(g)==o{put(g+6,0);return}
  if h(g)==0{free=g}
  g+=8
 }
 if free!=0{sound(3);put(free,o);put(free+2,f);put(free+4,0);put(free+6,0);w(11,s(11)+1)}
}
#[inline(never)] unsafe fn occupied(j:i32)->bool{
 if b(BUSY+j)!=0{return true}
 let x=mx(j);let y=my(j);
 if (s(2)-x).abs()<196&&(s(3)-y).abs()<196{return true}
 let mut a=MOB;
 let end=endmob();while a<end{
  if h(a+8)>0&&(h(a)-x).abs()<190&&(h(a+2)-y).abs()<190{return true}
  a+=32
 }
 false
}
// Le DDA signale les portes rencontrées, même si le rayon passe.
// Un changement de face reste invalidant sans condition dans faces().
#[inline(always)] unsafe fn door_phase(){
 if s(137)!=0{w(130,0);w(133,0);w(92,0)}
}
#[inline(never)] unsafe fn gates(){
 let mut g=DOOR;
 while g<DOOR+48{
  let o=h(g);
  if o!=0{
   let t=s(33);
   let mut u=h(g+4);let mut wait=h(g+6);
   if wait>=300{
    if occupied(o>>3){wait=0}
    else{
     if u==64{faces(o,h(g+2));sound(2)}
     u=(u-t).max(0);
     if u==0{put(g,0);w(70,0)}
    }
   }else if u<64{
    if u==0{w(70,0)}u=(u+t).min(64);
    if u==64{faces(o,0)}
   }else{wait+=t}
   if u!=h(g+4){door_phase()}put(g+4,u);put(g+6,wait);pb(MAP+o+4,(u&63)<<2)
  }
  g+=8
 }
}
#[inline(never)] unsafe fn time70(){
 // 14000 = 11837 + 2163. Pour 2 et 3 balayages, une seule
 // retenue suffit. Conserver la division exacte après un arrêt long.
 let ticks=s(19);
 if ticks==2||ticks==3{
  let rem=s(32)+if ticks==2{4326}else{6489};
  if rem>=11837{w(32,rem-11837);w(33,ticks+1)}
  else{w(32,rem);w(33,ticks)}
  return
 }
 let a=s(32)+mul(ticks.clamp(1,6),14000);
 let t=divpos(a,11837);
 w(32,a-mul(t,11837));w(33,t)
}
#[inline(never)] unsafe fn random()->i32{
 let x=(mul(s(35),25173)+13849)&65535;w(35,x);x>>8
}
// Les distances aux frontières sont multipliées par |dx*dy| pour
// comparer sans division. Le même segment sert à la vue et aux tirs.
#[inline(never)] unsafe fn clear(x:i32,y:i32,xx:i32,yy:i32,solid:bool)->bool{
 if !solid{
  // 0 réserve les angles et les portes au calcul exact ci-dessous.
  let line=ir68_open(x,y,xx,yy);
  if line!=0{return line>0}
 }
 let mut j=cell(x,y);let end=cell(xx,yy);
 let dx=(xx-x).abs();let dy=(yy-y).abs();
 let ax=if x<xx{1}else{-1};let ay=if y<yy{64}else{-64};
 let mut u=mul(if ax>0{256-(x&255)}else{x&255},dy);
 let mut v=mul(if ay>0{256-(y&255)}else{y&255},dx);
 let mut count=0;
 while j!=end{
  let p=MAP+(j<<3);
  if count>=64||j<0||j>=4096{return false}
  count+=1;
  if dx!=0&&(u<=v||dy==0){
   let wall=b(p+if ax>0{1}else{3});
   if wall!=0{
    if wall!=10&&wall!=12&&wall!=56{return false}
    let phase=b(p+4+(ax<<3));
    let plane=u+(dy<<7);
    if phase==0||(dy!=0&&plane>v){return false}
    let offset=divpos(plane,dx);
    let at=if ay>0{y+offset}else{y-offset};
    if (at&255)+phase<256{return false}
   }
   if u==v&&dy>0&&b(p+if ay>0{0}else{2})!=0{return false}
   j+=ax;u+=dy<<8
  }else{
   let wall=b(p+if ay>0{0}else{2});
   if wall!=0{
    if wall!=10&&wall!=12&&wall!=56{return false}
    let phase=b(p+4+(ay<<3));
    let plane=v+(dx<<7);
    if phase==0||(dx!=0&&plane>u){return false}
    let offset=divpos(plane,dy);
    let at=if ax>0{x+offset}else{x-offset};
    if (at&255)>=phase{return false}
   }
   j+=ay;v+=dx<<8
  }
  if solid&&b(MAP+4+(j<<3))==2{return false}
 }
 true
}
extern "C"{fn ir68_blocked(x:i32,y:i32)->i32;}
#[inline(never)] unsafe fn shoot(c:i32,d:i32){
 let weapon=s(60);
 if weapon==0{w(9,6);sound(16)}else{
  w(9,if weapon==3{2}else if weapon==2{3}else{5});w(7,s(7)-1);w(37,1);
  sound(if weapon==3{6}else if weapon==2{4}else{5})
 }
 let mut target=0;let mut best=4096;
 let x=s(2);let y=s(3);
 ir68_aim(c,d);
 let mut ptr=0x101600;
 while h(ptr)!=0{
  let a=0x100000+h(ptr);let depth=h(ptr+2);
  if depth<best&&clear(x,y,h(a),h(a+2),true){best=depth;target=a}
  ptr+=4
 }
 w(29,65535);
 if target==0{return}
 let a=target;
 let dist=best>>8;
 if dist>=4&&divpos(random(),12)<dist{return}
 if weapon==0&&best>384{return}
 let damage=if weapon==0{random()>>4}else if dist<2{random()>>2}else{random()>>3};
 let left=h(a+8)-if h(a+6)<3{damage<<1}else{damage};
 w(29,a);w(17,a);w(15,4);
 if left<=0{
  put(a+8,0);put(a+10,45);pb(BUSY+h(a+16),0);kill(a)
 }else{put(a+8,left);if h(a+14)!=3{put(a+6,3);put(a+10,10);put(a+20,10)}else if h(a+6)<3{put(a+6,3);put(a+10,0)}}
}
#[inline(always)] fn dirx(d:i32)->i32{if d==2||d==6{0}else if d>2&&d<6{-1}else{1}}
#[inline(always)] fn diry(d:i32)->i32{if d==0||d==4{0}else if d<4{1}else{-1}}
extern "C"{fn ir68_try_step(a:i32,dir:i32)->i32;}
#[inline(always)] unsafe fn choose(a:i32,dir:i32)->bool{ir68_try_step(a,dir)!=0}
#[no_mangle] #[inline(never)] pub unsafe extern "C" fn ir68_choose_free(a:i32,dir:i32)->i32{choose_free(a,dir) as i32}
#[inline(always)] unsafe fn choose_free(a:i32,dir:i32)->bool{
 let j=h(a+16);let x=dirx(dir);let y=diry(dir);
 let next=j+x+(y<<6);
 if next<65||next>=4031||b(BUSY+next)!=0{return false}
 let m=MAP+(j<<3);
 let mut f=0;
 if x!=0{f=b(m+if x>0{1}else{3})}
 if y!=0{
  if x!=0&&(f!=0||(b(m+(x<<3)+if y>0{0}else{2})&127)!=0||b(m+(y<<9)+if x>0{1}else{3})!=0){return false}
  f=(b(m+if y>0{0}else{2})&127)
 }
 if x!=0&&y!=0{
  if b(BUSY+j+x)!=0||b(BUSY+j+(y<<6))!=0{return false}
  if b(m+(x<<3)+4)==2||b(m+(y<<9)+4)==2{return false}
 }
 if f!=0{
  if (f==10||f==12||f==56)&&h(a+14)!=1&&(x==0||y==0){request(next<<3,f);return true}
  return false
 }
 if b(MAP+4+(next<<3))==2{return false}
 pb(BUSY+j,0);pb(BUSY+next,1);put(a+16,next);put(a+4,dir);put(a+18,256);true
}
#[no_mangle] pub unsafe extern "C" fn ir68_move_free(a:i32){walk(a,false)}
#[inline(never)] unsafe fn walk(a:i32,patrol:bool){
 let mut left=h(a+18);
 if left==0{
  if patrol{
   let arrow=b(rom(s(5))+0x8000+h(a+16));
   let dir=if arrow!=0{arrow-1}else{h(a+4)};
   choose(a,dir);
  }else{
   let dx=s(2)-h(a);let dy=s(3)-h(a+2);
   let x=if dx>0{0}else{4};let y=if dy>0{2}else{6};
   let mut first=x;let mut second=y;
   if dy.abs()>dx.abs(){first=y;second=x}
   let reverse=h(a+4)^4;
   // Une diagonale ne peut contourner deux voisins déjà réservés.
   let p=BUSY+h(a+16);
   if b(p-1)!=0&&b(p+1)!=0&&b(p-64)!=0&&b(p+64)!=0{
    // Conserver le tirage d'esquive, même quand aucune case n'est libre.
    if h(a+14)==1||clear(h(a),h(a+2),s(2),s(3),false){random();}
    return
   }
   let dodge=h(a+14)==1||clear(h(a),h(a+2),s(2),s(3),false);
   let mut picked=false;
   if dodge{
    let diag=if y==2{x/2+1}else{7-x/2};
    if random()<128{let temp=first;first=second;second=temp}
    if diag!=reverse&&dx.abs()>=100&&dy.abs()>=100{picked=choose(a,diag)}
   }
   if !picked&&first!=reverse{picked=choose(a,first)}
   if !picked&&second!=reverse{picked=choose(a,second)}
   if !picked&&dodge&&first^4!=reverse{picked=choose(a,first^4)}
   if !picked&&dodge&&second^4!=reverse{picked=choose(a,second^4)}
   if !picked&&!choose(a,h(a+4)){
    let mut i=0;
    while i<8{if i!=reverse&&choose(a,i){break}i+=1}
    if i==8{choose(a,reverse);}
   }
  }
  left=h(a+18)
 }
 if left==0{return}
 let mut stride=if patrol{2}else if h(a+14)==1{12}else{6};
 if patrol&&h(a+14)==1{stride=6}
 ir68_walk(a,stride)
}

// Modes 0 veille, 1 patrouille, 2 réaction, 3 poursuite, 4 attaque.
#[inline(never)] unsafe fn wound(a:i32,dist:i32,dog:bool){
 if s(44)>0||s(6)==0||b(REACH+h(a+26))==0{return}
 let x=h(a);let y=h(a+2);let px=s(2);let py=s(3);
 if !clear(x,y,px,py,false){return}
 let mut damage;
 if dog{
  if (px-x).abs().max((py-y).abs())>170||random()>=180{return}
  damage=random()>>4
 }else{
  let u=(0x11400+(s(4)<<2)) as *const i16;
  let c=rd(u) as i32;let d=rd(u.add(1)) as i32;
  let front=mul(x-px,c)+mul(y-py,d);
  let lateral=(mul(x-px,d)-mul(y-py,c)).abs();
  let dist=if h(a+14)>=2{divpos(dist+dist,3)}else{dist};
  let aim=if s(12)&3!=0{160}else{256};
  if random()>=ir68_fps::volley::chance(aim,dist,lateral<front){return}
  damage=ir68_fps::volley::hit_power(dist,random())
 }
 if s(36)==0{damage>>=2}if damage!=0{sound(21)}
 w(6,(s(6)-damage).max(0));w(14,4);w(31,a)
}
#[inline(never)] #[no_mangle] pub unsafe extern "C" fn ir68_think(a:i32){
 let t=s(33);let old=h(a+10);let timer=(old-t).max(0);
 if old!=0{put(a+10,timer)}
 if h(a+8)==0{return}
 let state=h(a+6);let dog=h(a+14)==1;
 let x=h(a);let y=h(a+2);let dx=s(2)-x;let dy=s(3)-y;
 let range=dx.abs().max(dy.abs());
 // La décision de tir utilise la case réservée par l'acteur.
 let dist=ir68_fps::volley::distance(h(a+16),s(2)>>8,s(3)>>8);
 if state<2{
  let noise=s(37)!=0&&h(a+24)==0;
  // Durant les deux premières secondes, la vue seule ne relance pas
  // le combat. Un tir audible reste un stimulus normal, même de dos.
  if noise||(range<4096&&timer==0&&s(44)<=INVINCIBLE-QUIET){
   let dir=h(a+4);
   put(a+10,7);
   if noise||((range<384||mul(dirx(dir),dx)+mul(diry(dir),dy)>=0)&&clear(x,y,s(2),s(3),false)){
    put(a+24,0);put(a+6,2);
    let kind=h(a+14);
    put(a+10,if kind==3{1}else if kind==2{1+divpos(random(),6)}else if dog{1+(random()>>3)}else{1+(random()>>2)});return
   }
  }
  if state==1{walk(a,true)}
  return
 }
 if state==2{
  if timer==0{put(a+6,3);let id=h(a+14);sound(if id==0{0}else if dog{1}else{5+id})}
  return
 }
 if state==4{
  let fire=20;
  if ir68_fps::volley::crosses(old,timer,fire){
   if !dog&&b(REACH+h(a+26))!=0{sound(if h(a+14)==2{9}else if h(a+14)==3{19}else{20})}
   wound(a,dist,dog);
   let left=h(a+28);
   if left>0{
    put(a+28,left-1);
    put(a+10,ir68_fps::volley::next_shot(timer,if h(a+14)==3{10}else{20}))
   }else if h(a+14)>=2{put(a+10,(timer-10).max(0))}
  }
  if timer==0{put(a+6,3)}
  return
 }
 if timer>0{return}
 if !dog&&h(a+18)>0{ir68_pursue(a);return}
 if dog{
  if range<160&&clear(x,y,s(2),s(3),false){put(a+6,4);put(a+10,40);return}
 }else if range<4096&&(
  dist==0||dist==1&&h(a+18)<64||mul(random()+1,dist)<=(t<<4)
 )&&clear(x,y,s(2),s(3),false){
  put(a+6,4);let id=h(a+14);put(a+28,if id==2{3}else if id==3{5}else{0});put(a+10,60);return
 }
 walk(a,false)
}
// Candidat de tir en cours de déplacement. Vérifier la géométrie à cet instant.
#[no_mangle] pub unsafe extern "C" fn ir68_check_fire(a:i32){
 if clear(h(a),h(a+2),s(2),s(3),false){
  put(a+6,4);let id=h(a+14);put(a+28,if id==2{3}else if id==3{5}else{0});put(a+10,60);
 }else if h(a+18)==0{walk(a,false)}else{ir68_walk(a,6)}
}
#[inline(never)] unsafe fn advance_actors(){
 ir68_tick_list();
 w(37,0)
}
#[inline(never)] unsafe fn pose(a:i32,z:i32)->i32{
 let dog=h(a+14)==1;let state=h(a+6);let timer=h(a+10);
 let close=h(0x72002+(z<<3))>=16;
 let id=h(a+14);
 if id>=2{
  let f=if state==4&&timer>20&&timer<=40{
   if timer>30{1}else{2}
  }else if timer>30{0}else if timer>15{1}else{2};
  let t=h(a+12);let step=if t<13{0}else if t<21{1}else if t<34{2}else{3};
  if id==3{
   if h(a+8)==0{return if close||timer==0{197}else{198+f}}
   if close{return 190}
   if state==4{return 194+if timer<=30&&timer>10{2-(h(a+28)&1)}else{0}}
   return 190+step
  }
  if h(a+8)==0{return if close||timer==0{182}else{179+f}}
  if !close{
   if state==4{return 184+if timer>40{0}else if timer<=10||timer>30&&h(a+28)<3{2}else{1}}
   if s(15)>0&&s(17)==(a&65535){return 178}
   if state==1{return orientation(a,h(a+4))+96+(step<<3)}
   if state==3{return 146+(step<<3)}
  }
  return orientation(a,h(a+4))+88
 }
 if h(a+8)==0{
  if timer==0{return if dog{134}else{95}}
  let frame=if close||timer>30{0}else if timer>15{1}else{2};
  return if dog{131+frame}else{91+frame}
 }
 if state==4{
  if dog{return if close{99}else if timer>25{135}else if timer>10{136}else{137}}
  return if close||timer<=20{98}else if timer>40{96}else{97}
 }
 if s(15)>0&&s(17)==(a&65535)&&!dog{return 94}
 let t=h(a+12);let f=if t<13{0}else if t<21{8}else if t<34{16}else{24};
 if dog{return if close{99}else{99+f}}
 let angle=orientation(a,h(a+4));
 // La phase de marche suit le déplacement réel, même vu de dos.
 if state==1&&!close{return angle+8+f}
 if state==3&&!close&&(angle==50||angle==51||angle==57){return 58+f}
 angle
}

#[inline(never)] unsafe fn actor(page:i32){
 ir68_begin_spans();if s(132)==0{visible()}
 w(27,0);w(28,0);
 let mut avail=32;
 let mut ground=32;
 let mut at=LIST;
 // Une place de plus quand un objet ramassable et un acteur se
 // partagent le champ. Un butin ne doit pas évincer sa cible.
 let mut end=LIST+64;
 while at<end{
  let z=h(at);
  if z>=4096{break}
  // Garder le temps de dessiner intégralement un dernier objet et de
  // restituer le rayon central, sinon laisser la page de travail cachée.
  // Échéances de la routine ir68_actor_late à 224 lignes en deçà
  // de deux cases et 239 lignes au-delà, voire 249 sur la reprise
  // à distance après une rotation. Validation des axes inchangée.
  if s(120)!=0&&ir68_actor_late(z)!=0{return}
  let cx=rd((at+2) as *const i16) as i32;
  let cell=h(at+4);
  at+=8;
  let bias=if cell<4096||h(MOB+cell-4096+8)==0{32}else{64};
  let k=if cell>=4096{pose(MOB+cell-4096,z-bias)}else{b(MAP+(cell<<3)+7)};
  if k==0{continue}
  if cell<4096 && k>=22 && k<=30{end=LIST+72}
  let layer=h(0x15200+(k<<2));
  if layer!=0{
   if layer==3{
    ground=part(page,ground,cx,z,k,3);
   }else{
    avail=part(page,avail,cx,z,k,layer-1);
    ground=part(page,ground,cx,z,k,2);
   }
   continue
  }
  if avail>=2{avail=upright(page,avail,cx,z,k,bias)}
 }
 w(27,32-avail);w(28,32-ground);
}
extern "C"{fn ir68_digits(at:i32,n:i32,count:i32);}
#[inline(always)] unsafe fn number(x:i32,n:i32,count:i32){
 ir68_digits(ir68_2d::fix::address(x,25),n,count)
}
// 54 vies par crédit, 55 difficulté, 56 secondes visibles,
// 57 fronts de crédit, 58 contacts, 59 fronts traités.
#[inline(never)] unsafe fn portrait(f:i32){
 let mut pal=if f<2{2+f}else if f<4{3+f}else{5+f};
 let mut tile=256+mul(25,f);
 let seconds=s(56);
 if seconds!=0{pal=12;tile=3140+mul(25,seconds-1)}
 let mut x=0;
 while x<5{
  put(A,0x7001+((16+x)<<5)+23);
  let mut y=0;
  while y<5{put(D,(pal<<12)+mapped(tile));tile+=1;y+=1}
  x+=1
 }
}
#[inline(never)] unsafe fn shield(){
 let ticks=s(44).min(INVINCIBLE);
 let shown=divpos(mul(ticks,5)+INVINCIBLE-1,INVINCIBLE);
 if shown==s(56){return}
 // La palette du visage mort est disponible pendant la protection.
 if shown==0||s(56)==0{
  let src=if shown==0{0x10180}else{0x4c040};
  let mut i=0;
  while i<32{put(0x400180+i,h(src+i));i+=2}
 }
 w(56,shown);portrait(0)
}
#[inline(never)] unsafe fn hud(){
 if s(98)==0{
 if s(45)!=s(38){w(45,s(38));number(14,s(38),2)}
 if s(1)==0||s(24)!=s(6){
  let old=s(24);w(24,s(6));number(23,s(6),3);
  let f=if s(6)==0{7}else if s(6)>=100{0}else{divpos(100-s(6),15).min(6)};
  // Le portrait sain est identique pour toute vie au-dessus de 100.
  if s(1)==0||old<100||s(6)<100{portrait(f)}
 }
 if s(1)==0||s(25)!=s(7){w(25,s(7));number(27,s(7),2)}
 if s(1)==0||s(26)!=s(10){w(26,s(10));number(11,points(),6)}
 inventory();}
 let state=gun_index();
 if state!=s(20)||s(1)==0{
  ir68_gun(0x2d0000+(state<<9));
  w(20,state)
 }
}

// Modes de pause sur la couche FIX. Le temps est compté en balayages MVS.
// 38 vies en incluant la vie active, 39 mode, 40 début, 
// 42 seconde affichée, 43 crédits utilisés, 44 protection, 45 cache du HUD.
const LIFE:i32=1;
const CONTINUE:i32=2;
const OVER:i32=3;
const LIMIT:i32=592;

#[inline(never)] unsafe fn card(x:i32,y:i32,width:i32,height:i32,tile:i32){
 let mut i=0;
 let mut v=tile;
 while i<width{
  put(A,0x7001+((x+i)<<5)+y);
  let mut j=0;
  while j<height{
   if tile==0{put(D,0)}else{put(D,0xf000+mapped(v));v+=1}
   j+=1
  }
  i+=1
 }
 pet()
}
#[inline(never)] unsafe fn counter(n:i32){
 if s(42)==n{return}
 w(42,n);
 let a=divpos(n,10);
 card(17,9,3,4,3000+mul(a,12));
 card(20,9,3,4,3000+mul(n-mul(a,10),12));
 let mut j=0;
 while j<10{
  let tile=if j<n{3122}else{3120};
  card(10+2*j,14,2,1,tile);j+=1
 }
}
#[inline(never)] unsafe fn panel(mode:i32){
 // Le pistolet au repos emploie la palette 13. Rendre la palette 15
 // avant de réafficher le pistolet et de permettre les tirs.
 let src=if mode==0{0x101e0}else{0x4c000};
 let mut i=0;
 while i<32{put(0x4001e0+i,h(src+i));i+=2}
 if mode!=0{w(39,mode)}w(40,h(0x100200));w(42,65535);
 if mode==0{card(4,3,32,17,0);w(20,65535);return}
 card(4,3,32,17,1280+mul(mode-1,544));
 if mode==CONTINUE{
  counter(10);
  card(7,15,26,3,3300+mul(s(54)-2,78))
 }
 if mode==LIFE{remaining()}
}
#[inline(never)] unsafe fn remaining(){
 let n=s(38);
 let tens=divpos(n,10);
 card(17,14,3,4,3000+mul(tens,12));
 card(20,14,3,4,3000+mul(n-mul(tens,10),12))
}
// Accumuler sans réinitialiser la partie ou réarmer l'invincibilité.
// Le compteur des fronts est écrit exclusivement par l'interruption.
#[inline(never)] unsafe fn add_credit(){
 let mode=s(39);
 if mode==CONTINUE||mode==OVER||mode==FALL{return}
 if mode==0&&s(6)==0{return}
 w(59,s(59)+1);
 let lives=ir68_arcade::credit(s(38),s(54),99);
 if s(38)==lives{return}
 w(38,lives);w(45,lives);number(14,lives,2);
 if mode==LIFE{remaining()}
}
// Désengagement unique à la mort, avant la première image de chute.
// Un pas en cours réserve sa case cible. Garder direction, case et
// distance restante ensemble pour reprendre sans dérive à la prochaine alerte.
#[inline(never)] unsafe fn stand_down(){
 w(37,0);w(15,0);w(17,65535);w(29,65535);w(31,65535);
 let mut a=MOB;
 let end=endmob();while a<end{
  if h(a+8)!=0&&h(a+6)>=2{
   put(a+6,0);put(a+10,0);put(a+12,0);put(a+20,0);put(a+28,0)
  }
  a+=32
 }
}
#[inline(never)] unsafe fn death(){
 sound(15);stand_down();
 if s(38)>0{w(38,s(38)-1)}
 w(9,0);hud();
 w(39,FALL);w(1,0);w(48,1);w(51,0);w(50,s(4))
}
#[inline(never)] unsafe fn respawn(now:i32,credit:bool){
 if credit{
  // Paiement et consommation dans la même transition. Aucune réinitialisation
  // de carte, de position, d'orientation, de score, de clés ou d'adversaires.
  w(43,s(43)+1);w(38,s(54))
 }else{
  let entry=0x14002+(s(5)<<3);
  w(2,h(entry));w(3,h(entry+2));w(4,h(entry+4))
 }
 w(6,100);w(7,s(7).max(8));w(9,0);w(14,0);w(15,0);
 w(44,0);w(16,now);w(19,2);w(46,s(12));
 panel(0);w(20,0);hud();w(51,65535);gun(STEPS);w(39,RISE);w(48,STEPS);
 // Ne pas présenter l'ancienne page arrière à la sortie de la pause.
 w(1,0)
}
#[inline(never)] fn since(now:i32,then:i32)->i32{ir68_arcade::elapsed(now,then)}
#[inline(never)] unsafe fn pause(now:i32){
 let key=PROFILE.remap(!b(0x300000)&255)&255;
 let press=key&!s(12);w(12,key);

 let elapsed=since(now,s(40));
 pet();
 let coins=s(57);
 if s(39)==CONTINUE{
  if elapsed>=LIMIT{panel(OVER);return}
  if coins!=s(59){
   w(59,s(59)+1);
   respawn(now,true);return
  }
  counter(divpos(mul(LIMIT-elapsed,10)+LIMIT-1,LIMIT));
 }else if s(39)==LIFE{
  if elapsed>=89{respawn(now,false)}
 }else if elapsed>=180||press&16!=0||coins!=s(59){
  if coins!=s(59){w(59,s(59)+1)}
  panel(0);fade(0);rank();
  w(12,key);w(46,key);w(16,now)
 }
}


// Phase préparée (48), phase présentée (49), angle présenté (50),
// descente de l'arme en rangées FIX (51), hauteur perdue en Q8 (52).
// Durées en balayages MVS à 59,185 Hz, arrondies au supérieur.
// 44 = protection restante. Décompte par interruption dans protection.inc.
const INVINCIBLE:i32=296;
const QUIET:i32=119;
const FALL:i32=4;
const RISE:i32=5;
const STEPS:i32=24;
extern "C"{fn fog(src:i32);}
#[inline(never)] unsafe fn fade(phase:i32){
 let addr=if phase==0{0x10000}else{0x50000+((phase-1)<<12)};
 fog(addr);put(0x100204,h(addr+36));put(0x100206,h(addr+38));w(49,phase);w(50,s(4))
}
#[inline(never)] unsafe fn gun(phase:i32){
 let down=h(0x68002+(phase<<2));
 if down==s(51){return}
 let mut x=0;
 while x<16{
  put(A,0x7001+((12+x)<<5)+7);
  let mut y=0;
  while y<down{put(D,0);y+=1}
  while y<16{put(D,gun_word(mul(s(60),3),(x<<4)+y-down));y+=1}
  x+=1
 }
 w(51,down)
}
#[inline(never)] unsafe fn animate(now:i32){
 let mode=s(39);
 let mut phase=s(48);
 if s(1)!=0{
  let elapsed=since(now,s(16));
  if elapsed<2||!ready(if s(19)>=3 {0}else{1},elapsed as u16){return}
  ir68_scb3_100400_96_100800_64();
  fade(phase);gun(phase);pet();
  if mode==FALL&&phase==STEPS{
   if s(38)==0{panel(CONTINUE)}else{panel(LIFE)}
   return
  }
  if mode==RISE&&phase==0{
   // L'image de hauteur normale a été affichée avant de rendre la main.
   // Le prochain rendu repart du cap courant, sans restaurer celui du décès.
   let key=PROFILE.remap(!b(0x300000)&255)&255;
   let upright=h(0x100200);
   // Le prochain VBlank présente la première image debout et
   // consomme le balayage de préparation de cette image.
   w(44,INVINCIBLE+1);shield();
   w(46,key&240);w(12,key);w(16,upright);w(19,2);w(1,0);w(53,1);w(39,0);return
  }
  if mode==FALL{phase+=1}else{phase-=1}
 }
 if mode==RISE&&phase>0{
  // Même vitesse de lacet que motion. Aucun appel de déplacement,
  // de tir, d'action, d'IA ou d'ouverture de porte pendant la remontée.
  let dir=PROFILE.remap(!b(0x300000)&255)&12;
  if dir==4{w(4,(s(4)+4)&255)}
  if dir==8{w(4,(s(4)+252)&255)}
 }
 w(48,phase);w(52,h(0x68000+(phase<<2)));w(16,now);
 draw_scene(false,false)
}


// Nombre de lignes depuis le VBlank, compteur LSPC NTSC.
#[inline(always)] unsafe fn lines()->i32{
 let r=h(0x3c0006)>>7;
 if r>=496{r-496}else{r-232}
}
#[inline(always)] unsafe fn late(bound:i32)->bool{
 if s(120)==0{return false}
 let dt=since(h(0x100200),s(16));
 if dt==0||dt<2&&s(19)<3{return false}
 let line=lines();
 if line>bound || dt>=3 || (dt==2&&s(19)>=3){w(120,255);return true}
 false
}
// P40. Course intermédiaire des portes en ouverture, en quarts de phase.
// Aucune décision de fermeture anticipée. La carte et le rayon d'action
// sont restaurés avant le prochain traitement des commandes.
#[inline(never)] unsafe fn opening(restore:bool){
 let mut g=DOOR;
 while g<DOOR+48{
  let o=h(g);
  if o!=0&&h(g+6)==0{
   let u=h(g+4);
   if u<64{
    let value=u<<2;
    pb(MAP+o+4,if restore{value}else{(value+6).min(255)});
    door_phase()
   }
  }
  g+=8
 }
}
// Un seul pas de simulation reste responsable de toute action.
// 120 : commande de la vue facultative, 121 : vues publiees,
// 123 : vues abandonnees.
#[inline(always)] unsafe fn axes()->i32{PROFILE.remap(!b(0x300000)&255)&79}
// 139 : 0 = aucune bascule, 1 = ordinaire, 2 = reprise de translation.
// 140 : dernière ligne du calcul principal. 141 : fin différée et reprise.
// 142 : axes précédents, ou phase de combat dense. Le troisième VBlank
// peut le réemployer pour P1 une fois le rendu courant engagé.
// 143 : adresse basse de fin de la liste d'IA, à partir de $101400.
// Après une rotation coûteuse conserver une vraie page pour le pas suivant.
#[inline(always)] unsafe fn guard()->bool{s(19)>=3&&s(140)>=130&&s(143)<=0x1420&&s(12)&12!=0}
#[inline(never)] unsafe fn between(early:bool,retry:bool){
 if s(98)!=0||s(6)==0||s(48)!=0||s(120)!=0{return}
 // Terminer la rotation connue, même si la manette vient de changer.
 if s(142)==256{
  if !early&&!retry{ir68_scb3_100400_96_100800_64()}
  w(126,s(4));w(127,if early{1}else{0});w(120,128);
  let n=s(27);let g=s(28);
  draw_scene(false,false);
  if s(127)!=0{
   let flag=s(127);w(127,0);
   w(120,if flag==2{255}else{0});w(123,s(123)+1)
  }
  w(27,n);w(28,g);return
 }
 let key=if s(142)==257{0}else{axes()};
 if key&15==0&&s(19)>=3{
  if !early&&!retry&&s(139)==0{
   ir68_scb3_100400_96_100800_64();
   if s(12)&79==0&&(s(142)==4||s(142)==8)&&lines()<18{warm_turn()}
   w(120,255)
  }
  return
 }
 // Basculer avant les collisions et la projection, pendant le VBlank.
 if !early&&!retry{ir68_scb3_100400_96_100800_64();w(120,255)}
 w(124,s(2));w(125,s(3));w(126,s(4));
 if key&15!=0{motion(key,true)}
 let still=s(124)==s(2)&&s(125)==s(3)&&s(126)==s(4);
 if still&&s(19)>=3{return}
 if still{opening(false)}
 let reach=s(21);let px=s(22);let py=s(23);
 let n=s(27);let g=s(28);
 // Le bouton d'action du prochain pas depend du rayon central precedent.
 let z=h(HITS+256);let e=h(HITS+260);let f=h(HITS+262);
 w(127,if early{1}else{0});w(120,if still{128}else{key});draw_scene(false,false);
 if still{opening(true)}
 if s(127)!=0{
  let flag=s(127);w(127,0);
  w(120,if flag==2{255}else{0});w(123,s(123)+1)
 }
 w(21,reach);w(22,px);w(23,py);
 w(27,n);w(28,g);w(92,0);
 put(HITS+256,z);put(HITS+260,e);put(HITS+262,f)
}
#[no_mangle] pub unsafe extern "C" fn ir68_frame(){
 if s(0)!=0x1717{return}
 let now=h(0x100200);
 // Un seul échantillon avant toute bascule. Les axes validant une vue
 // et les actions simulées ensuite viennent du même état du port P1.
 // En reprise, la fin de la projection a traversé le début du VBlank.
 // Employer le port mémorisé par cette même interruption.
 let input=if s(141)==2{!s(142)&255}else{!b(0x300000)&255};
 if s(39)>=6{menu(now);return}
 if s(98)!=0&&attract(now){return}
 if s(57)!=s(59){add_credit()}
 if s(56)!=0{shield()}
 // Présenter le cap final pendant les deux balayages d’une image courte.
 // Ne pas consommer une seconde fois la direction du dernier rendu.
 if s(1)==0&&s(53)!=0{
  if since(now,s(16))<2{return}
  w(53,0)
 }
 if s(39)>=FALL{animate(now);return}
 if s(39)!=0{pause(now);return}
 if s(1)!=0{
  let elapsed=(now-s(16))&65535;
  if elapsed<2||!ready(if s(19)>=3 {0}else{1},elapsed as u16){
   if elapsed==1 && s(120)==0{
    let policy=cadence::schedule(s(19),s(139),if guard(){240}else{s(140)});
    if policy==cadence::NOW{
     between(false,false);
     if s(19)==2&&s(120)<128&&s(120)!=0&&since(h(0x100200),s(16))==2&&lines()<66&&s(120)!=axes()&&axes()&15!=0{
      w(120,0);w(123,s(123)+1);between(false,true)
     }
    }
    if policy==cadence::IRQ{
     between(true,false);
     // Pendant les rotations rapides, un nouvel axe a pu arriver
     // pendant le calcul. Utiliser uniquement le budget encore libre.
     retry_turn();
     return
    }
   }
   // Une interruption juste avant STOP peut sauter le premier réveil.
   // La page principale est prête. La montrer au deuxième balayage
   // sans avancer les commandes et sans la publier deux fois.
   if elapsed==2{
    let key=PROFILE.remap(input)&79;
    if s(120)==0{
     ir68_scb3_100400_96_100800_64();w(120,255)
    }else if key&15!=0&&s(120)<128&&s(120)!=key{
     // La page principale est déjà visible. Refaire la projection
     // intermédiaire si le joueur a changé la direction depuis sa
     // préparation. Validation finale inchangée au VBlank suivant.
     w(120,0);w(123,s(123)+1);between(false,true)
    }
   }
   return
  }
  let spill=s(141);w(141,0);
  if s(120)==0||s(120)==128||s(120)==(PROFILE.remap(input)&79){
   if spill==2&&s(120)!=0{w(141,3)}else{ir68_scb3_100400_96_100800_64()}
   w(139,if s(120)==128&&s(143)<=0x1420&&input&3!=0{2}else{1});if s(120)!=0{w(121,s(121)+1)}
  }else{w(139,0);w(123,s(123)+1)}
  w(120,0);
  w(18,s(18)+1);w(19,elapsed);
 }
 w(16,now);
 if s(6)==0{death();return}
 let raw=if s(98)!=0{b(0x2d5000+(s(104)<<10)+s(1).min(744))}else{PROFILE.remap(input)&255};
 let held=raw&s(46);w(46,held);
 let key=raw&!held;
 if s(142)==256&&key&32!=0{
  w(126,s(4));draw_scene(false,true)
 }
 w(142,s(12)&79);
 let press=key&!s(12);w(12,key);
 if press&128!=0&&s(9)==0{let next=s(60)+1;w(60,if next>s(61)||s(7)==0{0}else{next})}
  time70();gates();advance_level();pet();
 if s(6)>0{
  if press&32!=0&&key&128==0&&s(1)!=0{use_gate()}
  if key&15!=0&&s(39)==0{motion(key,false)}if s(39)!=0{return}
 }
 if s(141)==3{w(141,0);w(127,1)}
 // Plus de 16 acteurs actifs. Avec les sept entrées de cache principal,
 // projeter le demi-angle puis le cap final. Pendant le remplissage
 // interpoler les positions réelles des acteurs à cap constant.
 if s(143)>0x1420&&s(19)==2&&s(1)!=0&&s(98)==0&&s(6)!=0&&(key&79==4||key&79==8){w(142,if s(130)>=7{256}else{257})}
 draw_scene(true,false);
 w(140,lines());
 if s(143)>0x1424&&s(19)>=3&&s(140)<157&&s(130)>=7&&since(h(0x100200),now)==1&&s(6)>0&&s(98)==0&&s(48)==0{
  let dir=axes()&79;
  if dir==4||dir==8{
   let reach=s(21);let px=s(22);let py=s(23);
   let z=h(HITS+256);let e=h(HITS+260);let f=h(HITS+262);
   w(126,(s(4)+if dir==4{2}else{254})&255);
   draw_scene(false,true);
   w(126,s(4));w(21,reach);w(22,px);w(23,py);
   put(HITS+256,z);put(HITS+260,e);put(HITS+262,f)
  }
 }
 // Démarrer les intersections avant la bascule. Les écritures ne
 // commenceront qu’après release_page, y compris sur le pas court.
 if s(19)>=3&&(s(139)!=1||s(140)<189&&!guard())&&s(140)<234&&since(h(0x100200),now)==0{
  between(true,false)
 }
 if s(19)<3{
  let age=since(h(0x100200),now);
  if age==1&&(lines()<238||s(142)>=256)||age==0&&s(139)!=0&&(s(140)==0||s(140)>=241){
   between(true,false);
   retry_turn()
  }
 }
}
#[inline(never)] unsafe fn retry_turn(){
 if s(120)==255&&since(h(0x100200),s(16))==2&&lines()<24&&axes()&15!=0{
  w(120,0);between(false,true)
 }
}
#[inline(never)] unsafe fn release_page()->bool{
 // P40. Le VBlank publie la page principale même au milieu du DDA.
 let start=s(16);
 let goal=cadence::release_tick(s(19));
 while since(h(0x100200),start)<goal{}
 if s(127)!=2{return false}
 w(127,0);true
}
// En rotation sur place, les deux banques couvrent aussi les cases
// de dépôt les plus proches. Une seule empreinte pour les deux banques.
// Repli sur la liste normale en déplacement et au bord de la carte.
#[inline(never)] unsafe fn prepare_drops()->i32{
 if s(12)&67!=0{
  if s(135)!=0{w(130,0);w(133,0);w(135,0)}
  return 0
 }
 let x=s(124)>>8;let y=s(125)>>8;
 let dir=((s(126)+32)>>6)&3;
 // Les petites scènes gardent la réservation carrée de neuf cases.
 // Pour un groupe dense, élargir le suivi dans la direction du tir.
 let id=if s(143)<=0x1424{
  let a=x-1+if dir==0{2}else if dir==2{-2}else{0};
  let b=y-1+if dir==1{2}else if dir==3{-2}else{0};
  if a<1||a>60||b<1||b>60{0}else{(b<<6)+a}
 }else if x<7||x>56||y<7||y>56{0}else{16384+(dir<<12)+(y<<6)+x};
 if id!=s(135){w(130,0);w(133,0);w(135,id)}
 id
}
#[inline(never)] unsafe fn clear_seen(){
 let mut j=h(SEEN);
 while j!=0{pb(SEEN+258+(h(SEEN+j*2)>>3),0);j-=1}
 put(SEEN,0)
}
// Seuls les rayons sont mémorisés pendant le relâchement du stick.
 // La clé de rappel vérifie position et angle. Restaurer le rayon d'action.
#[inline(never)] unsafe fn warm_turn(){
 let reach=s(21);let px=s(22);let py=s(23);
 let z=h(HITS+256);let e=h(HITS+260);let f=h(HITS+262);
 w(126,(s(4)+if s(142)==4{4}else{252})&255);
 draw_scene(false,true);
 w(126,s(4));w(21,reach);w(22,px);w(23,py);w(92,0);
 put(HITS+256,z);put(HITS+260,e);put(HITS+262,f)
}
#[inline(never)] unsafe fn trace_wall(warm:bool,px:i32,py:i32,pose:i32,rays:i32){
 let exact=s(93)==px&&s(94)==py&&s(95)==s(126);
 if s(92)!=1||!exact{
  let partial=if exact{s(92)}else{0};
  let prime=if warm{s(126)&2}else{0};
  // P41. Les marques occupent un bit par case. Toutes les cases
  // touchées sont dans la liste. On peut effacer un octet entier.
  if partial!=2{clear_seen()}
  // En translation, la pose intermédiaire ne sera normalement
  // plus visitée. Éviter la recherche et la copie des 512 octets.
  let transient=s(120)!=0&&s(120)&67!=0;
  let block=if transient{0}else{prepare_drops()};
  if s(130)==0&&s(133)==0{w(137,0)}
  if partial==2||transient||ir68_recall(pose,s(126))==0{
   let tag=MAP+((block&4095)<<3)+7;
   if block!=0{ir68_tag(tag)}
   pet();if partial!=2{grid32(MAP,rays,HITS,SEEN,pose)}
   if prime!=0{
    if block!=0{ir68_untag(tag)}
    w(92,2);w(93,px);w(94,py);w(95,s(126));return
   }
   if (warm&&s(142)!=256&&lines()>116)||late(120){if block!=0{ir68_untag(tag)}return}
   grid32(MAP,rays+256,HITS+256,SEEN,pose);pet();
   if block!=0{ir68_untag(tag)}
   if block!=0&&h(SEEN)==128{
    if warm&&s(142)!=256{return}
    // Ne jamais évincer un objet du décor en cas de liste saturée.
    clear_seen();w(135,0);w(130,0);w(133,0);
    grid32(MAP,rays,HITS,SEEN,pose);
    grid32(MAP,rays+256,HITS+256,SEEN,pose)
   }else if !transient&&s(12)&67==0{ir68_store(pose,s(126))}
  }
  w(92,1);w(93,px);w(94,py);w(95,s(126));w(96,0);w(97,0)
 }
 if warm{w(92,0)}
}
#[inline(never)] unsafe fn draw_scene(playing:bool,warm:bool){
 // 124..126 = origine du rendu (0x100308..0x10030c).
 if !warm&&s(120)==0{w(124,s(2));w(125,s(3));w(126,s(4))}
 // Position optique indépendante du joueur. Conserver la collision
 // de la grille si un mur empêche le recul complet.
 if playing&&s(142)==256{w(126,(s(4)+if s(12)&4!=0{254}else{2})&255)}
 let u=(0x11400+(s(126)<<2)) as *const i16;
 // Le recul s'arrête au dernier point libre dans la direction de visée.
 // Le premier essai suffit sauf au contact d'un obstacle derrière le joueur.
 let cx=rd(u) as i32;
 let cy=rd(u.add(1)) as i32;
 let mut reach=87;
 let mut free=0;
 let mut blocked=88;
 let mut px=s(124);
 let mut py=s(125);
 loop{
  let dx=(mul(cx,reach)+2048)>>12;
  let dy=(mul(cy,reach)+2048)>>12;
  let (ex,ey)=slide(&*(MAP as *const Map),s(124) as u16,s(125) as u16,(-dx) as i16,(-dy) as i16,1);
  if ex as i32==s(124)-dx&&ey as i32==s(125)-dy{
   px=ex as i32;py=ey as i32;free=reach;
  }else{blocked=reach}
  if blocked-free<=1{break}
  reach=(free+blocked)>>1
 }
 w(21,free);w(22,px);w(23,py);
 // Même origine après collision pour DDA, cache et objets.
 let px=s(22);let py=s(23);
 let pose=(px<<16)|py;
 let rays=0x20000+(s(126)<<9);
 // Les intersections restent valables tant que ni la caméra ni la carte
 // n'ont changé. Les deux pages sont invalidées à chaque changement.
 trace_wall(warm,px,py,pose,rays);
 if warm||s(120)==255{return}
 // Les listes sont en RAM et ne touchent ni la VRAM ni le SCB3.
 // Utiliser les lignes libres pendant que la page principale attend le VBlank.
 w(132,0);
 let ahead=playing&&s(127)==1&&s(143)<=0x1408&&s(12)&67==0;
 if ahead{zones();ir68_candidates()}
 if s(127)!=0{
  if !playing&&s(127)==1{visible();w(132,1)}
  if !release_page(){return}
  // La principale est publiée. Annuler avant la première écriture
  // si la rotation calculée avant VBlank vient d'être inversée.
  if !playing&&s(19)==2&&s(120)<128&&s(120)!=axes()&&lines()<22{
   w(120,255);return
  }
 }
 let page=pages().back() as i32;
 if s(48)!=0{w(96,0);w(97,0)}
 let bank=if page==0{96}else{97};
 if s(bank)==0{
  let table=if s(48)==0{0x11800}else{0x4d000+((s(48)-1)<<9)};
  if late(if s(19)==2&&s(143)<=0x1420&&(s(140)<195||s(140)<225&&s(12)&3!=0||s(140)>=241){164}else{154}){return}
  wall64(HITS,PAGE+44,0x19800,page+21,table);
  if s(48)==0{w(bank,1)}
 }
 if late(if s(19)==2&&s(143)<=0x1420&&(s(140)<195||s(140)<225&&s(12)&3!=0||s(140)>=241){225}else if s(34)>80&&s(132)==0{180}else{204}){return}
 w(138,65535);
 if !ahead{if playing{zones()}if s(120)==0{ir68_candidates()}}
 if !playing{actor(page);if s(120)!=0{return}w(1,if s(1)==65535{2}else{s(1)+1});return}
 let key=s(12);
 if s(9)>0{w(9,s(9)-1)}
 if s(13)>0{w(13,s(13)-1)}
 if s(14)>0{w(14,s(14)-1)}
 if s(15)>0{w(15,s(15)-1)}
 if s(9)==0&&s(7)==0{w(60,0)}let fire=key&16!=0&&s(9)==0&&s(6)>0;
 if fire{
  if s(142)==256{
   let aim=(0x11400+(s(4)<<2)) as *const i16;
   shoot(rd(aim) as i32,rd(aim.add(1)) as i32)
  }else{shoot(cx,cy)}
 }
 // Pour une caméra fixe, projeter les acteurs entre leurs deux positions
 // réelles, puis à la position finale. Ni déplacement supplémentaire ni IA.
 if s(19)<3&&s(98)==0&&s(1)!=0&&(key&15==0||s(142)==257)&&s(6)>0{
  ir68_snapshot();w(122,1)
 }
 if s(6)>0{advance_actors()}pet();
 actor(page);w(122,0);hud();w(107,key);w(1,if s(1)==65535{2}else{s(1)+1});
}


include!("episode.rs");
