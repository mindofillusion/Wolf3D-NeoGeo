// 98 = pilotage automatique, 99 = origine de la démo, 100 = phase de
// clignotement, 101 = date du front précédent. Les dates sont des VBlank.
extern "C" {
 fn ir68_game_ink();
 fn ir68_panel(src:i32,address:i32,width:i32,height:i32);
 fn ir68_ink(src:i32,banks:i32);
}
#[inline(never)] unsafe fn footer(){
 let offset=if s(39)==7{4}else if s(39)==11{2}else{0};
 ir68_panel(0x2da000+((offset+s(100))<<8),0x701a,40,3)
}
#[inline(never)] unsafe fn pulse(now:i32){
 if ir68_2d::fix::phase(s(101),now,30){
  w(101,(s(101)+30)&65535);w(100,s(100)^1);footer()
 }
}
#[inline(never)] unsafe fn page_fix(mode:i32,n:i32){
 pet();
 let addr=0x2e8000+(n<<12);
 if n>=4{w(105,n);w(106,1);ir68_ink(0x2d6200+((n-4)<<12),16)}
 else{ir68_ink(addr+0x900,16)}
 ir68_panel(addr,0x7001,40,if mode==6||mode==7||mode==11{25}else{28});
 w(39,mode);w(40,h(0x100200));w(1,0);w(45,65535);w(69,65535);
 if mode==6||mode==7||mode==11{footer()}
 pet()
}
#[inline(never)] unsafe fn playfield(){
 ir68_ink(0x10000,16);ir68_panel(0x2d3000,0x7001,40,28);
 w(1,0);w(39,0);w(45,65535);w(69,65535);w(46,s(12)&240);
 w(16,h(0x100200));w(19,2)
}
#[inline(never)] unsafe fn letter(x:i32,y:i32,index:i32,style:i32){
 let addr=0x2d2000+(style<<8)+(index<<2);
 put(A,0x7001+(x<<5)+y);put(D,h(addr));put(D,h(addr+2))
}
#[inline(never)] unsafe fn value(mut x:i32,y:i32,mut v:i32,style:i32){
 loop{
  let q=divpos(v,10);
  letter(x,y,v-(q<<3)-(q<<1),style);
  if q==0{break}
  v=q;x-=1
 }
}
#[inline(never)] unsafe fn title(){
 if s(91)==0{
  backup(false);w(91,1);w(100,1);w(101,h(0x100200))
 }
 if h(SCORES)!=0x1716||h(SCORES+2)!=check(){
  let mut i=4;while i<44{put(SCORES+i,0);i+=2}seal()
 }
 w(98,0);page_fix(6,0);pb(0x320000,if s(102)==0{16}else{15})
}
#[inline(never)] unsafe fn controls(){page_fix(11,3);pb(0x320000,if s(102)==0{30}else{15})}
#[inline(never)] unsafe fn score_table(){
 let before=s(39);
 if before!=10{pb(0x320000,if before!=6&&before!=11&&s(98)==0||s(102)==0{29}else{15})}
 page_fix(7,1);
 let mut i=0;
 while i<5{
  let r=SCORES+4+(i<<3);let y=10+mul(i,3);
  if h(r)>0{
   let mut j=0;while j<3{ir68_panel(0x2d2200+((b(r+3+j)-65)<<3),0x7101+y+(j<<6),2,2);j+=1}
   value(20,y,b(r+2),0);value(33,y,(h(r)<<3)+(h(r)<<1),1)
  }else{
   letter(8,y,36,0);letter(10,y,36,0);letter(12,y,36,0);
   letter(20,y,36,0);letter(33,y,36,0)
  }
  i+=1
 }
}
#[inline(never)] unsafe fn initials(){
 let mut i=0;
 while i<3{
  let bank=if i==s(86){256}else{0};
  ir68_panel(0x2d2200+bank+(s(87+i)<<3),0x700f+((14+5*i)<<5),2,2);
  i+=1
 }
}
#[inline(never)] unsafe fn rank(){
 let i=ir68_arcade::rank(5,s(10),|j|h(SCORES+4+(j<<3)));
 if i==5{w(100,1);w(101,h(0x100200));score_table();return}
 pb(0x320000,29);page_fix(10,2);w(85,i);w(86,0);w(87,0);w(88,0);w(89,0);
 ir68_panel(0x2d2710,0x712f,3,2);value(26,11,points(),1);initials()
}
#[inline(never)] unsafe fn demo(){
 // Environnement indépendant des paramètres de la partie payée.
 let hard=s(55);w(98,2);w(55,0);load(1);w(55,hard);
 let take=s(103);w(104,take);w(103,ir68_arcade::rotate(take,3));
 if take==1{w(2,7397);w(3,4216);w(4,0)}
 else if take==2{w(2,8030);w(3,9887);w(4,128)}
 else{w(2,9847);w(3,6269);w(4,64)}
 w(50,s(4));
 // Garder les trois dernières lignes et leur palette pendant le changement.
 ir68_game_ink();ir68_panel(0x2d3900,0x7001,40,23);
 ir68_panel(0x2d2600,0x7018,40,2);
 w(1,0);w(45,65535);w(69,65535);w(16,h(0x100200));w(19,2);
 pb(0x320000,if s(102)==0{20}else{15});w(99,h(0x100200));w(39,0);w(98,1)
}
#[inline(never)] unsafe fn attract(now:i32)->bool{
 pet();
 let key=PROFILE.remap(!b(0x300000)&255)&255;
 if s(57)!=s(59)||key&16!=0{
  w(98,0);begin(false,key);return true
 }
 if key&96!=0{
  w(98,0);w(12,key);
  if key&32!=0{controls()}else{score_table()}
  return true
 }
 pulse(now);
 if CYCLE.demo_done(now,s(99),s(6)==0){
  w(12,key);score_table();w(98,0);return true
 }
 false
}
