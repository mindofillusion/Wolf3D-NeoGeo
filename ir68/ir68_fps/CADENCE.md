# Présentation sur deux pages et mesure des écarts

La politique de cadence est pure et sans allocation. Le profil de Wolf3D utilise un signal à 264 lignes et 64 rayons. Les seuils de lignes dépendent de la charge du moteur. Il faut les mesurer à nouveau sur un autre rendu.

1. Lire le compteur de balayages et les axes. Une bascule annulée au début du pas donne la priorité à la page principale suivante.
2. Préparer la page principale et enregistrer la ligne de fin de calcul. Au premier retour vertical, appeler schedule si cette page attend encore. WAIT conserve la page jusqu'au terme du pas, NOW la présente immédiatement et IRQ confie la bascule au retour vertical prévu.
3. En cas de chevauchement, seules les données RAM peuvent être préparées avant release_tick. L'interruption présente une page complète et rend la seconde disponible. Ne toucher à la VRAM de cette dernière qu'après confirmation de la bascule.
4. Si les axes ont changé, écarter la vue intermédiaire. Une seconde tentative n'est permise que si le temps restant le permet. La simulation, les collisions et les actions gardent leur calendrier.

Dans le profil testé, les mots 139 et 140 commencent aux adresses 0x100326 et 0x100328. Le mot 127 reste le témoin de bascule entre le programme et l’interruption. La comparaison de temps repose sur la soustraction du compteur modulo 65 536.

## Mesure sur hôte

Utiliser une instance Intervals par signal et appeler observe à chaque intervalle, même sans changement. Appeler interrupt sur une coupure. La première observation positive après une coupure sert d'origine. Les intervalles ouverts aux extrémités sont exclus. Un second compteur Window mesure le nombre de changements sur 59 intervalles glissants. Le programme Controles/intervalles.rs illustre la séparation des changements de page et des changements de pixels.

Les tests du module contrôlent les 264 valeurs de ligne et les deux durées de pas. Les tests de mesure couvrent les interruptions, les fenêtres glissantes et la comparaison exacte à 30 images/s. Le profil de compilation externe garde ses bibliothèques verrouillées. Le fichier cadence.rs est alors inclus depuis le kit par compiler.sh.
