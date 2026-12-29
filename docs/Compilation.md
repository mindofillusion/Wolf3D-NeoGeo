# Construire et vérifier la P44

## Choisir une méthode

- Pour jouer directement, télécharger [la cartouche](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo.neo). Le BIOS MVS doit être fourni séparément.
- Pour fabriquer une ROM personnalisée avec les neuf fichiers WL1 de la démo, extraire le [kit P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Kit.zip) et suivre [la notice](../kit/LISEZ-MOI.md). Les [réglages](Reglages.md) expliquent les vies par crédit, la difficulté et le son de la démonstration.
- Pour étudier le moteur, le [package complet](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44.zip) réunit les sources, le kit compilé et la ROM. Dans une copie Git, construire les cinq composants avant d’utiliser les outils de kit/.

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
    bash compiler.sh

Le profil charge les options et le compilateur de la copie IR68 désignée. Utiliser uniquement une copie de confiance. La révision figée précède deux ajouts présents dans le dépôt du jeu. Le script prend donc localement [la politique de cadence](../ir68/ir68_fps/cadence.rs) et [l’audit VRAM](../ir68/ir68_codegen/vram68.md). Le compilateur produit un dossier build/p44.* distinct et actualise kit/moteur/ avec start.bin, rust.bin, angles.bin, center.bin et mute.bin. Ce dernier nom historique désigne le pilote sonore Z80. La construction de référence a reproduit les cinq fichiers à l’identique. Le rapport [vram32.json](mesures/p44/vram32.json) couvre 590 sites du programme et deux du démarrage.

## Fabriquer la cartouche

Avec la démo DOS compatible, choisir une destination neuve.

    python kit/importer.py /chemin/wolf3dsw.zip --verifier
    python kit/importer.py /chemin/wolf3dsw.zip --sortie sortie-p44
    python verifier.py sortie-p44/Wolf3D-NeoGeo.neo

Pour remplacer uniquement le programme avec le moteur compilé, utiliser la P44 publiée avec les options par défaut ou la R32 de référence.

    python kit/reconstruire.py /chemin/Wolf3D-NeoGeo.neo copie-P44.neo
    python verifier.py copie-P44.neo

Le vérificateur de publication contrôle l’en-tête, les tailles, les 64 Mio de graphismes et le SHA-256 complet. Une configuration personnalisée change volontairement cette dernière empreinte. Les options --r31 et --ir68 vérifient respectivement la R31 originale et sa variante consolidée. Leur [guide historique](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/dcf212c29ee6a12286385afce0a96c7952908837/docs/Compilation.md) reste disponible.

## Refaire les calculs de cadence

L’[archive des mesures](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Mesures.zip) contient les entrées, les relevés des deux versions et les scripts d’audit. Depuis sa racine, avec Python 3.11 ou ultérieur, exécuter les commandes suivantes.

    python3 Controles/time70.py
    python3 Controles/stats44.py m1 Resultats
    python3 Controles/regularite.py Resultats/parcours.json
    python3 Controles/bilan44.py Resultats m1

m1 identifie la construction P44 validée. Ces scripts recalculent les résultats sur les traces fournies. Un nouveau relevé nécessite le noyau Geolith instrumenté et le BIOS. Voir [le bilan](Validation.md) pour le périmètre et les limites.
