# Wolf3D-NeoGeo P48 · Importateur local Neo Geo AES et MVS

Cet outil assemble les dix cartes de l'épisode WL1. Le moteur Rust compilé par IR68 et le pilote Z80 sont fournis. Le kit ne contient ni BIOS, ni ROM jouable, ni données du jeu DOS.
 
Pour le salon, choisir **--systeme aes** avec les données WL1. Start ou A ouvre le choix de difficulté. Haut et Bas déplacent le curseur. A ou un nouvel appui sur Start valide, B annule. Les trois vies par crédit sont fixes et le monnayeur est ignoré. Les scores restent en mémoire pendant la session. [Guide AES](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/docs/Salon.md)

Pour une borne, **--systeme mvs** est le choix par défaut. Le libellé MVS est WOLF3D-NEOGEO. Le numéro de cartouche reste 0x0729.

## Reconstruire avec une cartouche existante

Depuis le dossier du kit extrait, utiliser Python 3.11 ou ultérieur et une AES P48, P47, P46 ou P45 pour une AES, ou une MVS P48, P47, P46, P45, P44 ou R32 avec les réglages par défaut pour une MVS. La reconstruction détecte automatiquement le système et le conserve.

    python reconstruire.py /chemin/Wolf3D-NeoGeo.neo copie-P48.neo

Le script assemble le démarrage, le programme 68000 et le pilote Z80 avec les ressources déjà converties, puis vérifie la cartouche entière. Il accepte également la R32 de référence et y ajoute les tables d’intersections. La banque graphique R31 est différente. Pour passer de R31 à P48, réimporter les données WL1 ou partir de la [cartouche P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/tag/p44). Choisir un fichier de destination qui n’existe pas encore.

## Construire

Ouvrir le dossier du kit extrait. Installer Python 64 bits 3.11 à 3.13. Sous Windows, ouvrir PowerShell dans ce dossier.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe importer.py "C:\Jeux\wolf3dsw.zip" --verifier
.\.venv\Scripts\python.exe importer.py "C:\Jeux\wolf3dsw.zip" --sortie MaCartoucheMVS
.\.venv\Scripts\python.exe importer.py "C:\Jeux\wolf3dsw.zip" --systeme aes --sortie MaCartoucheAES
```

Le glisser-déposer du ZIP sur Construire.cmd utilise cet environnement et génère la MVS. Sur Linux ou macOS, employer python3 pour créer l'environnement puis .venv/bin/python pour les commandes suivantes. Le dossier de sortie doit être nouveau. Prévoir 2 Gio de mémoire disponible.

L'importateur accepte une archive ou un dossier contenant les neuf fichiers de l'édition reconnue. Il contrôle les empreintes des fichiers AUDIOHED, AUDIOT, GAMEMAPS, MAPHEAD, VGADICT, VGAGRAPH, VGAHEAD, VSWAP en .WL1 et WOLF3D.EXE. Il extrait la palette du dernier sans exécuter le programme DOS. La conversion utilise uniquement les données fournies localement. Le rapport donne les empreintes, les effectifs et les réglages. Ouvrir Wolf3D-NeoGeo.neo avec un émulateur compatible et son propre BIOS MVS.

## MVS · Régler la difficulté, les vies et le son

Ces réglages se changent **sans recompilation**. Avec le BIOS MVS standard, ouvrir le menu de la borne avant de lancer une partie.

1. **Geolith autonome avec interface Jolly Good** · Appuyer sur **Tab**, ouvrir **Emulator Settings**, choisir **Cartridge System → MVS (Arcade)** et **Setting Mode (DIP) → On**. Enregistrer avec **Save/Restore Settings → Save Settings**, puis relancer la ROM. Dans **RetroArch**, passer par **Menu rapide → Options du cœur**, choisir **System Type → Neo Geo MVS (Arcade)** et activer **Setting Mode**, puis fermer et rouvrir le contenu.
2. **Menu du BIOS** · Choisir **SETTING UP THE SOFT DIP → SLOT1 WOLF3D-NEOGEO**. Utiliser haut et bas pour sélectionner une ligne, **A** pour valider un menu et **A** ou **B** pour changer une valeur.
3. **Retour au jeu** · Appuyer deux fois sur **C** pour revenir au menu principal, remettre **Setting Mode** sur **Off** dans l’émulateur et enregistrer. Revenir au BIOS, choisir **EXIT** avec **A** et relancer à froid si nécessaire. Éviter la restauration automatique d’un ancien état.

| Réglage de la cartouche | Choix | Par défaut |
| --- | --- | --- |
| `VIES/CREDIT` | 2, 3, 4 ou 5 vies par crédit | 3 vies |
| `DIFFICULTE` | TRES FACILE, FACILE, BRING 'EM ON ou DIFFICILE | BRING 'EM ON |
| `SON DEMO` | AVEC ou SANS | AVEC |

La valeur `normale` du kit sélectionne **Bring 'em on!**. Les trois autres options sont `tres-facile`, `facile` et `difficile` (maximum). Une mémoire MVS déjà initialisée peut conserver un ancien indice. Après mise à jour, vérifier le choix dans le BIOS.

Avec **5 VIES**, la partie commence avec 5 vies. Un nouvel appui sur **Start** ou une pièce ajoute 5 vies, jusqu’à 99. La P48 lit ces entrées directement. Le tarif de **CABINET SETTING** ne change donc pas le nombre de vies accordées.

[Guide détaillé des réglages, du Continue et de l’importateur](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/docs/Reglages.md)

### Fixer les valeurs par défaut dans la ROM

Depuis le dossier qui contient `importer.py`, après installation des dépendances, choisir un dossier de sortie neuf. Cet exemple donne **5 vies par crédit**, la difficulté **difficile** et une **présentation silencieuse**.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe importer.py "C:\Jeux\wolf3dsw.zip" --sortie P48-Difficile --vies 5 --difficulte difficile --son-demo sans
```

**Linux ou macOS avec l’environnement Python activé**

```bash
python3 importer.py "/chemin/wolf3dsw.zip" --sortie P48-Difficile --vies 5 --difficulte difficile --son-demo sans
```

| Option | Valeurs acceptées | Valeur si omise |
| --- | --- | --- |
| `--vies` | `2`, `3`, `4`, `5` | `3` |
| `--difficulte` | `tres-facile`, `facile`, `normale`, `difficile` | `normale` |
| `--son-demo` | `avec`, `sans` | `avec` |

Ouvrir `P48-Difficile/Wolf3D-NeoGeo.neo`. La section `defauts_mvs` de `rapport.json` indique les valeurs inscrites dans le fichier. Si le BIOS a déjà enregistré des réglages pour cette cartouche, les modifier dans **SLOT1**. Une ROM personnalisée a une empreinte différente de la R31 distribuée.

## Jouer

- Sur MVS, START ou pièce lance la partie. A permet aussi de commencer à l'accueil. B ouvre l'aide et C le classement.
- Haut et bas pour se déplacer, gauche et droite pour tourner. Maintenir C pour le pas latéral. A attaque, B actionne une porte, un secret ou l'ascenseur, D change d'arme hors tir.
- En partie, START ou pièce ajoute un lot, avec un plafond de 99. Une vie ordinaire repart à l'entrée de l'étage. Au dernier décès, un crédit pendant les dix secondes du Continue reprend sur place avec un lot. Seule la rotation est disponible pendant la remontée. Le portrait signale les cinq secondes de protection.
- A passe au prochain étage après le bilan. Saisir les initiales avec haut, bas et A. Gauche revient à la lettre précédente. La conservation des scores nécessite la sauvegarde de la mémoire MVS dans l'émulateur.

Les armes et les objets utilisent les graphismes importés, adaptés aux palettes et aux tuiles de la machine. Le son est une adaptation YM2610. Les vues sont calculées pendant la partie.

## Boucle de démonstration R22

Après 60 secondes à l’accueil, le moteur charge une partie de démonstration au milieu du deuxième étage pendant 30 secondes. Le tableau des cinq meilleurs scores reste ensuite visible 10 secondes. Sur MVS, INSERT COIN clignote pendant tout le cycle. START, une pièce ou A lance une partie neuve à l’étage 1. Sur AES, PRESS START clignote et Start ou A ouvre le menu de difficulté. Les entrées de la démonstration sont enregistrées, les images et les réactions des ennemis sont calculées par la cartouche. La démo utilise le premier niveau de difficulté et ne modifie pas les records.

La couverture 320 × 200, les polices, le pointeur et la plaque High Scores sont lus localement dans les fichiers DOS. Les palettes sont adaptées aux tuiles Neo Geo. Lors de la saisie des initiales, la lettre active est jaune. Haut et bas la modifient, gauche corrige la précédente, A confirme.

## Borne

Trois parcours en alternance au milieu de l'étage 2. B ouvre l'aide à l'accueil et pendant la démonstration. Sur le classement, B ramène au titre. L'aide reste affichée trente secondes au maximum. Start ou pièce interrompt chaque écran public et démarre une partie. L'option MVS SON DEMO ou le paramètre de construction --son-demo sans coupe la présentation. Le son revient en partie.

## Préparation WL6

La commande python importer.py MonDossier --inspecter-wl6 --episode 2 examine les deux fichiers de cartes de l'édition complète fournis localement. Omettre --episode pour les six épisodes. Ce diagnostic recense notamment les murs et acteurs inconnus et la capacité de la table des ennemis. Il ne valide ni le contenu graphique ni les scripts de fin des épisodes commerciaux. Seul WL1 produit une cartouche.

## Nouveautés R22

Les pistes d’origine de la démo fournie sont converties localement en événements YM2610. Les quatre voies FM sont prioritaires, les trois voies PSG prennent le complément. Le pilote Z80 réserve six voies ADPCM-A aux effets. Les commandes et les options de la R21 restent valables. La ROM M1 occupe désormais 256 Kio. Les 64 Mio de la banque graphique C sont préservés.

L’écran final récapitule la campagne et anime les huit poses de victoire de la démo. A permet de passer directement au classement ou à la saisie des initiales. Le diagnostic WL6 détaille les familles d’acteurs et les destinations des sorties. Une sortie secrète indiquée correspond à l’étage prévu par les règles de progression, sans certifier que le passage est accessible. La construction jouable prend en charge les données WL1 validées.

## Musique R23

Le convertisseur contrôle les noms des onze pistes WL1 puis produit quinze affectations. L’accueil utilise NAZI_NOR, l’aide WONDERIN, le classement ROSTER, les bilans ENDLEVEL et la victoire URAHERO. La liste par commande figure dans le rapport de construction. Les fichiers musicaux proviennent exclusivement du jeu fourni localement. Le Z80 pilote les quatre canaux FM, dont une paire de voix indépendantes sur le canal spécial, et les voix PSG d’appoint. Les pistes sont adaptées aux instruments du YM2610.

## Timbres et percussions R24

Pour une installation R23 existante, réinstaller les dépendances du kit P48. PyOPL 2.0 sert uniquement à la construction. Le convertisseur reconnaît l’instrument de percussion dans les événements fournis, synthétise ses frappes isolées et les encode en ADPCM-B dans l’espace libre de V1. La cartouche les déclenche au tempo du Z80 avec leur dynamique d’origine. Les six canaux ADPCM-A restent disponibles pour les effets. Le rapport ym2610 indique les nombres de frappes et de variantes par piste.

## R27 · Contact et gros plans

La projection du mur conserve les phases horizontales des textures proches. Le déplacement vers le sud teste la bonne face de la case. Les commandes et les données de sauvegarde restent celles de la R26. Refaire une importation dans un nouveau dossier pour obtenir le moteur et les graphismes corrigés ensemble.
