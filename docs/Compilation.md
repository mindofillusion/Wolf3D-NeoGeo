# Reconstruire Wolf3D-NeoGeo R31

## Variante R31 IR68

Pour obtenir la cartouche testée sans recompiler, extraire le [kit IR68](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31-ir68/Wolf3D-NeoGeo-R31-IR68-Kit.zip) dans un dossier neuf. Depuis ce dossier, suivre la [notice](../kit/LISEZ-MOI.md#variante-r31-ir68-consolidée) avec la [R31 originale](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31/Wolf3D-NeoGeo.neo). Le kit ne contient ni cartouche, ni BIOS, ni fichiers WL1.

### Recompiler avec les bibliothèques consolidées

Dans une copie du jeu, préparer les outils de la section « Recompiler depuis les sources » et les variables `CORE_RS` et `BUILTINS_RS`. La reconstruction utilise les sources Debian de Rust 1.85.1 et de compiler_builtins 0.1.139. Le répertoire désigné par `IR68_ROOT` contient `port/` et `console/`. Choisir une copie de confiance car le script charge ses options et exécute son compilateur.

```bash
git clone https://github.com/mindofillusion/ir68.git ../ir68-r31
git -C ../ir68-r31 checkout --detach b175c3a4b538554fc703640a3fe6c1cba1906dc3
export IR68_ROOT="$(cd ../ir68-r31/neogeo && pwd)"
export IR68_KIT="$PWD/build/kit-ir68"
bash metadata.sh
bash compiler.sh
python3 kit/reconstruire.py /chemin/Wolf3D-NeoGeo.neo Wolf3D-NeoGeo-R31-IR68.neo
python3 verifier.py --ir68 Wolf3D-NeoGeo-R31-IR68.neo
```

Définir `IR68_ROOT` **avant** les deux scripts. Le profil utilise les métadonnées optimisées pour la taille et normalise les chemins de diagnostic de Rust. Le [garde 2D et 3D](https://github.com/mindofillusion/ir68/blob/b175c3a4b538554fc703640a3fe6c1cba1906dc3/neogeo/port/ir68_codegen/rendu68.md) vérifie les objets avant de corriger les copies. Une erreur « Objet hors profil » impose de vérifier les versions, les sources et les options de construction. Le compilateur traite ensuite les branchements et vérifie les retours indirects avec les sept bibliothèques. Le jeu garde ses propres sources Rust, son adaptateur, son démarrage et son pilote audio.

Chaque compilation crée un dossier distinct sous `build/` et remplace les cinq composants de `kit/moteur/` en fin de construction. Pour revenir à la R31 d’origine, exécuter `unset IR68_ROOT IR68_KIT`, relancer les deux scripts et employer le vérificateur sans `--ir68`. Les [résultats de la campagne](Validation.md#variante-r31-ir68) distinguent les deux empreintes.

## Construire la ROM avec le moteur fourni

Télécharger le [kit R31](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31/Wolf3D-NeoGeo-R31-Kit.zip) et suivre [la notice](../kit/LISEZ-MOI.md). Le kit contient les cinq composants compilés dans `moteur/`. Ils sont aussi disponibles dans `kit/moteur/` du package complet. Pour choisir ses propres réglages à la construction, utiliser la démo DOS compatible. Le script contrôle les empreintes des neuf fichiers avant l’importation.

Le [guide des réglages MVS](Reglages.md) explique comment changer la difficulté, les vies et le son de la démo dans Geolith ou définir leurs valeurs initiales avec `importer.py`.

## Recompiler depuis les sources

La reconstruction R31 a utilisé Linux x86_64, Bash, GNU sed, Python 3.13, llvmlite 0.44.0, rustc 1.85.1 avec LLVM 19, les binutils GNU préfixés `m68k-linux-gnu-`, VASM en syntaxe Motorola et Pasmo. Les outils de compilation et le BIOS sont externes. Le dossier `ir68/` contient une sélection des sources de la chaîne et des bibliothèques de cette révision. Aucun accès à un dépôt privé n’est nécessaire.

Depuis la racine du dépôt, rendre les outils accessibles dans PATH. Si VASM porte un autre nom, définir IR68_VASM avec son chemin absolu. Installer les dépendances Python de l’importateur et du compilateur dans un environnement isolé.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r kit/requirements.txt llvmlite==0.44.0
```

Utiliser le code source de `core` correspondant à rustc et le paquet source `compiler_builtins` 0.1.139. Adapter les deux chemins. La première commande est facultative si rust-src est installé sous le sysroot de rustc.

```bash
export CORE_RS=/chemin/rustc-1.85.1/library/core/src/lib.rs
export BUILTINS_RS=/chemin/compiler_builtins-0.1.139/src/lib.rs
bash metadata.sh
bash compiler.sh
```

Le script `metadata.sh` crée les métadonnées m68k dans `build/toolchain/lab/IR68`. Si elles sont déjà disponibles, définir `IR68_KIT` sur la racine qui contient `lab/IR68` et lancer directement `bash compiler.sh`. Le pilote IR68 compile le moteur et génère la routine de présentation des pages vidéo. L’assembleur et l’éditeur de liens produisent le démarrage, le programme 68000 et le pilote Z80. L’outil Rust de construction génère les tables d’angles et de projection.

Les cinq fichiers `start.bin`, `rust.bin`, `mute.bin`, `angles.bin` et `center.bin` sont copiés dans `kit/moteur/`. Le nom historique `mute.bin` désigne le programme son Z80. L’importation suivante ajoute les données de l’épisode et prépare les banques de la cartouche.

```bash
python kit/importer.py /chemin/wolf3dsw.zip --verifier
python kit/importer.py /chemin/wolf3dsw.zip --sortie sortie-r31
python verifier.py sortie-r31/Wolf3D-NeoGeo.neo
```

Choisir une destination neuve. Le rapport JSON détaille les ressources et les réglages. Le vérificateur de publication exige les options par défaut et la révision exacte. Modifier le code ou les options MVS change normalement l’empreinte.
