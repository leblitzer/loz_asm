# Attaque à quatre épées
Base : leblitzer/loz_asm, commit 8004b873c627c2a39d489413716f23aab5be7106.
À appliquer à la branche originale, pas à l'ancienne branche Enhanced.

A : attaque simultanée dans les quatre directions. L'inventaire, les dégâts
des trois niveaux d'épée, les restrictions de maniement, la durée de
l'attaque, les parades, les repoussements et le projectile à pleine vie
utilisent les règles d'origine. Le projectile reste unique, dans la direction
de Link. Aucun emplacement n'est retiré aux autres armes.
Le boomerang conserve sa logique d'origine : seuls ses trois sprites de
rotation sont redessinés ; le sprite d'étincelle est inchangé.

## Sources
- Z_01.asm : UpdateFourWaySword, CheckMonsterSwordCollision et contexte.
- Z_07.asm : séparation du positionnement, du dessin et du tir.
- Variables.inc et Z.cfg : symboles et espace de travail partagé.
- Z_01.asm et Z_02.asm : données de sprites (le graphisme modifié d'épée
  fourni précédemment, et le nouveau boomerang).
- Aucun segment OVERWRITE, aucun post-traitement de la ROM.

## Compilation
Installer ca65 et ld65 (cc65) et Python 3, puis :
    python3 build_four_swords.py "/chemin/vers/ma-rom-originale.nes"

Sortie : bin/Z-four-swords.nes.
Lors des compilations suivantes, les ressources peuvent être réutilisées :
    python3 build_four_swords.py --no-extract

Avec py65 installé, tests CPU optionnels :
    python3 tests/test_four_swords.py

Ces tests vérifient les quatre directions, la restauration de la direction
de Link, le nombre de sprites, les dégâts et le repoussement sur quatre
axes, le non-cumul des dégâts par appel et les états de l'animation.
Ils ne remplacent pas un test complet en jeu dans un émulateur NES.
