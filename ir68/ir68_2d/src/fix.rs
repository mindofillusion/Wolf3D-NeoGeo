//! Couche FIX 40 x 28 du MVS. Coordonnées visibles, par colonne.
#[inline(always)]
pub fn address(x:i32,y:i32)->i32 {0x7001+(x<<5)+y}
#[inline(always)]
pub fn phase(last:i32,now:i32,period:i32)->bool { ((now-last)&65535)>=period }
