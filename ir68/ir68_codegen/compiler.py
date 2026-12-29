"""Compilation Rust vers MC68000 avec sélection automatique après rustc."""
import argparse,json,os,re,subprocess,tempfile
from pathlib import Path
import llvmlite.binding as llvm
from lower import Keep,check,scalar,projection
from object51 import Object
from orientation68 import orientation
from ranges57 import arithmetic
from matrices58 import pair as pair_block
from ranges56 import bounded
from raster import compile_static
from vectors import geometry
from loops import lower_loop
from batch114t import specialize
from flags68 import scene_2d
from rendercheck import Surface,View,publish_3d

def compile_scene(source,work,keys,tools,render,package,dest):
    """Profil 3D FIX 320 × 168. Une scène est l'unité de compilation.
    render(work,keys) produit les motifs des vues, package(work,keys)
    renvoie les octets liés, la surface et les adresses des enregistrements.
    Les références restent dans le répertoire source hors de la ROM.
    """
    from verify68 import require
    keys=list(map(str,keys))
    require(keys and len(keys)==len(set(keys)) and all(k.isascii() and k.isalnum() for k in keys),"Identifiants de vue")
    require(source.resolve()!=work.resolve(),"Répertoire source partagé")
    work.mkdir(parents=True,exist_ok=True)
    with (work/"points.csv").open("w") as log:
        subprocess.run([tools/"compact",source,work,*keys],stdout=log,check=True)
    frames=[((work/(k+".input")).read_bytes(),(work/(k+".points")).read_bytes(),
             (source/(k+".idx")).read_bytes()) for k in keys]
    palette=(source/"palette").read_bytes()
    require(len(palette)==32*len(keys),"Une palette par vue")
    render(work,keys)
    subprocess.run([tools/"tree",work],check=True)
    data,surface,records=package(work,keys)
    require(len(records)==len(keys),"Nombre de vues lié")
    views=[View(k,records[i],*frames[i],palette[32*i:32*i+32]) for i,k in enumerate(keys)]
    return publish_3d(dest,data,surface,views)

def sound_port(text):
    """Sélectionner le contrôle CCR sur une écriture directe du verrou sonore."""
    return bool(re.search(r"^\s*store volatile i8 [^,\n]+, ptr inttoptr \(i32 3276800 to ptr\)(?:,|$)",text,re.M))

def optimize(ll,raw,dest,ram=None,allocate=True,dbra=True,pair=None,pair_mode='guard',allow_orientation=True,uses_3d=False,uses_2d=False,word_guards=False):
    text=ll.read_text()
    obj=Object(raw.read_bytes())
    uses_3d=uses_3d or "ir68_3d" in text or any(n.startswith(".ir68.") for n in obj.names)
    uses_2d=uses_2d or scene_2d(text)
    assembly=ll.with_suffix(".s")
    has_asm=assembly.is_file()
    flag_sites=[]
    stack_sites=[]
    address_sites=[]
    index_sites=[]
    scale_sites=[]
    returns=[]
    word_sites=[]
    # Le défaut de lecture indexée peut se produire aussi dans les menus.
    if has_asm:
        from stack_words import check_stack_words
        source_asm=assembly.read_text()
        if word_guards:
            from width68 import word_shift
            from logical68 import logical
            source_asm,word_sites=word_shift(source_asm,text)
            source_asm,logical_sites=logical(source_asm,text)
            word_sites.extend(logical_sites)
            if word_sites:print("IR68 i16",word_sites)
        check_stack_words(text,source_asm)
        from bool68 import scaled_selects
        from returns68 import aggregate_returns
        normalized,scale_sites=scaled_selects(source_asm,text)
        normalized,returns=aggregate_returns(normalized,text)
    audio=sound_port(text)
    guarded=has_asm and (uses_2d or uses_3d or audio or bool(scale_sites or returns or word_sites))
    if guarded:
        import runpy
        guards=Path(__file__).resolve().parents[1]/"ir68_3d/tools/ccr.py"
        from flags68 import prepare_assembly,assemble_prepared
        from bool68 import indices
        generated,index_sites=indices(normalized,text)
        protected,stack_sites,flag_sites=prepare_assembly(generated)
        from address68 import address_words
        protected,address_sites=address_words(protected)
        runpy.run_path(str(guards))["check_assembly"](protected)
        if flag_sites or stack_sites or index_sites or scale_sites or returns or address_sites or word_sites:
            result=assemble_prepared(protected,raw.read_bytes(),dest.parent)
            obj=Object(result)
            dest.with_suffix(".rust.o").write_bytes(result)
            dest.with_suffix(".s").write_text(protected)
    if ".ir68.wide" in obj.names:
        from wide99 import profile
        profile(obj)
    from stream63 import compile_stream
    compile_stream(obj,dest)
    summary={}
    pairs=[]
    retained=[]
    selections=compile_static(obj)
    plan=dest.with_suffix('.tri.bin')

    with llvm.create_context() as ctx, llvm.parse_assembly(text,context=ctx) as m:
        m.verify()
        check(m.triple=='m68k-unknown-linux-gnu')
        for f in m.functions:
            if f.is_declaration:continue
            if f.name=="ir68_fps_ground140":
                from ground68 import specialize as ground_kernel
                ground=ground_kernel(obj,f.name)
                if ground:
                    summary[f.name]=ground
                # Sans preuve de conformité, conserver la routine de départ.
                continue
            if f.name=="ir68_fps_wall64":
                from wall68 import specialize as wall_kernel
                from indexed68 import specialize as indexed_kernel
                wall=indexed_kernel(obj,f.name) or wall_kernel(obj,f.name)
                if wall:
                    summary[f.name]=wall
                    continue
            if f.name=="ir68_fps_nearest":
                from nearest68 import specialize as rotate_nearest
                result=rotate_nearest(obj,f.name)
                if result:
                    summary[f.name]=result
                    continue
            if f.name=="ir68_fps_basis":
                from basis68 import specialize as rotate_basis
                result=rotate_basis(obj,f.name)
                if result:
                    summary[f.name]=result
                    continue
            if f.name=="ir68_fps_strip32":
                from fps68 import specialize as grid_kernel
                grid=grid_kernel(obj,f.name)
                if grid:
                    summary[f.name]=grid
                    continue
            batch=specialize(obj,f.name)
            if batch:
                summary[f.name]=batch
                continue
            if pair is not None:
                try:pairs.append(pair_block(f,pair_mode))
                except Keep:pass
            proof=None
            try:
                try:
                    try:
                        check(allow_orientation)
                        code=orientation(f)
                        kind='orientation'
                    except Keep:
                        code=scalar(f)
                        kind='integer'
                except Keep:
                    try:
                        kind,code=geometry(f,allocate)
                    except Keep:
                        try:
                            kind,code=lower_loop(f,allocate,dbra)
                        except Keep:
                            try:
                                code,proof=bounded(f)
                                kind='bounded'
                            except Keep:
                                try:
                                    code,proof=arithmetic(f)
                                    kind='arithmetic'
                                except Keep:
                                    code=projection(f,ram)
                                    kind='projection'
                asm=''.join(('' if line.endswith(':') else '    ')+line+'\n' for line in code)
                with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
                    src=Path(temp)/'kernel.s'
                    src.write_text(asm)
                    out=src.with_suffix('.bin')
                    subprocess.run([os.environ.get('IR68_VASM','./vasmm68k_mot'),'-quiet','-m68000','-Fbin','-o',out,src],check=True)
                    block=out.read_bytes()
                before=obj.replace(f.name,block,kind in ('projection','bounded'),kind not in ('projection','bounded','integer'),kind=='arithmetic',kind=='orientation')
                summary[f.name]=dict(kind=kind,before=before,after=len(block),asm=asm)
                if proof:summary[f.name]['bounds']=proof
            except Keep:
                retained.append(f.name)
                continue
    if pair is not None:
        if len(pairs)!=1:raise ValueError('Une paire miroir reconnue est nécessaire')
        pair.write_text(''.join(('' if op.endswith(':')else '    ')+op+'\n' for op in pairs[0]))
    dest.write_bytes(obj.raw)
    if selections is not None:
        plan.write_bytes(selections)
        print(len(selections), "triangles analysés", sum(bool(m) for m in selections), "spécialisés")
    elif plan.is_file():
        plan.unlink()
    dest.with_suffix('.json').write_text(json.dumps(summary,indent=2,sort_keys=True))
    path=dest.with_suffix(".3d.json")
    if uses_3d or any(v["kind"] in ("projection","verified-batch","orientation") for v in summary.values()):
        path.write_text(json.dumps(dict(stage="object",ccr_branches=flag_sites,bool_indices=index_sites,scaled_selects=scale_sites,aggregate_returns=returns,stack_offsets=stack_sites,**({"address_words":address_sites} if address_sites else {}),assembly_checked=guarded,sound_port=audio,specialized={k:v["kind"] for k,v in summary.items()},
            verified={k:v["checks"] for k,v in summary.items() if "checks" in v},
            retained=retained,pixels="requires linked scene"),indent=2))
        print("IR68 3D",path,len(retained),"fonctions conservées sans transformation")
    else:
        path.unlink(missing_ok=True)
    ccr=dest.with_suffix(".ccr.json")
    if uses_2d or audio or scale_sites or returns:
        ccr.write_text(json.dumps(dict(scene_2d=uses_2d,sound_port=audio,checked=guarded,ccr_branches=flag_sites,
                            bool_indices=index_sites,scaled_selects=scale_sites,aggregate_returns=returns,stack_offsets=stack_sites,**({"address_words":address_sites} if address_sites else {})),indent=2))
    else:
        ccr.unlink(missing_ok=True)
    return summary

def compile_sprites(args, dest, work):
    """Traiter la banque adjacente au module Rust, sans option de contournement."""
    sources = [Path(s) for s in args if str(s).endswith(".rs") and Path(s).is_file()]
    banks = [s.with_suffix(".sprites") for s in sources if s.with_suffix(".sprites").is_file()]
    if not banks:
        return
    if len(banks) != 1:
        raise ValueError("Plusieurs banques de sprites pour le même objet")
    tool = work / "sprites68"
    src = Path(__file__).resolve().with_name("sprites68.rs")
    subprocess.run([args[0], "--edition=2021", "-O", str(src), "-o", str(tool)], check=True)
    subprocess.run([tool.resolve(), banks[0].resolve()], cwd=work, check=True)
    for name in ("bank", "idx", "desc", "scb", "stats"):
        (work/name).replace(dest.with_suffix(".sprites."+name))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--word-guards',action='store_true',help="Corriger les lectures i16 et les booléens pour le profil LLVM 19")
    p.add_argument('--no-register-cache',action='store_true',help='Désactiver la réutilisation des mots contigus en registres')
    p.add_argument('--no-orientation',action='store_true',help="Conserver le calcul d'orientation de rustc")
    p.add_argument('--no-dbra',action='store_true',help='Utiliser SUBQ et BNE pour les lots')
    p.add_argument('--pair-mode',choices=['guard','dense','hybrid'],default='guard',help='Convention miroir en registres, IR68 57 ou chargement groupé IR68 58')
    p.add_argument('--pair-asm',type=Path,help='Bloc miroir avec sélection de matrice en registres')
    p.add_argument('--ram',type=lambda x:int(x,0),help='Base du tableau RAM de triplets, optionnelle')
    p.add_argument('--out',type=Path,required=True,help='Nouvel objet ELF')
    p.add_argument('args',nargs=argparse.REMAINDER,help='-- chemin de rustc et arguments de compilation')
    a=p.parse_args()
    check(a.args[:1]==['--'] and len(a.args)>1 and a.out.suffix=='.o')
    if a.ram is not None:check(0<a.ram<0x800000 and a.ram%2==0)
    # Une seule invocation produit le code et son IR associé.
    with tempfile.TemporaryDirectory(dir=a.out.parent) as d:
        here=Path(d)
        subprocess.run(a.args[1:]+['--emit=llvm-ir,obj,asm','--out-dir',d],check=True)
        ll,=here.glob('*.ll')
        obj=ll.with_suffix('.o')
        a.out.with_suffix('.s').write_bytes(ll.with_suffix('.s').read_bytes())
        a.out.with_suffix('.rust.o').write_bytes(obj.read_bytes())
        a.out.with_suffix('.ll').write_bytes(ll.read_bytes())
        from present68 import emit
        emit(ll.read_text(),a.out)
        compile_sprites(a.args[1:],a.out,here)
        report=optimize(ll,obj,a.out,a.ram,not a.no_register_cache,not a.no_dbra,a.pair_asm,a.pair_mode,not a.no_orientation,any('ir68_3d' in arg for arg in a.args),uses_2d=scene_2d('',a.args),word_guards=a.word_guards)
        print(a.out,len(report),'fonctions spécialisées')

