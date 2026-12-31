"""Construction locale de Wolf3D-NeoGeo pour la démo WL1."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile

ROOT=Path(__file__).resolve().parent
DIFFICULTES=("tres-facile","facile","normale","difficile")
REQUIRED={'AUDIOHED.WL1':'39351624ae6f8eef4b873e060c1a6f3e5ee7e81c4939c485275a89b145336338',
          'AUDIOT.WL1':'1e2c9ae30398a14c61a4ddd39aabaa0dbcc984cc4924a3e51df75574c259cfb9',
          'GAMEMAPS.WL1': 'a6a6654b342f2c027bcb22bfce0a41f9fc0063b775e9e4da0c771970e53e11aa',
          'MAPHEAD.WL1': '3458f661c9b875bca99ea22a7267771fad8f2a33c699ea732cf7c3322909bf8c',
          'VGADICT.WL1': '59878fec65f033b00dbb1240317d1793f5858213dc8013b4d68f9ac8b45b0c80',
          'VGAGRAPH.WL1': 'd5176f843c53415132db199c19f38591eaf3cedd35a4f7eb2698c1865d83030d',
          'VGAHEAD.WL1': 'f4cc800dc8444373092d4eaa5d6ab59d63d23a510a9d38b73ca9b3dbb700d18b',
          'VSWAP.WL1': '698f217257e2cbb951a4d110ba09140291f38d0121b3784d1d6be59c03a6b47b',
          'WOLF3D.EXE': '75bd63f1db75be77a9dfd317144fec2a86d2a409dd3b6847a251a2565b646280'}

def read_files(src):
    found={}
    def add(name,size,read):
        name=name.replace(chr(92),"/").rsplit("/",1)[-1].upper()
        if name not in REQUIRED:return
        if name in found:raise ValueError(f"Doublon dans la source, {name}")
        if size>2_000_000:raise ValueError(f"Taille inattendue de {name}")
        data=read()
        if hashlib.sha256(data).hexdigest()!=REQUIRED[name]:
            raise ValueError(f"{name} ne correspond pas à l’édition WL1 prise en charge.")
        found[name]=data
    if src.is_dir():
        for f in src.iterdir():
            if f.is_file():add(f.name,f.stat().st_size,f.read_bytes)
    else:
        with zipfile.ZipFile(src) as z:
            for f in z.infolist():
                add(f.filename,f.file_size,lambda:z.read(f))
    missing=sorted(set(REQUIRED)-set(found))
    if missing:raise ValueError("Fichiers absents — "+", ".join(missing))
    return found

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demo",type=Path,help="Archive ZIP ou dossier de la démo WL1")
    parser.add_argument("--sortie",type=Path,default=Path("Wolf3D-NeoGeo-WL1"),help="Nouveau dossier de destination")
    parser.add_argument("--verifier",action="store_true",help="Examiner les fichiers source sans générer de ROM")
    parser.add_argument("--systeme",choices=("mvs","aes"),default="mvs",help="MVS avec Soft DIP ou AES avec choix de difficulté")
    parser.add_argument("--vies",type=int,choices=(2,3,4,5),default=3,help="Vies par crédit par défaut")
    parser.add_argument("--difficulte",choices=DIFFICULTES,default="normale",help="Difficulté MVS par défaut (normale = Bring 'em on!)")
    parser.add_argument("--son-demo",choices=("avec","sans"),default="avec",help="Son de la boucle de présentation")
    parser.add_argument("--inspecter-wl6",action="store_true",help="Inventaire des 60 cartes WL6 sans conversion")
    parser.add_argument("--episode",type=int,choices=range(1,7),help="Filtre du rapport WL6")
    args=parser.parse_args()
    if args.systeme=="aes" and (args.vies,args.difficulte,args.son_demo)!=(3,"normale","avec"):
        parser.error("Les réglages Soft DIP sont réservés au système mvs.")
    if args.inspecter_wl6:
        sys.path.insert(0,str(ROOT/"outils"))
        from wl6 import inspect
        print(json.dumps(inspect(args.demo,args.episode),indent=2))
        return
    if args.episode:parser.error("--episode nécessite --inspecter-wl6")
    files=read_files(args.demo)
    print("Neuf fichiers WL1 reconnus. Aucun programme DOS ne sera lancé.",flush=True)
    if args.verifier:return
    dest=args.sortie.absolute()
    if dest.exists():raise ValueError(f"Le dossier {dest} existe déjà. Choisir un autre nom avec --sortie.")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent,prefix=".construction-") as work:
        w=Path(work)
        # Reconstituer uniquement les entrées contrôlées sans extraire le ZIP fourni.
        with zipfile.ZipFile(w/"source.zip","w") as z:
            for k,b in sorted(files.items()):z.writestr(k,b)
        for name in ("rust.bin","start.bin","mute.bin","angles.bin","center.bin"):
            shutil.copyfile(ROOT/("moteur-aes" if args.systeme=="aes" else "moteur")/name,w/name)
        print("Conversion des palettes, des sprites et des textures des dix niveaux et de l’audio…",flush=True)
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",TMPDIR=work,TMP=work,TEMP=work)
        subprocess.run([sys.executable,"-B",str(ROOT/"outils"/"pack.py"),"source.zip",str(args.vies),str(DIFFICULTES.index(args.difficulte)),"1" if args.son_demo=="sans" else "0",args.systeme],cwd=w,env=env,check=True)
        report=json.loads((w/"graphismes.json").read_text())
        report.pop("source",None)
        report["fichiers"]=REQUIRED
        report["systeme"]=args.systeme
        if args.systeme=="aes":report["salon"]=dict(vies=3,difficultes=4)
        else:report["defauts_mvs"]=dict(vies=args.vies,difficulte=args.difficulte,son_demo=args.son_demo)
        rom=w/"Wolf3D-NeoGeo.neo"
        report["sha256"]=hashlib.sha256(rom.read_bytes()).hexdigest()
        out=w/"sortie"
        out.mkdir()
        rom.rename(out/rom.name)
        (out/"rapport.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        dest.mkdir()
        try:
            for f in out.iterdir():f.rename(dest/f.name)
        except Exception:
            for f in ("Wolf3D-NeoGeo.neo","rapport.json"):
                (dest/f).unlink(missing_ok=True)
            dest.rmdir()
            raise
        print("ROM locale",dest/rom.name)
        print("SHA-256",report["sha256"])

if __name__=="__main__":
    try:main()
    except (ValueError,OSError,zipfile.BadZipFile,subprocess.CalledProcessError) as e:
        sys.exit(f"Import interrompu — {e}")
