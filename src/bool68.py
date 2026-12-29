"""Abaissement local des booléens Rust de ce moteur, après allocation m68k."""
import re
def normalize(s):
 # La sélection conditionnelle du groupe de sprites partage les indicateurs
 # avec le test suivant. MOVEM transfère la valeur sans modifier le CCR.
 s=re.sub(r'(?m)^(\s*b(?:eq|ne)\s+(\.LBB\d+_\d+)\n)\s*move\.l\s+(%d\d), (%d\d)\n(\2:\n\s*b(?:lt|ge|gt|le)\s+)',r'\1\tmovem.l \3,-(%sp)\n\tmovem.l (%sp)+,\4\n\5',s)
 # Scc produit 0xff. Dans ces fonctions seuls les booléens logiques
 # et les conversions positives sont concernés. Ne pas traiter les masques
 # signés, les décalages arithmétiques ni les autres unités de compilation.
 names='use_gate|orientation|spawn_actors|clear|shoot|choose|walk|think|initials'
 def fn(m):
  return re.sub(r'(?m)^([ \t]*s(?:le|ge|lt|gt|eq|ne|cs|cc|hi|ls)[ \t]+(%d[0-7]))\n(?=[ \t]*(?:move|and|or\.b|cmp|jsr))',r'\1\n\tneg.b \2\n',m[0])
 return re.sub(r'(?ms)^_ZN4game\d+(?:'+names+r')17h\w+E:\n.*?(?=^\.Lfunc_end)',fn,s)
