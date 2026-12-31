# Construire et vérifier la P48

La P48 conserve les quatre difficultés des deux variantes. Le programme MVS lit les quatre valeurs du BIOS, la console AES conserve le choix à l’écran. La banque C et le [pilote sonore](Audio-P45.md) sont inchangés.

- Pour jouer, ouvrir la ROM [AES](Salon.md) ou [MVS](Reglages.md) dans Geolith avec le BIOS correspondant.
- Pour fabriquer une ROM personnalisée, suivre la [notice du kit](../kit/LISEZ-MOI.md) avec les neuf fichiers WL1 de la démo.
- Pour reconstruire depuis la [cartouche P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo.neo), utiliser le kit compilé P48 ou compiler les cinq composants comme suit.

## Recompiler le moteur publié

Le profil de référence utilise Linux x86_64, Bash, GNU sed, Python 3.13, llvmlite 0.44.0, rustc 1.85.1 avec LLVM 19, les binutils GNU m68k-linux-gnu, VASM Motorola et Pasmo. Mettre les outils dans PATH. Si nécessaire, définir IR68_VASM avec le chemin absolu de VASM. Utiliser les sources Debian de Rust 1.85.1 et de compiler_builtins 0.1.139. Les chemins CORE_RS et BUILTINS_RS sont à adapter.

Depuis la racine du jeu, dans une copie neuve, préparer l’environnement et figer la révision publique des bibliothèques. La révision complète est importante pour reproduire le programme.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r kit/requirements.txt llvmlite==0.44.0
    git clone https://github.com/mindofillusion/ir68.git ../ir68-p44
    git -C ../ir68-p44 checkout --detach b175c3a4b538554fc703640a3fe6c1cba1906dc3
    export IR68_ROOT="$(cd ../ir68-p44/neogeo && pwd)"
    export IR68_KIT="$PWD/build/toolchain"
    export CORE_RS=/chemin/rustc-1.85.1/library/core/src/lib.rs
    export BUILTINS_RS=/chemin/compiler_builtins-0.1.139/src/lib.rs
    bash metadata.sh
    bash compiler.sh mvs
    bash compiler.sh aes

Le profil charge les options et le compilateur de la copie IR68 désignée. Utiliser uniquement une copie de confiance. La révision figée précède certains ajouts présents dans le dépôt du jeu. Le script prend donc localement [la couverture opaque](../ir68/ir68_3d/sprite_cover.rs), [la politique de cadence](../ir68/ir68_fps/cadence.rs) et [l’audit VRAM](../ir68/ir68_codegen/vram68.md). Le compilateur produit un dossier build/p45.* distinct et actualise kit/moteur/ (MVS par défaut) ou kit/moteur-aes/ (AES) avec start.bin, rust.bin, angles.bin, center.bin et mute.bin. Ce dernier nom historique désigne le pilote sonore Z80. La construction de référence a reproduit les cinq fichiers à l’identique. Chacun des audits [MVS](mesures/p48/vram-mvs.json) et [AES](mesures/p48/vram-aes.json) couvre 688 sites du programme et deux du démarrage.

## Fabriquer la cartouche

Avec la démo DOS compatible, choisir une destination neuve. Pour personnaliser la difficulté MVS, utiliser --difficulte avec tres-facile, facile, normale (Bring 'em on! par défaut) ou difficile (maximum). Le BIOS peut mémoriser une autre valeur.

    python kit/importer.py /chemin/wolf3dsw.zip --verifier
    python kit/importer.py /chemin/wolf3dsw.zip --sortie sortie-p48
    python verifier.py sortie-p48/Wolf3D-NeoGeo.neo
    python kit/importer.py /chemin/wolf3dsw.zip --systeme aes --sortie sortie-aes
    python verifier.py --aes sortie-aes/Wolf3D-NeoGeo.neo

Pour mettre à jour le programme et le pilote Z80, utiliser une MVS P48, P47, P46, P45, P44 ou R32 de référence avec les options par défaut, ou une P48, P47, P46 ou P45 AES pour reconstruire une AES. Le script détecte le système par empreinte. Pour passer de MVS à AES, réimporter la démo car la couche FIX change.

    python kit/reconstruire.py /chemin/Wolf3D-NeoGeo.neo copie-P48.neo
    python verifier.py copie-P48.neo
    python kit/reconstruire.py Wolf3D-NeoGeo-P48-AES.neo copie-AES.neo
    python verifier.py --aes copie-AES.neo

Le vérificateur de publication contrôle l’en-tête, les tailles, les 64 Mio de graphismes et le SHA-256 complet. Une configuration personnalisée change volontairement cette dernière empreinte. Utiliser --p47 ou --aes47 pour la P47, --p46 ou --aes46 pour la P46 et --p45 ou --aes45 pour la P45. L’option --p44 vérifie la P44. Les options --r31 et --ir68 vérifient respectivement la R31 originale et sa variante consolidée. Leur [guide historique](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/dcf212c29ee6a12286385afce0a96c7952908837/docs/Compilation.md) reste disponible.

## Vérifier la cadence de la P48

Voir le [protocole de validation](Validation.md) pour comparer les traces P46 et P48 à commandes identiques.

## Refaire les calculs de cadence de la P44

L’[archive des mesures](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Mesures.zip) contient les entrées, les relevés des deux versions et les scripts d’audit. Depuis sa racine, avec Python 3.11 ou ultérieur, exécuter les commandes suivantes.

    python3 Controles/time70.py
    python3 Controles/stats44.py m1 Resultats
    python3 Controles/regularite.py Resultats/parcours.json
    python3 Controles/bilan44.py Resultats m1

m1 identifie la construction P44 validée. Ces scripts recalculent les résultats sur les traces fournies. Un nouveau relevé nécessite le noyau Geolith instrumenté et le BIOS. Voir [le bilan](Validation.md) pour le périmètre et les limites.
