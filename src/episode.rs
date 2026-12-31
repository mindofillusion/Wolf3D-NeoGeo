// Episode WL1. Les cartes et les graphismes restent des données de l'importateur.
// 60 arme, 61 arsenal, 62 morts, 63 secrets, 64 trésors, 65 temps, 66 fraction,
// 67 destination, 68 boss vaincu, 69 affichage, 70 secteur en cache, 71..76 poussée.
const CYCLE:ir68_arcade::Attract=ir68_arcade::Attract{title:3548,demo:1776,scores:592};
const AREA:i32=0x10d200;
const REACH:i32=0x100c00;
#[inline(always)] fn rom(n:i32)->i32{0x200000+(n<<15)+(n<<14)}
#[inline(always)] unsafe fn meta()->i32{0x11a00+(s(5)<<9)}
#[inline(always)] unsafe fn zone(j:i32)->i32{b(AREA+j)}
#[inline(always)] unsafe fn sound(n:i32){if s(98)==0||s(102)==0{pb(0x320000,n+32)}}
#[inline(never)] unsafe fn init_level(){
 let mut i=60;while i<85{w(i,0);i+=1}
 put(0x100358,0);w(60,1);w(61,1);w(69,65535);
 let src=rom(s(5))+0xa000;
 i=0;while i<4096{put(AREA+i,h(src+i));i+=2;if i&1023==0{pet()}}
}
// Une arête par porte ouverte ou en mouvement. Les portes parallèles sont
// indépendantes. La fermeture complète est le seul instant de déconnexion.
#[inline(never)] unsafe fn zones(){
 let here=zone(cell(s(2),s(3)));
 if here==s(70)&&here!=0{return}
 let src=rom(s(5))+0x9000;
 let count=h(meta()+6);
 ir68_fps::areas::connected(here as u8,count as u8,&mut *(REACH as *mut [u8;128]),6,|i|{
  let g=DOOR+((i as i32)<<3);
  if h(g)==0||h(g+4)==0{return (0,0)}
  let j=h(g)>>3;
  (zone(j) as u8,b(src+j) as u8)
 });
 let rect=0xfa000+(s(5)<<9)+(here<<2);
 if s(63)==0&&here!=0{put(0x100358,h(rect));put(0x10035a,h(rect+2))}
 else{put(0x100358,0)}
 w(70,here)
}
#[inline(never)] unsafe fn free_wall(o:i32)->bool{
 if o<512||o>=32256||(o&504)==0||(o&504)==504{return false}
 let j=o>>3;
 zone(j)!=0&&b(MAP+o+7)==0&&b(MAP+o+4)==0&&b(BUSY+j)==0&&b(rom(s(5))+0x9000+j)==0
}
#[inline(never)] unsafe fn push_wall(o:i32,d:i32,f:i32){
 if s(71)!=0||!free_wall(o+d){return}
 // La grille de réservation est partagée avec les acteurs.
 // 1 désigne un acteur et 2 la prochaine case du mur en mouvement.
 pb(BUSY+((o+d)>>3),2);
 // Réserver la seconde case libre avant que l'IA ne puisse y entrer.
 // Si elle est déjà prise, la réexaminer à la fin du premier pas.
 if free_wall(o+d+d){pb(BUSY+((o+d+d)>>3),2)}
 w(76,0);w(71,o);w(72,d);w(73,f);w(74,1);w(75,zone(cell(s(2),s(3))));
 put(0x100358,0);w(63,s(63)+1);w(11,s(11)+1);faces(o,f);sound(18)
}
#[inline(never)] unsafe fn advance_level(){
 let t=s(66)+s(33);
 if t>=70{w(65,s(65)+1);w(66,t-70)}else{w(66,t)}
 if s(71)==0{return}
 let timer=s(74)+s(33);w(74,timer);
 if timer<64{return}
 let o=s(71);let d=s(72) as i16 as i32;
 // L'arrivée a été contrôlée et réservée avant le début du pas.
 pb(BUSY+((o+d)>>3),0);
 faces(o,0);pb(AREA+(o>>3),s(75));faces(o+d,s(73));pb(AREA+((o+d)>>3),0);
 w(70,0);
 if s(76)!=0{w(71,0);return}
 let j=(o+d+d)>>3;
 if j>=0&&j<4096&&b(BUSY+j)==2||free_wall(o+d+d){
  pb(BUSY+j,2);w(71,o+d);w(74,0);w(76,1)
 }else{w(71,0)}
}
#[inline(always)] unsafe fn points()->i32{let v=s(10);(v<<3)+(v<<1)}
#[inline(never)] unsafe fn bonus(n:i32){
 let v=s(10);let next=(v+n).min(65535);
 let extra=divpos(next,4000)-divpos(v,4000);
 if extra>0{w(38,(s(38)+extra).min(99))}
 w(10,next)
}
#[inline(never)] unsafe fn kill(a:i32){
 let id=h(a+14);
 bonus(if id==1{20}else if id==2{50}else if id==3{500}else{10});w(62,s(62)+1);
 sound(if id==1{11}else if id==2{12}else if id==3{13}else{10});
 if id==1{return}
 let m=MAP+(cell(h(a),h(a+2))<<3);
 if id==3{w(68,1)}
 if b(m+7)!=0{if id==3{w(8,s(8)|1)}return}
 // Les cases suivies ont déjà leur place exacte dans la liste des
 // rayons. Un dépôt ailleurs invalide les deux banques de visibilité.
 // Comme dans la version de référence, un objet déposé après le
 // lancer des rayons rejoint la liste à la projection suivante.
 w(138,(m-MAP)>>3);
 let base=s(135)&4095;
 let d=((m-MAP)>>3)-base;
 let outside=if s(135)<16384{base==0||d<0||d>130||d&63>2}else{ir68_tracked(d<<3)==0};
 if outside{w(130,0);w(133,0);w(92,0)}
 if id==2&&s(61)<2{pb(m+5,15);pb(m+7,29)}
 else if id==3{pb(m+5,8);pb(m+7,22)}
 else{pb(m+5,22);pb(m+7,28)}
}
#[inline(never)] unsafe fn pickup(id:i32)->bool{
 if id==8{w(8,s(8)|1)}
 if id==9{w(8,s(8)|2)}
 if id==10||id==13||id==14||id==23{
  if s(6)>=100||id==23&&s(6)>10{return false}
  let heal=if id==10{25}else if id==13{4}else if id==14{10}else{1};
  w(6,(s(6)+heal).min(100))
 }
 if id==11||id==22||id==15||id==16{
  if s(7)==99&&(id==11||id==22){return false}
  if s(7)==0{w(60,s(61))}
  w(7,(s(7)+if id==22{4}else if id==11{8}else{6}).min(99));
  if (id==15||id==16)&&s(61)<id-13{w(61,id-13);w(60,id-13)}
 }
 if id>=17&&id<=21{
  w(64,s(64)+1);
  if id==21{if s(7)==0{w(60,s(61))}w(6,100);w(7,(s(7)+25).min(99));w(38,(s(38)+1).min(99))}
  else{bonus(if id==17{10}else if id==18{50}else if id==19{100}else{500})}
 }
 let fx=if id<=9{23}else if id==11||id==22{24}else if id==15{25}else if id==16{26}else if id==21{12}else if id==23{14}else if id>=17{27}else{28};
 sound(fx);true
}
#[inline(always)] unsafe fn mapped(tile:i32)->i32{if tile<(if cfg!(aes){256}else{512}){tile}else{h(0x2e0000+(tile<<1))}}
#[inline(always)] unsafe fn gun_index()->i32{
 let phase=if s(9)==0{0}else if s(9)==1||s(9)>3{2}else{1};
 mul(s(60),3)+phase
}
#[inline(always)] unsafe fn gun_word(state:i32,n:i32)->i32{h(0x2d0000+(state<<9)+(n<<1))}
#[inline(never)] unsafe fn inventory(){
 let key=(s(60)<<3)|s(8);
 if key==s(69)&&s(1)!=0{return}

 w(69,key);number(3,s(5)+1,2);
 let mut i=0;
 while i<40{
  fix(30+(i>>2),24+(i&3),mapped(7800+40*(s(60)*4+s(8))+i));i+=1
 }
}

// Modes 6 accueil, 7 classement, 8 bilan, 9 victoire, 10 initiales, 11 commandes.
const SCORES:i32=0x100100;
#[inline(never)] unsafe fn check()->i32{checksum(SCORES)}
#[inline(never)] unsafe fn seal(){put(SCORES,0x1716);put(SCORES+2,check())}
include!("arcade.rs");
#[inline(never)] unsafe fn save_rank(){
 let r=SCORES+4+(s(85)<<3);
 let mut i=SCORES+42;
 while i>=r+8{put(i,h(i-8));i-=2}
 put(r,s(10));pb(r+2,s(5)+1);i=0;
 while i<3{pb(r+3+i,65+s(87+i));i+=1}
 put(r+6,s(55));seal();backup(true);w(100,1);w(101,h(0x100200));score_table()
}
#[inline(never)] unsafe fn stat(y:i32,n:i32,total:i32){
 value(25,y,n,0);letter(27,y,37,0);value(33,y,total,0);
 if n==total&&n!=0{bonus(1000)}
}
#[inline(never)] unsafe fn total(y:i32,idx:i32){
 value(25,y,s(idx),0);letter(27,y,37,0);value(33,y,s(idx+1),0)
}
#[inline(never)] unsafe fn salute(time:i32){
 let pose=if time<96{(time>>3)&3}else if time<120{4+((time-96)>>3)}else{7};
 if s(117)==pose{return}
 w(117,pose);ir68_panel(0x2db000+(pose<<7),0x708e,8,8)
}
#[inline(never)] unsafe fn finish(){
 if s(39)!=0{return}
 let pos=cell(s(2),s(3));let level=s(5);
 let secret=level==0&&b(rom(level)+0xb000+pos)==8;
 w(67,if secret{9}else if level==9{1}else{level+1});
 w(44,0);shield();
 w(110,(s(110)+s(65)).min(65535));
 w(111,s(111)+s(62));w(112,s(112)+s(34));
 w(113,s(113)+s(63));w(114,s(114)+h(meta()+2));
 w(115,s(115)+s(64));w(116,s(116)+h(meta()+4));
 if level==8{page_fix(9,6)}else if secret{page_fix(8,5)}else{page_fix(8,4);value(28,8,level+1,1)}
 if level==8{
  w(117,65535);salute(0);
  value(33,11,s(110),0);
  // Les points sont attribués une seule fois à chaque étage.
  if s(62)==s(34)&&s(34)>0{bonus(1000)}
  if s(63)==h(meta()+2)&&s(63)>0{bonus(1000)}
  if s(64)==h(meta()+4)&&s(64)>0{bonus(1000)}
  total(14,111);total(16,113);total(19,115)
 }else{
  value(33,11,s(65),0);stat(14,s(62),s(34));stat(16,s(63),h(meta()+2));stat(19,s(64),h(meta()+4))
 }
 value(33,21,points(),1);
 pb(0x320000,if level==8{18}else{17})
}
#[cfg(aes)]
include!("salon.rs");

#[inline(never)] unsafe fn begin(next:bool,key:i32){
 #[cfg(aes)]
 if !next&&s(39)!=CHOICE{open_difficulty(key);return}
 let lives=s(38);let health=s(6);let ammo=s(7);let score=s(10);
 let weapon=s(60);let best=s(61);let used=s(43);
 if next{
  load(s(67));w(38,lives);w(6,health);w(7,ammo);w(10,score);w(60,weapon);w(61,best);w(43,used)
 }else{load(0);let mut i=110;while i<117{w(i,0);i+=1}}
 if s(57)!=s(59)&&!next{w(59,s(59)+1)}
 w(12,key);playfield();pb(0x320000,19+s(5))
}
#[inline(never)] unsafe fn menu(now:i32){
 pet();let mode=s(39);let key=PROFILE.remap(!b(0x300000)&255)&255;
 let press=key&!s(12);w(12,key);
 #[cfg(aes)]
 if mode==CHOICE{difficulty(key,press);return}
 let elapsed=since(now,s(40));
 if mode==10{
  let i=s(86);
  if press&3!=0{
   w(87+i,ir68_arcade::initial(s(87+i),press&1!=0))
  }
  if press&4!=0&&i>0{w(86,i-1)}
  if press&24!=0||elapsed>900{if i==2||elapsed>900{save_rank();return}w(86,i+1)}
  if press!=0{initials()}return
 }
 if mode==8||mode==9{
  if mode==9{salute(elapsed)}
  let phase=(elapsed>>3)&15;
  let step=if elapsed<9{1+divpos(elapsed,3)}else if mode==9{
   if phase<4{4+phase}else if phase<8{11-phase}else{4}
  }else{4};
  if s(106)!=step{
   let n=s(105);
   let bank=if step==4{0x2e8900+(n<<12)}else{0x2d6000+((n-4)<<12)+(step<<9)};
   ir68_ink(bank,16);w(106,step)
  }
  if press&16!=0||s(57)!=s(59){
   if mode==8{begin(true,key)}else{rank()}
  }
  return
 }
 if s(57)!=s(59)||press&16!=0{begin(false,key);return}
 pulse(now);
 if mode==6{
  if press&32!=0{controls()}else if press&64!=0{score_table()}else if CYCLE.title_done(elapsed){demo()}
 }else if press&64!=0&&mode==11{score_table()}
 else if press&32!=0||(if mode==11{elapsed>=1776}else{CYCLE.scores_done(elapsed)}){title()}
}

// Sauvegarde MVS dans le bloc attribué par le BIOS, après identification
// complète du titre et du NGH. Deux copies alternées, marque écrite en dernier.
#[inline(never)] unsafe fn slot()->i32{
 let mut i=0;
 while i<8{
  if h(0xd00124+(i<<2))==0x729{
   let mut j=0;
   while j<16&&h(0xd002a0+(i<<4)+j)==h(0x200+j){j+=2}
   if j==16{return 0xd00b20+(i<<12)}
  }
  i+=1
 }
 0
}
#[inline(never)] unsafe fn checksum(addr:i32)->i32{
 let mut i=4;let mut v=0x1671;
 while i<44{v=(mul(v,31)+h(addr+i))&65535;i+=2}
 v
}
#[inline(never)] unsafe fn backup(save:bool){
 if cfg!(aes){return}
 let p=slot();if p==0{return}
 let mut best=0;let mut seq=0;let mut a=p;
 while a<=p+64{
  if h(a)==0x1716&&h(a+2)==checksum(a)&&h(a+44)+h(a+46)==65535{
   if best==0||ir68_arcade::newer(h(a+44),seq){best=a;seq=h(a+44)}
  }
  a+=64
 }
 if save{
  a=if best==p{p+64}else{p};
  pb(0x3a001d,0);put(a,0);
  let mut j=2;while j<44{put(a+j,h(SCORES+j));j+=2}
  put(a+44,seq+1);put(a+46,65534-seq);put(a,0x1716);pb(0x3a000d,0);
  if h(a)==0x1716&&h(a+2)==checksum(a){w(90,1)}
 }else if best!=0{
  let mut j=0;while j<44{put(SCORES+j,h(best+j));j+=2}
 }
}
