"""Contrôle P49 sur les traces intégrales de Geolith. Aucune ROM requise."""
from hashlib import sha256
import json
from pathlib import Path
import struct
from mesures import cadence

def records(path):
    return list(struct.iter_unpack(">HI9H", path.read_bytes()))

def control(name, targets):
    reference = Path("reference-p46")
    a = records(reference / (name + ".trace"))
    b = records(Path(name + ".trace"))
    pad = Path(name + "-pad.bin").read_bytes()
    baseline = json.loads((reference / (name + "-mesures.json")).read_text())
    assert sha256(pad).hexdigest() == baseline["manette"]
    assert sha256((reference / (name + ".trace")).read_bytes()).hexdigest() == baseline["trace"]
    assert len(a) == len(b) == len(pad) // 2 == baseline["balayages"]
    assert {r[2] for r in b if r[3] == 0} == set(range(1,11))
    log = Path(name + ".log").read_text().splitlines()
    rom = json.loads(Path("mvs-campagne.json").read_text())["sha256"]
    assert log[0].split() == [name, rom, str(len(b))]
    assert log[-1].split() == ["fin", str(len(b)-1), "9", str(baseline["score"]), "0", "0"]
    before, after = cadence(a), cadence(b)
    assert [row[1] for row in before["retards"]] == targets
    assert not after["retards"] and after["sous_30"] == 0
    assert after["min_59"] >= before["min_59"]
    assert after["combat_min_59"] >= before["combat_min_59"]
    assert b[-1][3] == 9 and b[-1][5] == a[-1][5]
    # Les valeurs intermédiaires de la RAM sont échantillonnées même
    # au milieu d'un calcul. Comparer aussi la suite ordonnée des valeurs.
    def changes(rows, j):
        return [r[j] for i,r in enumerate(rows) if i == 0 or r[j] != rows[i-1][j]]
    names = ("page","pixels","etage","mode","pas","score","vies","reprises",
             "effectif","actifs","eliminations")
    differences = {}
    for j,key in enumerate(names):
        count = sum(x[j] != y[j] for x,y in zip(a,b))
        same = changes(a,j) == changes(b,j)
        differences[key] = dict(balayages_differents=count, suite_identique=same)
        if j in (2,6,7,8):
            assert not count, (name,key,count)
        if j in (3,4,5,10):
            # La RAM est lue en milieu de balayage, parfois avant la mise
            # à jour du compteur. Toute transition doit rester à ±1.
            assert same, (name,key)
            def dates(rows):
                return [i for i in range(1,len(rows)) if rows[i][j]!=rows[i-1][j]]
            shift = max((abs(x-y) for x,y in zip(dates(a), dates(b))), default=0)
            assert shift <= 1, (name,key,shift)
            differences[key]["decalage_max"] = shift
        if j == 9:
            # La sonde parcourt les acteurs pendant les mises à jour de la RAM.
            # Un seul acteur de différence sur un seul relevé consécutif.
            assert all(abs(x[j]-y[j]) <= 1 for x,y in zip(a,b))
            assert not any(a[i][j]!=b[i][j] and a[i-1][j]!=b[i-1][j]
                           for i in range(1,len(b)))
    def around(rows, i):
        # Inclure un balayage supplémentaire pour le début du scanout.
        return dict(pages=[k for k in range(i-4,i+3) if rows[k][0]!=rows[k-1][0]],
                    pixels=[k for k in range(i-4,i+3) if rows[k][1]!=rows[k-1][1]])
    for i in targets:
        assert len(around(b,i)["pixels"]) > len(around(a,i)["pixels"]), (name,i)
    return dict(rom=rom, p46=before,p49=after,comparaison=differences,
                passages=[dict(index=i,avant=around(a,i),apres=around(b,i)) for i in targets])

if __name__ == "__main__":
    for name,targets in (("mvs2",[61298,62923,97116]),("mvs3",[68107,68117,120488,120626,138571])):
        info=control(name,targets)
        print(name,info["p49"]["intervalles"],info["p49"]["min_59"])
        Path(name+"-regularite.json").write_text(json.dumps(info,indent=2)+"\n")
