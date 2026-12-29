//! Segments opaques dans quatre plans contigus, 320 × 200, bit fort à gauche.
//!
//! ```
//! use ir68_3d::{fill::Span,planes::Planes};
//! let mut buf=[0;32000];
//! Span::new(15,18,5).unwrap().paint(&mut buf,7).unwrap();
//! let p=Planes::new(&buf).unwrap();
//! assert_eq!(p.index(17,7),Some(5));
//! assert_eq!(p.index(18,7),Some(0));
//! ```
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Span { x:u16, end:u16, color:u8 }
impl Span {
    /// Intervalle [x, end). L'appelant coupe la ligne au préalable.
    pub const fn new(x:u16,end:u16,color:u8)->Option<Self>{
        if x>=end || end>320 || color>=16 {None} else {Some(Self{x,end,color})}
    }
    /// Convention des paires d'intersections. Deux abscisses égales donnent un point.
    pub const fn crossings(x:u16,right:u16,color:u8)->Option<Self>{
        if x>=320 || right>=320 || x>right {return None;}
        Self::new(x,if x==right {x+1} else {right},color)
    }
    /// Masques grand-boutistes des mots de 16 pixels touchés sur la ligne.
    pub fn masks(self,mut write:impl FnMut(usize,u16)){
        let a=self.x/16;
        let b=(self.end-1)/16;
        for i in a..=b {
            let mut m=0xffffu16;
            if i==a {m>>=self.x&15;}
            if i==b {m&=0xffffu16<<(15-((self.end-1)&15));}
            write(i as usize,m);
        }
    }
    /// Modifie en place uniquement les pixels désignés. Aucune allocation.
    pub fn paint(self,buf:&mut [u8;32000],y:u16)->Option<()>{
        if y>=200{return None;}
        self.masks(|i,mask|{
            for plane in 0..4 {
                let j=plane*8000+40*y as usize+i*2;
                let old=u16::from_be_bytes([buf[j],buf[j+1]]);
                let v=if self.color&(1<<plane)!=0 {old|mask} else {old&!mask};
                buf[j..j+2].copy_from_slice(&v.to_be_bytes());
            }
        });
        Some(())
    }
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn masks(){
        for x in 0..320 {for right in x..320 {
            let mut count=0;
            Span::crossings(x,right,7).unwrap().masks(|i,m|{
                assert!(i<20 && m!=0);
                count+=m.count_ones() as u16;
            });
            assert_eq!(count,(right-x).max(1));
        }}
    }
    #[test]fn guard(){
        let mut b=[0xff;32000];
        assert!(Span::new(0,0,1).is_none());
        assert!(Span::new(319,321,1).is_none());
        assert!(Span::new(0,320,16).is_none());
        assert!(Span::crossings(4,3,7).is_none());
        let s=Span::crossings(319,319,4).unwrap();
        assert_eq!(s.paint(&mut b,200),None);
        assert!(b.iter().all(|&x|x==255));
        s.paint(&mut b,199).unwrap();
        assert_eq!([b[7999],b[15999],b[23999],b[31999]],[254,254,255,254]);
    }
}
