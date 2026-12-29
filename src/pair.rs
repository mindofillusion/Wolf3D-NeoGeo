use ir68_3d::zoom5;
use std::io::{Read,Write};

fn atlas(){
    let mut buf=Vec::new();
    std::io::stdin().read_to_end(&mut buf).unwrap();
    // 25 matériaux x 6 filtres. Un profil contient cinq décalages U,
    // puis les 256 ou 512 lignes de texture de chaque pixel de sortie.
    let (count,n)=(buf[0] as usize,buf[1] as usize);
    assert!(count==25 && n==30);
    let (layers,rest)=buf[2..].split_at(count*6*4096);
    let mut edges=rest;
    let mut rom=Vec::with_capacity(64<<20);
    for index in (0..n).step_by(2) {
        let height=if index<24 {256} else {512};
        let stride=6+5*height;
        let (two,tail)=edges.split_at(2*stride);
        edges=tail;
        for m in 0..count{
            for u in 0..64{
                for tile in 0..height/16{
                    let mut sides=[[0u8;80];2];
                    for (dst,s) in sides.iter_mut().zip(two.chunks_exact(stride)){
                        let k=(m*6+s[0] as usize)*4096;
                        for x in 0..5{
                            let j=(u+s[1+x] as usize)&63;
                            for y in 0..16{
                                let v=s[6+height*x+16*tile+y] as usize;
                                if v<64{dst[5*y+x]=layers[k+64*v+j]}
                            }
                        }
                    }
                    rom.extend(zoom5::pair(&sides[0],&sides[1]).unwrap());
                }
            }
        }
    }
    // Les masques commencent toujours à la tuile 0x7d000.
    let stop=(0x7d000-51200)*128;
    assert_eq!(rom.len(),stop);
    assert_eq!(edges.len()%160,0);
    rom.resize(stop,0);
    for rim in edges.chunks_exact(160){
        rom.extend(zoom5::pair(rim[..80].try_into().unwrap(),rim[80..].try_into().unwrap()).unwrap());
    }
    std::io::stdout().write_all(&rom).unwrap();
}

