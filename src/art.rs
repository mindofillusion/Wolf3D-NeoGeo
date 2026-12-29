use ir68_3d::tiles::{fix,sprite};
include!("pair.rs");
fn main(){
 match std::env::args().nth(1).as_deref(){
   Some("atlas")=>return atlas(),
   Some("asm")=>{
     println!("zoom5_base equ {}",zoom5::zoom(0));
     println!("zoom5_second equ {}",zoom5::View::Second.attributes(0));
     let mut buf=Vec::new();
     for phase in 0..=24 {
        let t=phase as f64/24.;
        let down=(72.*t*t*(3.-2.*t)).round() as i16;
        for z in 0..256 {
            let (zoom,pos)=zoom5::centered_wall(219,z.max(1),100,down).unwrap();
            buf.extend(zoom.to_be_bytes());
            buf.extend(pos.to_be_bytes());
        }
     }
     buf.extend((0..512).map(|y|zoom5::centered_row(y).unwrap_or(255)));
     std::fs::write("center.bin",buf).unwrap();
     return
   }
   _=>{}
 }

 let mut angles=Vec::new();
 for a in 0..256{
  for x in 0..64{
   
   let t=(a as f64)*std::f64::consts::TAU/256.;
   let k=(x as f64-31.5)/43.8;
   let dx=((t.cos()+t.sin()*k)*4096.).round() as i16;
   let dy=((t.sin()-t.cos()*k)*4096.).round() as i16;
   let step=|v:i16|if v==0 {32000} else {(1048576.0/(v.abs() as f64)).round().min(32000.) as i16};
   for v in [dx,dy,step(dx),step(dy)]{angles.extend(v.to_be_bytes())}
  }
 }
 std::fs::write("angles.bin",angles).unwrap();
 if std::env::args().nth(1).as_deref()==Some("angles"){return}
 let mut c=Vec::new();
 for tile in std::fs::read("walls.raw").unwrap().chunks_exact(256){
  c.extend(sprite(tile.try_into().unwrap()).unwrap())
 }
 std::fs::write("c.bin",c).unwrap();
 let mut s=Vec::new();
 for tile in std::fs::read("hud.raw").unwrap().chunks_exact(64){
  s.extend(fix(tile.try_into().unwrap()).unwrap())
 }
 std::fs::write("s.bin",s).unwrap();
 let n=ir68_portal::peak(224,&[(0,224,20),(0,224,64),(0,224,10)]);
 std::fs::write("budget.txt",format!("Pic SCB théorique {}\n",n)).unwrap()
}
