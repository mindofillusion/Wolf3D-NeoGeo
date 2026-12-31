# P49 · Vérification de la première règle CCR

**Décision — conserver la substitution de [bool68.py](../src/bool68.py).** Les six couples AES/MVS compilés ne rencontrent jamais le motif. Deux jeux de bibliothèques plus récents s’arrêtent avant l’adaptateur. Leur résultat reste inconnu. Le code de production ne change pas. Supprimer une substitution inactive simplifierait le script de construction sans réduire la taille des ROM ni économiser de cycles 68000 sur les profils observés.

## Périmètre

Point de départ du jeu [p49](https://github.com/mindofillusion/Wolf3D-NeoGeo/tree/dc4b56f9ed18b9aed8f0f57631c1f8fe1eda1d01). Le [profil publié](Compilation.md) est le seul profil figé pour reproduire les deux livraisons. Le script compiler.sh prévoit aussi la copie embarquée quand IR68_ROOT est absent. Les autres lignes explorent la compatibilité avec les versions de travail. Aucune modification des listes d’objets autorisés.

| Bibliothèques et compilateur | MVS A/B | AES A/B | Comparaison à la P49 livrée |
| --- | --- | --- | --- |
| Référence publique b175c3a, profil publié | 0 / 0 | 0 / 0 | Identique |
| Copie embarquée dans p49 | 0 / 0 | 0 / 0 | Programme différent dès A |
| Compilateur atelier adbbe9e et bibliothèques b175c3a | 0 / 0 | 0 / 0 | Identique |
| Atelier adbbe9e complet | Non atteint | Non atteint | Refus avant normalize |
| IR68 public 51491c8 complet | Non atteint | Non atteint | Refus avant normalize |

Chaque nombre compte les sites sur l’entrée exacte de la première substitution. A applique le correctif historique. Dans la copie B, un contrôle bloquant du même motif remplace uniquement cette substitution. Les versions A et B conservent le traitement des registres d’adresse, les correctifs Scc, la réparation des emplacements de pile et les protections du profil sélectionné. Les options de compilation sont inchangées entre les deux variantes. Le contrôle VRAM de fin de compilation a été déporté sur le banc.

### Pourquoi les bibliothèques récentes s’arrêtent

Avec IR68_ROOT, le script construit les bibliothèques puis appelle guard_rlib68.py. Le premier refus concerne l’objet de libir68_2d.rlib. Le relevé indépendant sur SER5 confirme que les objets 2D et 3D récents sont tous deux absents des listes admises, sur les deux cibles et les deux variantes. Leurs empreintes figurent dans [le relevé détaillé](mesures/p49/ccr.json). L’essai mixte reprend le compilateur de l’atelier avec les bibliothèques figées pour isoler le changement de compilateur. Il ne valide pas les bibliothèques récentes.

Il faudra qualifier séparément ces objets avant de réexaminer la suppression. Le traitement des copies après AND.W, ADD.W ou NEG.W ne prouve pas la préservation des indicateurs à cette jonction. Sur le chemin qui exécute MOVE.L entre le premier branchement et la cible commune, les indicateurs peuvent changer avant le branchement signé. Un site actif exige l’examen des deux chemins.

## Observations

Le script copie src dans build/p45.* puis utilise son adapter.py. Le module réellement importé est le bool68.py voisin dans ce même répertoire. Chaque construction terminée a fourni une invocation. L’observation intervient après la transformation des registres d’adresse et juste avant normalize, en amont de spill68.repair. Aucun site réel à détailler. Les valeurs 0x57C46 et 0x57E88 signalées dans l’audit précédent sont hors de la zone de code étudiée. La recherche ne balaie pas les palettes de P1.

Pour chacun des six couples, comparaison octet par octet de l’assembleur final, de game.o, de game.elf, de la section exécutable .text, des cinq composants du kit et de la ROM. Les entrées capturées sont identiques au sein de chaque paire. Les audits VRAM portent sur 688 sites du programme et deux du démarrage, sans alerte. Les ROM publiées et embarquées ont été assemblées avec l’importateur WL1. Les ROM mixtes ont été réassemblées sur le banc à partir de la P49, après contrôle de l’identité des tables et du pilote. La banque C de 64 Mio est identique sur toutes les ROM achevées.

Le moteur embarqué produit une section .text plus courte de 24 octets sur chaque système indépendamment de la règle. Entre le profil publié et le profil embarqué, les écarts de cartouche se limitent aux 64 premiers Kio du programme. Le profil embarqué ne sert donc pas de référence de publication.

| Système | SHA-256 de la ROM A et B, profil publié et mixte |
| --- | --- |
| AES | 16b01d19eb9fc7a48c4d78b81229179210224defc545800ce02a752b1cd05b52 |
| MVS | a52cff43db5d92aad97e8efae9585ae66425b4060f1ef98e90e221413ab7c6e7 |

## Rejeux sur SER5

Tous les essais et comparaisons ont eu lieu sous le verrou commun, dans le répertoire local du banc ser5-infra sur /dev/sdb1. L’invité KVM expose un disque virtuel QEMU. Le type du support physique ne peut pas être vérifié depuis cet invité. Le PC a servi à la préparation des sources, à la compilation et aux transferts.

Chaque variante démarre dans un processus Geolith neuf avec le BIOS correspondant. Les relevés couvrent 6 200 balayages par couple, soit **37 200 comparaisons d’images et autant de comparaisons de RAM**. Aucun écart A/B pour les pixels 320 × 224 et les 65 536 octets de RAM principale. Les empreintes image et RAM sont calculées séparément à chaque balayage. Le fichier JSON donne également le SHA-256 de chaque suite d’empreintes. Les contrôles ne couvrent pas les registres internes de tous les composants ni le son.

| Scène | Balayages par couple | Couverture observée |
| --- | ---: | --- |
| Rotation dans les deux sens | 720 | 64 orientations |
| Ennemi à une case | 240 | 71 balayages avec un ennemi vivant à moins de 1,5 case |
| Groupe de 32 ennemis | 240 | Plusieurs adversaires dans l’axe, mouvement et tir |
| Manette pad44.bin, difficulté minimale | 5 000 | Étages 1 et 10, dont 1 165 balayages avec une porte en mouvement |

Les scènes de proximité et de groupe sont contrôlées par injection en mémoire. La séquence manette est un extrait, pas une campagne complète. En complément, la sonde de surcharge P49 MVS en difficulté maximale, graine 1, confirme 95 groupes entièrement occultés sur 85 des 142 images observées. Les 240 CRC et les relevés des deux variantes concordent. Les résultats restent propres aux scénarios rejoués.

## Observer une future compilation

Le nouvel [outil de diagnostic](../tests/audit_ccr.py) fonctionne sur une copie de travail isolée. Depuis sa racine, avant de compiler, enregistrer l’adaptateur instrumenté dans un fichier distinct puis le copier dans la copie jetable du projet.

    python3 tests/audit_ccr.py preparer src/adapter.py > build-adapter.py
    cp build-adapter.py src/adapter.py

Compiler selon le [guide](Compilation.md). Transférer sur le banc les répertoires de compilation contenant au minimum bool68.py et normalisations, ainsi que les tests et les sources d’origine. Sous verrou, lancer les commandes suivantes en adaptant les chemins.

    python3 tests/test_audit_ccr.py
    python3 tests/audit_ccr.py lire build/p45.XXXXXXXX

Le code de sortie 0 indique une capture exploitable sans site. Le code 2 avec rapport JSON signale au moins une occurrence, avec fonction, ligne et extrait. Un échec de lecture, un module inattendu ou une règle non reconnue doit être traité comme un audit incomplet. Les captures contiennent l’assembleur brut et doivent rester hors du dépôt.

Les tests couvrent les huit combinaisons BEQ/BNE et BLT/BGE/BGT/BLE, des contre-exemples, une capture vide, un module inattendu et une règle modifiée. L’adaptateur produit par cet outil a été comparé sur SER5 aux douze adaptateurs instrumentés utilisés.

