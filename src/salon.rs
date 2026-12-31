// Mode 12 réservé à la nouvelle partie AES. Le mot 55 reste la difficulté
// choisie pour tout l'épisode, y compris les vies et les Continue.
const CHOICE:i32=12;
#[inline(never)] unsafe fn selection(){
 // Seuls le curseur, le portrait et les six palettes changent.
 let addr=0x2dca00+(s(55)<<9);
 ir68_ink(addr,6);
 ir68_panel(addr+192,0x740f,3,4);
 ir68_panel(addr+216,0x70ac,3,12)
}
#[inline(never)] unsafe fn open_difficulty(key:i32){
 pet();w(98,0);w(39,CHOICE);w(1,0);w(45,65535);w(69,65535);
 // Le Start d'ouverture n'est ni une validation ni un second crédit.
 w(59,s(57));w(12,key);
 ir68_panel(0x2dc000,0x7001,40,28);
 selection();pet()
}
#[inline(never)] unsafe fn difficulty(key:i32,press:i32){
 let start=s(57)!=s(59);
 if press&32!=0{w(59,s(57));title();return}
 if start||press&16!=0{begin(false,key);return}
 let direction=press&3;
 if direction==1||direction==2{
  w(55,(s(55)+if direction==1{3}else{1})&3);
  selection()
 }
}
