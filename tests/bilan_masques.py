"""Recalcul du potentiel d'occultation sur les deux passages des 60 scènes."""
import json
from pathlib import Path

result=dict(omises_rom=0,balayages=0,images=0,bandes_actives=0,bandes_peintes=0,bandes_masquees=0,
            groupes_peints=0,groupes_masques=0,images_avec_groupe_masque=0,
            intervalles_trois=0,avec_groupe_masque=0,avec_bande_masquee=0)
for i in range(1,61):
    def read(directory):
        return json.loads(Path(directory,str(i)+'.json').read_text())
    key,pages=read('charge')
    data=read('masques')
    assert i==key and len(pages)==len(data['crc'])==240
    assert data['crc']==read('controle')
    result['omises_rom']+=data['omises']
    result['balayages']+=len(pages)
    changes=[k for k in range(1,len(pages)) if pages[k]!=pages[k-1]]
    assert [r[0] for r in data['frames']]==[k for k in changes if k>=4]
    late={b for a,b in zip(changes,changes[1:]) if b-a==3}
    result['intervalles_trois']+=len(late)
    for k,a,b,v,g,h in data['frames']:
        assert 0<=v<=b<=a<=64 and 0<=h<=g<=b
        result['images']+=1
        result['bandes_actives']+=a
        result['bandes_peintes']+=b
        result['bandes_masquees']+=b-v
        result['groupes_peints']+=g
        result['groupes_masques']+=g-h
        result['images_avec_groupe_masque']+=g>h
        if k in late:
            result['avec_groupe_masque']+=g>h
            result['avec_bande_masquee']+=b>v
assert result["omises_rom"] > 0 and result["intervalles_trois"] == 0
print(result)
Path('masquage.json').write_text(json.dumps(result,indent=2)+'\n')
