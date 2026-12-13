# Boîtier DigiWake (impression 3D)

Boîtier de réveil inspiré du bac fourni (`Incredible_Jofo-Tumelo.stl` : bac de 74 × 74 × 15 mm, parois de 2 mm, 4 alvéoles de 32,5 mm séparées par des cloisons de 2 mm). On reprend les parois de 2 mm et le style net, et la grille 2 × 2 devient les **4 fenêtres carrées** de la matrice (une par bloc 8 × 8 1088AS).

Dimensions extérieures : **156 × 90 × 92 mm** (L × P × H).

## Fichiers

| Fichier | Rôle |
|---|---|
| `digiwake_boitier.scad` | Source OpenSCAD paramétrique (toutes les cotes en haut du fichier) |
| `stl/digiwake_coque.stl` | Façade + dessus + côtés, **déjà orientée façade sur le plateau** |
| `stl/digiwake_socle.stl` | Fond + dos en L, fond sur le plateau |
| `stl/digiwake_boutons.stl` | 2 poussoirs de boutons (collerette sur le plateau) |
| `apercus/*.png` | Rendus (façade, intérieur, vue éclatée, orientation d'impression) |

## Où va chaque module

| Module | Emplacement | Fixation |
|---|---|---|
| Matrice 4 × MAX7219 (FC-16) | Façade, en haut, 4 fenêtres 30,8 mm | 4 clips à encliqueter + butées haute/basse ; le milieu des côtés reste libre pour les connecteurs |
| OLED SSD1306 0,96" | Façade, en bas à gauche, fenêtre 24 × 13 | 4 entretoises d'angle de 3 mm (laissent passer le support des broches) + 2 clips |
| HC-SR04 | Façade, en bas à droite, 2 trous Ø16,6 | Capsules affleurantes, nervures d'appui + 2 clips ; broches vers le bas. La main passe **devant** le réveil (ET6.1) |
| Buzzer passif Ø12 | Flanc gauche, grille de trous | Bague Ø12,3 (serrage ou point de colle chaude) |
| Boutons (BTN1, BTN2) | Dessus, à droite | Berceau pour bouton tactile 12 × 12 + poussoir imprimé |
| NeuroBoard-S3 | Fond, contre le dos, USB vers l'arrière | Berceau 4 coins avec ergots + découpe USB dans le dos |
| RTC DS1302 | Fond, à gauche | Berceau 4 coins avec ergots |

## Impression

- PLA, buse 0,4, couches 0,2 mm, 3 périmètres, remplissage 15–20 %.
- **Coque** : façade sur le plateau (le STL est déjà orienté). La façade sort lisse et les fenêtres propres. Activer des supports « touchant le plateau » ou arborescents pour les petits porte-à-faux (butées, barrettes des boutons). Environ 156 × 92 mm au sol, 90 mm de haut : tient sur un plateau de 220 mm.
- **Socle** : tel quel, sans support.
- **Poussoirs** : tels quels.

## Montage

1. Clipser la matrice, l'OLED et le HC-SR04 par l'arrière de la coque (le dos est ouvert).
2. Glisser le buzzer dans sa bague, les boutons 12 × 12 dans leurs berceaux (par l'arrière), après avoir posé les poussoirs dans les trous du dessus.
3. Poser la NeuroBoard et le RTC dans leurs berceaux sur le socle, câbler.
4. Glisser le socle par l'arrière sur les glissières, puis 4 vis **M3 × 10** (autotaraudeuses) dans les colonnes d'angle.

## À mesurer avant d'imprimer

Je n'ai pas trouvé les dimensions de la NeuroBoard-S3 (carte ECE), donc elles sont **supposées**. Mesurer au pied à coulisse et corriger en haut du `.scad` :

- `nbW`, `nbD` (taille de la NeuroBoard, défaut 70 × 55) et `usbDx` (position de l'USB).
- `matStack` : de la face des LED au dos du PCB de la matrice (défaut 11 mm). C'est la cote qui règle les clips.
- `rtcW`, `rtcD` (module RTC, défaut 23 × 44), `hcCan` (hauteur des capsules, défaut 12), `swH` (hauteur du bouton tactile, défaut 7,3).
- Pour ajouter un 3e bouton (arrêt définitif, ET6.3) : `btnX = [15, 35, 55];` puis exporter `boutons` à nouveau.

Puis dans OpenSCAD : choisir `PART = "coque"` (ou `"socle"`, `"boutons"`), F6, puis Fichier > Exporter en STL.
En ligne de commande : `openscad -o coque.stl -D 'PART="coque"' digiwake_boitier.scad`.
