// =====================================================================
//  DigiWake - Boitier de reveil (ECE ING1)
//  Inspire du bac fourni (74x74x15 mm, parois 2 mm, 4 alveoles de 32,5 mm
//  separees par des cloisons de 2 mm) : on reprend les parois de 2 mm,
//  le style tres net et la grille 2x2 devient 4 fenetres carrees pour
//  les 4 matrices 8x8 (1088AS) du module MAX7219.
//
//  Pieces :
//    PART = "coque"    : facade + dessus + cotes (imprimer FACADE SUR LE PLATEAU)
//    PART = "socle"    : fond + dos en L (imprimer fond sur le plateau)
//    PART = "boutons"  : poussoirs des boutons
//    PART = "assemblage" : vue d'ensemble avec les modules (apercu seulement)
//    PART = "eclate"     : vue eclatee (apercu seulement)
//
//  Reperes : X = largeur (centre a 0), Y = profondeur (0 = face avant),
//            Z = hauteur (0 = dessous du boitier). Unites : mm.
//
//  !! Mesurer ses modules et ajuster les parametres marques (MESURER). !!
// =====================================================================

PART = "assemblage";
$fn = 48;

// ---------------- Boitier ----------------
t     = 2;      // epaisseur de paroi (comme le modele de reference)
W     = 156;    // largeur exterieure
D     = 90;     // profondeur exterieure
H     = 92;     // hauteur exterieure
clr   = 0.3;    // jeu general d'ajustement
Wi    = W - 2*t;          // 152
zTop  = H - t;            // dessous du dessus = 90
railH = 1.5;              // glissieres qui portent le socle
floorT = 2;
zFloor = railH + floorT;  // dessus du fond = 3.5
post  = 8;                // colonnes de vissage (4 coins)
screwPilot = 2.6;         // trou pilote pour vis M3 autotaraudeuse
screwClear = 3.4;

// ---------------- Matrice 4 x 8x8 MAX7219 (FC-16) ----------------
matW = 128;  matH = 32;           // MESURER (128 x 32 standard)
matZ0 = 52;                       // bas de la matrice
matStack = 11;                    // MESURER : face des LED -> dos du PCB
matWin = 30.8;                    // fenetre par bloc 8x8 (cloisons de 1,2 mm)

// ---------------- OLED 0.96" SSD1306 I2C ----------------
oledW = 27.3; oledH = 27.8;       // MESURER (PCB)
oledX = -35;  oledZ = 36;         // centre du PCB
oledStand = 3;                    // recul du PCB (laisse passer le support des broches)
oledWinW = 24; oledWinH = 13;     // fenetre ecran
oledWinDz = -1;                   // decalage vertical de la zone active / centre PCB (MESURER)

// ---------------- HC-SR04 ----------------
hcW = 45; hcH = 20;               // PCB
hcX = 30;  hcZ = 36;              // centre
hcPitch = 26;                     // entraxe des capsules
hcHole = 16.6;                    // capsules d16
hcCan = 12;                       // hauteur des capsules (MESURER)
hcStand = hcCan - t;              // capsules affleurantes en facade

// ---------------- Buzzer passif (d12 mm) ----------------
buzD = 12.3;  buzY = 50; buzZ = 40;  // sur le flanc gauche

// ---------------- Boutons (dessus) ----------------
btnX = [35, 55];                  // ajouter une valeur pour un 3e bouton (arret ET6.3)
btnY = 62;
btnHole = 7;
swS = 12;                         // bouton tactile 12x12 (mettre 6 pour un 6x6)
swH = 7.3;                        // hauteur totale avec le poussoir (MESURER)
flange = 1.5;  btnOut = 3;        // collerette / depassement au-dessus

// ---------------- NeuroBoard-S3 ----------------
nbW = 70; nbD = 55;               // MESURER : dimensions de la carte (X, Y)
nbX = 30;                         // centre X
nbY = D - t - 1.5 - nbD/2;        // carte poussee contre le dos
nbPad = 4;                        // hauteur sous la carte (soudures)
pcbT = 1.6;
usbDx = 0;                        // position X de l'USB par rapport au centre de la carte
usbW = 13; usbH = 8;              // decoupe USB

// ---------------- RTC DS1302 ----------------
rtcW = 23; rtcD = 44;             // MESURER (module bleu standard)
rtcX = -55; rtcY = 55;
rtcPad = 2;

// =====================================================================
//  Outils
// =====================================================================
module box(x0,x1,y0,y1,z0,z1) translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);

// Clip a encliqueter. Bras parallele au plan YZ (imprimable sans support),
// le crochet retient le dos du PCB. e = bord du PCB (cote +X),
// yb = position Y du dos du PCB, z0/z1 = etendue en Z.
module clip_r(e, yb, z0, z1) {
    g = clr; a = 1.6; ov = 1.0;
    translate([0,0,z0]) linear_extrude(z1-z0)
        polygon([[e+g, t-0.01], [e+g+a, t-0.01], [e+g+a, yb+2.4],
                 [e+g, yb+2.4], [e-ov, yb+0.25], [e-ov, yb], [e+g, yb]]);
}
module clip_pair(cx, halfw, yb, z0, z1) {
    translate([cx,0,0]) { clip_r(halfw, yb, z0, z1); mirror([1,0,0]) clip_r(halfw, yb, z0, z1); }
}

// Berceau a 4 coins (cartes sans trous connus) avec petits ergots.
module cradle(cx, cy, w, d, pad) {
    for (sx=[-1,1], sy=[-1,1]) translate([cx+sx*w/2, cy+sy*d/2, zFloor]) {
        // patin sous le coin
        box(min(0,-sx*5), max(0,-sx*5), min(0,-sy*5), max(0,-sy*5), 0, pad);
        // equerre
        hw = pad + pcbT + 1.8;
        box(min(sx*clr, sx*(clr+1.6)), max(sx*clr, sx*(clr+1.6)), min(-sy*6, sy*(clr+1.6)), max(-sy*6, sy*(clr+1.6)), 0, hw);
        box(min(-sx*6, sx*(clr+1.6)), max(-sx*6, sx*(clr+1.6)), min(sy*clr, sy*(clr+1.6)), max(sy*clr, sy*(clr+1.6)), 0, hw);
        // ergots qui retiennent le PCB
        translate([0,0,pad+pcbT+0.2]) {
            box(min(sx*clr, sx*(clr-0.5)), max(sx*clr, sx*(clr-0.5)), min(-sy*5, 0), max(-sy*5, 0), 0, 0.8);
            box(min(-sx*5, 0), max(-sx*5, 0), min(sy*clr, sy*(clr-0.5)), max(sy*clr, sy*(clr-0.5)), 0, 0.8);
        }
    }
}

// =====================================================================
//  COQUE : facade + dessus + cotes
// =====================================================================
module coque() {
    difference() {
        union() {
            difference() {
                box(-W/2, W/2, 0, D, 0, H);
                box(-Wi/2, Wi/2, t, D+1, -1, zTop);
            }
            // colonnes de vissage aux 4 coins (toute la profondeur)
            for (sx=[-1,1]) {
                box(sx>0?Wi/2-post:-Wi/2, sx>0?Wi/2:-Wi/2+post, t, D-t, zTop-post, zTop);
                box(sx>0?Wi/2-post:-Wi/2, sx>0?Wi/2:-Wi/2+post, t, D-t, zFloor+0.4, zFloor+0.4+post);
            }
            // glissieres du socle
            for (sx=[-1,1]) box(sx>0?Wi/2-2:-Wi/2, sx>0?Wi/2:-Wi/2+2, t, D-t, 0, railH);
            box(-Wi/2, Wi/2, t, t+2, 0, railH);

            matrice_supports();
            oled_supports();
            hc_supports();
            buzzer_support();
            boutons_supports();
        }
        // trous pilotes des colonnes
        for (sx=[-1,1], z=[zTop-post/2, zFloor+0.4+post/2])
            translate([sx*(Wi/2-post/2), D-t-14, z]) rotate([-90,0,0]) cylinder(d=screwPilot, h=20);

        // fenetres de la matrice : 4 carres comme les 4 alveoles du modele
        for (k=[0:3]) {
            cx = -matW/2 + 16 + 32*k;
            translate([cx, 0, matZ0+matH/2]) fenetre(matWin, matWin, 0.8);
        }
        // fenetre OLED
        translate([oledX, 0, oledZ+oledWinDz]) fenetre(oledWinW, oledWinH, 1.2);
        // capsules HC-SR04
        for (s=[-1,1]) translate([hcX+s*hcPitch/2, -1, hcZ]) rotate([-90,0,0]) cylinder(d=hcHole, h=t+2);
        // grille du buzzer (flanc gauche)
        for (i=[-2:2], j=[-2:2]) {
            yy = buzY + i*3.2 + (j%2==0?0:1.6); zz = buzZ + j*2.8;
            if ((yy-buzY)*(yy-buzY)+(zz-buzZ)*(zz-buzZ) < 5.6*5.6)
                translate([-W/2-1, yy, zz]) rotate([0,90,0]) cylinder(d=1.8, h=t+2, $fn=16);
        }
        // trous des boutons
        for (x=btnX) translate([x, btnY, zTop-1]) cylinder(d=btnHole, h=t+2);
        // gravure discrete sur le dessus
        translate([-40, 45, H-0.6]) linear_extrude(1)
            text("DigiWake", size=7, font="DejaVu Sans:style=Bold", halign="center", valign="center");
    }
}

// fenetre avec chanfrein vers l'exterieur
module fenetre(w, h, ch) {
    hull() {
        translate([-w/2, -1, -h/2]) cube([w, 0.01, h]);
        translate([-w/2, t+1, -h/2]) cube([w, 0.01, h]);
    }
    hull() {
        translate([-w/2-ch, -0.01, -h/2-ch]) cube([w+2*ch, 0.01, h+2*ch]);
        translate([-w/2, ch, -h/2]) cube([w, 0.01, h]);
    }
}

module matrice_supports() {
    yb = t + matStack;
    // clips en haut et en bas de chaque extremite (le milieu reste libre pour les connecteurs)
    clip_pair(0, matW/2, yb, matZ0+1, matZ0+9);
    clip_pair(0, matW/2, yb, matZ0+matH-9, matZ0+matH-1);
    // butees haute et basse
    for (sx=[-1,1]) {
        box(sx*34-8, sx*34+8, t, yb-0.5, matZ0-clr-1.5, matZ0-clr);
        box(sx*34-8, sx*34+8, t, yb-0.5, matZ0+matH+clr, matZ0+matH+clr+1.5);
    }
}

module oled_supports() {
    yf = t + oledStand; yb = yf + pcbT;
    // 4 entretoises d'angle (zones des trous de fixation, hors verre)
    for (sx=[-1,1], sz=[-1,1])
        translate([oledX+sx*(oledW/2-2), 0, oledZ+sz*(oledH/2-2)])
            box(-2, 2, t-0.01, yf, -2, 2);
    clip_pair(oledX, oledW/2, yb, oledZ-4, oledZ+4);
    // butee basse
    box(oledX-8, oledX+8, t, yb, oledZ-oledH/2-clr-1.5, oledZ-oledH/2-clr);
}

module hc_supports() {
    yf = t + hcStand; yb = yf + pcbT;
    for (sx=[-1,1]) translate([hcX,0,0]) {
        // nervures d'appui aux extremites du PCB (hors zone des clips)
        for (zr=[[hcZ-hcH/2, hcZ-5], [hcZ+5, hcZ+hcH/2]])
            box(sx>0?hcW/2-0.8:-hcW/2-1.6, sx>0?hcW/2+1.6:-hcW/2+0.8, t-0.01, yf, zr[0], zr[1]);
        // butee basse (de part et d'autre des broches)
        box(sx>0?14:-22, sx>0?22:-14, t, yb, hcZ-hcH/2-clr-1.5, hcZ-hcH/2-clr);
    }
    clip_pair(hcX, hcW/2, yb, hcZ-4, hcZ+4);
}

module buzzer_support() {
    translate([-Wi/2-0.01, buzY, buzZ]) rotate([0,90,0]) difference() {
        cylinder(d=buzD+3.2, h=6);
        translate([0,0,-1]) cylinder(d=buzD, h=8);
    }
}

module boutons_supports() {
    zsw = zTop - flange - 0.2 - swH;   // dessous du bouton tactile
    for (x=btnX) translate([x, btnY, 0]) {
        // 2 joues paralleles au plan YZ
        for (sx=[-1,1]) box(sx>0?swS/2+clr:-swS/2-clr-1.6, sx>0?swS/2+clr+1.6:-swS/2-clr, -swS/2-1, swS/2+1, zsw-1.5, zTop+0.01);
        // 2 barrettes sous le corps du bouton (les pattes passent entre)
        for (sy=[-1,1]) box(-swS/2-clr-0.01, swS/2+clr+0.01, sy>0?swS/2-2:-swS/2, sy>0?swS/2:-swS/2+2, zsw-1.5, zsw);
    }
}

// =====================================================================
//  SOCLE : fond + dos (en L)
// =====================================================================
module socle() {
    x0 = -Wi/2 + clr; x1 = Wi/2 - clr;
    difference() {
        union() {
            box(x0, x1, t+clr, D-t, railH, zFloor);     // fond
            box(x0, x1, D-t, D, railH, zTop-clr);        // dos
            cradle(nbX, nbY, nbW, nbD, nbPad);
            cradle(rtcX, rtcY, rtcW, rtcD, rtcPad);
        }
        // vis M3 dans les 4 colonnes
        for (sx=[-1,1], z=[zTop-post/2, zFloor+0.4+post/2])
            translate([sx*(Wi/2-post/2), D-t-1, z]) rotate([-90,0,0]) cylinder(d=screwClear, h=t+2);
        // USB de la NeuroBoard
        translate([nbX+usbDx, D, zFloor+nbPad+pcbT+1.6])
            rotate([90,0,0]) linear_extrude(t+2, center=true) offset(r=1.5) square([usbW-3, usbH-3], center=true);
        // aeration
        for (i=[0:5]) box(-62+i*6, -60+i*6, D-t-1, D+1, 40, 62);
        for (i=[0:5]) box(-62+i*6, -60+i*6, t+12, t+36, railH-1, zFloor+1);
        // gravure
        translate([30, D-0.6, 55]) rotate([90,0,180]) linear_extrude(1)
            text("DigiWake", size=8, font="DejaVu Sans:style=Bold", halign="center", valign="center");
        translate([30, D-0.6, 45]) rotate([90,0,180]) linear_extrude(1)
            text("ECE ING1", size=5, font="DejaVu Sans", halign="center", valign="center");
    }
}

// =====================================================================
//  POUSSOIRS
// =====================================================================
module poussoir() {
    cylinder(d=btnHole+3, h=flange);
    cylinder(d=btnHole-0.6, h=flange+t+btnOut-0.6);
    translate([0,0,flange+t+btnOut-0.6]) cylinder(d1=btnHole-0.6, d2=btnHole-1.8, h=0.6);
}
module poussoirs() { for (i=[0:len(btnX)-1]) translate([i*14,0,0]) poussoir(); }

// =====================================================================
//  Modules factices (pour les apercus uniquement)
// =====================================================================
module modules() {
    // matrice
    color("#202020") box(-matW/2, matW/2, t, t+matStack-pcbT, matZ0, matZ0+matH);
    color("#1f6f3a") box(-matW/2, matW/2, t+matStack-pcbT, t+matStack, matZ0, matZ0+matH);
    color("red") for (i=[0:31], j=[0:7]) translate([-matW/2+2+4*i, t-0.05, matZ0+2+4*j]) rotate([-90,0,0]) cylinder(d=2.6, h=0.2, $fn=8);
    // OLED
    color("#1d4f9e") box(oledX-oledW/2, oledX+oledW/2, t+oledStand, t+oledStand+pcbT, oledZ-oledH/2, oledZ+oledH/2);
    color("#111") box(oledX-13, oledX+13, t+oledStand-1.5, t+oledStand, oledZ-9+oledWinDz, oledZ+9+oledWinDz);
    // HC-SR04
    color("#1d4f9e") box(hcX-hcW/2, hcX+hcW/2, t+hcStand, t+hcStand+pcbT, hcZ-hcH/2, hcZ+hcH/2);
    color("silver") for (s=[-1,1]) translate([hcX+s*hcPitch/2, t+hcStand, hcZ]) rotate([90,0,0]) cylinder(d=16, h=hcCan);
    // buzzer
    color("#111") translate([-Wi/2+0.5, buzY, buzZ]) rotate([0,90,0]) cylinder(d=12, h=8.5);
    // boutons
    for (x=btnX) {
        color("#333") translate([x-swS/2, btnY-swS/2, zTop-flange-0.2-swH]) cube([swS, swS, 3.6]);
        color("#c33") translate([x, btnY, zTop-flange-0.2-swH]) cylinder(d=3.5, h=swH);
        color("#eee") translate([x, btnY, zTop-flange]) poussoir();
    }
    // NeuroBoard
    color("#2a7a2a") box(nbX-nbW/2, nbX+nbW/2, nbY-nbD/2, nbY+nbD/2, zFloor+nbPad, zFloor+nbPad+pcbT);
    color("#555") box(nbX-12, nbX+12, nbY-10, nbY+10, zFloor+nbPad+pcbT, zFloor+nbPad+pcbT+3);
    color("silver") box(nbX+usbDx-4.5, nbX+usbDx+4.5, D-t-8, D-t-0.5, zFloor+nbPad+pcbT, zFloor+nbPad+pcbT+3.2);
    // RTC
    color("#1d4f9e") box(rtcX-rtcW/2, rtcX+rtcW/2, rtcY-rtcD/2, rtcY+rtcD/2, zFloor+rtcPad, zFloor+rtcPad+pcbT);
    color("silver") translate([rtcX, rtcY+6, zFloor+rtcPad+pcbT]) cylinder(d=20, h=3.2);
}

// =====================================================================
//  Selection
// =====================================================================
if (PART == "coque")           rotate([90,0,0]) mirror([0,0,0]) coque();   // facade sur le plateau
else if (PART == "coque_brut") coque();
else if (PART == "interieur") { color("#e8e4da") coque(); modules(); }
else if (PART == "socle")      translate([0,0,-railH]) socle();
else if (PART == "boutons")    poussoirs();
else if (PART == "eclate") {
    color("#e8e4da") coque();
    color("#cfc8b8") translate([0, 60, -25]) socle();
    modules();
}
else if (PART == "coupe") {
    difference() { union(){ color("#e8e4da") coque(); color("#cfc8b8") socle(); } box(-100, 100, -1, 200, -1, 36); }
    modules();
}
else {
    color("#e8e4da") coque();
    color("#cfc8b8") socle();
    modules();
}
