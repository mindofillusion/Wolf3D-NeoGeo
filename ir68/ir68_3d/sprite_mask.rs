//! Occultation exacte d'une ligne de sprites, de l'avant vers le fond.
//! Seuls les pixels opaques effectivement émis alimentent la couverture.
//! Un bit 0 (trou, découpe ou bande rejetée) ne cache jamais un autre objet.
//! Une bande entière peut être omise si aucun de ses pixels ne contribue
//! sur toutes les lignes. Repartir avec une ligne vide à chaque Y.

#[derive(Default)]
pub struct SpriteLine {
    words: [u16; 20],
}

impl SpriteLine {
    /// Bit de poids faible à gauche, après retournement et réduction.
    /// Renvoie les pixels encore visibles dans le repère local de la bande.
    #[inline]
    pub fn add(&mut self, x: i16, opaque: u16) -> u16 {
        if opaque == 0 || !(-15..320).contains(&x) {
            return 0;
        }
        if x < 0 {
            let shift = -x;
            let bits = opaque >> shift;
            let fresh = bits & !self.words[0];
            self.words[0] |= bits;
            return fresh << shift;
        }
        let i = (x >> 4) as usize;
        let shift = x & 15;
        let low = opaque << shift;
        let mut fresh = (low & !self.words[i]) >> shift;
        self.words[i] |= low;
        if shift != 0 && i < 19 {
            let high = opaque >> (16 - shift);
            fresh |= (high & !self.words[i + 1]) << (16 - shift);
            self.words[i + 1] |= high;
        }
        fresh
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn holes_and_multiple_sprites() {
        let mut line = SpriteLine::default();
        assert_eq!(line.add(9, 0xf00f), 0xf00f);
        assert_eq!(line.add(13, 0x7f), 0x7f);
        assert_eq!(line.add(9, 0xffff), 0x0800);
        assert_eq!(line.add(9, 0xffff), 0);
        assert_eq!(line.add(-15, 0xffff), 0x8000);
        assert_eq!(line.add(319, 0xffff), 1);
    }
    #[test]
    fn agrees_with_pixel_reference() {
        for origin in -32..350 {
            let mut line = SpriteLine::default();
            let mut pixels = [false; 320];
            for (dx, mask) in [(0, 0x0ff0), (-5, 0xa977), (6, 0x5bad), (0, 0xffff)] {
                let x = origin + dx;
                let mut expected = 0;
                for bit in 0..16 {
                    let i = (x + bit) as usize;
                    if i < 320 && mask & (1 << bit) != 0 && !pixels[i] {
                        expected |= 1 << bit;
                        pixels[i] = true;
                    }
                }
                assert_eq!(line.add(x, mask), expected);
            }
        }
    }
}
