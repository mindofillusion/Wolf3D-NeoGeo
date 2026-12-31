// Sonde hôte de la P48, sans écriture dans la mémoire de la machine.
#[path = "../ir68/ir68_3d/sprite_mask.rs"]
mod sprite_mask;
use sprite_mask::SpriteLine;

// Colonne supplémentaire conservée à chaque incrément de zoom X.
const ORDER: [u8; 16] = [8,4,12,2,14,6,10,0,9,3,15,7,13,1,11,5];

#[no_mangle]
pub unsafe extern "C" fn inspect(vram:*const u16, bank:*const u8, zoom:*const u8,
                                 first:usize, out:*mut u64) -> i32 {
    if first!=192 && first!=256 {return -1}
    let v = std::slice::from_raw_parts(vram,0x8600);
    let c = std::slice::from_raw_parts(bank,1<<26);
    let lo = std::slice::from_raw_parts(zoom,65536);
    let mut lines:[SpriteLine;224] = std::array::from_fn(|_|SpriteLine::default());
    let (mut active, mut painted, mut visible)=(0u64,0u64,0u64);
    for j in (0..64).rev() {
        let id=first+j;
        let yword=v[0x8200+id] as usize;
        let rows=yword&63;
        if rows==0 {continue}
        if rows>16 || yword&64!=0 {return -2}
        active |= 1<<j;
        let z=v[0x8000+id] as usize;
        let mut x=(v[0x8400+id]>>7) as i16;
        if x>=320 {x-=512}
        let mut columns=0u16;
        for &p in &ORDER[..1+((z>>8)&15)] {columns|=1<<p}
        for (i,line) in lines.iter_mut().enumerate() {
            let r=(i+16+(yword>>7))&511;
            if r>=rows*16 {continue}
            let src=lo[(z&255)*256+r] as usize;
            let at=id*64+2*(src>>4);
            let attr=v[at+1] as usize;
            if attr&12!=0 {return -3}
            let tile=(v[at] as usize|((attr&0xf0)<<12))&0x7ffff;
            let row=tile*128+4*((src&15)^if attr&2!=0{15}else{0});
            let bits=|k:usize| c[k]|c[k+1]|c[k+2]|c[k+3];
            let mut raw=bits(row+64) as u16|((bits(row) as u16)<<8);
            if attr&1!=0 {raw=raw.reverse_bits()}
            let mut mask=0u16;
            let mut cols=columns;
            let mut b=1;
            while cols!=0 {
                if raw&(1<<cols.trailing_zeros())!=0 {mask|=b}
                b<<=1;
                cols&=cols-1;
            }
            if mask!=0 {
                if SpriteLine::default().add(x,mask)!=0 {painted|=1<<j}
                if line.add(x,mask)!=0 {visible|=1<<j}
            }
        }
    }
    out.write(active);
    out.add(1).write(painted);
    out.add(2).write(visible);
    0
}
