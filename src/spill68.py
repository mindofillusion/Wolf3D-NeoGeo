"""LLVM 19 m68k. Un slot de sauvegarde i16 ne peut pas déborder dans
le local voisin. MOVEM.W préserve le CCR. La relecture signe-étendue est
licite uniquement quand la prochaine lecture consomme le mot bas."""
import re
def repair(asm):
 def frame(match):
  body=match[0]
  for offset in set(int(i) for i in re.findall(r'movem\.l\s+%d\d, \((\d+),%sp\)',body)):
   if not re.search(r'move\.l\s+#\d+, \('+str(offset+2)+r',%sp\)',body):continue
   loc=r'\('+str(offset)+r',%sp\)'
   reloads=list(re.finditer(r'movem\.l\s+'+loc+r', (%d\d)\n',body))
   if not reloads:continue
   for r in reloads:
    use=next((x for x in body[r.end():].splitlines() if r[1] in x),'')
    if not re.match(r'\s*(?:move|add|sub|cmp)\.w\s',use):break
   else:
    body=re.sub(r'movem\.l(?=\s+(?:%d\d, '+loc+'|'+loc+r', %d\d)\n)',"movem.w",body)
  return body
 return re.sub(r'(?ms)^[A-Za-z_]\w*:\n.*?(?=^\.Lfunc_end\d+:)',frame,asm)
