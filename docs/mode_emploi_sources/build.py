import sys
sys.path.insert(0, '/home/user/notice')
from sim import *

# ---------------------------------------------------------------- illustrations

def mat(legende, taille=150, surligne=None, **k):
    return svg_matrice(matrice(**k), taille=taille, legende=legende, surligne=surligne)

# Plan des zones
zones = svg_matrice(matrice(h=7, m=30, seconde=40, cloche=True, pm=False), taille=260, surligne=[
    (2,0,13,6,'#3fa7ff'), (2,9,13,15,'#3fd17a'), (0,7,6,8,'#ffc83f'), (9,7,15,8,'#ffc83f'),
    (7,7,8,8,'#ff7af0'), (0,0,0,0,'#ffffff'), (15,0,15,0,'#ffffff')])

# Animation : 07:29 -> 07:30 (le chiffre des minutes à droite part d'abord, la dizaine 140 ms après)
anim_frames = ''
for t in [0, 100, 200, 300, 450, 600, 800, 1000, 1300]:
    anim = {3: (9, 0, t), 2: (2, 3, t - DECALAGE_MS)}
    img = matrice(h=7, m=30, seconde=0, demi_s=(t < 500), anim=anim)
    anim_frames += svg_matrice(img, taille=96, legende=f'{t} ms')

# Barre des secondes
barre = ''
for s, d in [(0, True), (1, False), (15, True), (29, True), (30, True), (45, False), (59, True)]:
    barre += mat(f'{s} s' + ('' if d else ' (2<sup>e</sup> demi-s.)'), taille=108, h=7, m=30, seconde=s, demi_s=d)

# Voyants
voyants = (mat('Réveil activé :<br>pixel haut-gauche', taille=130, h=7, m=30, seconde=10, cloche=True) +
           mat('Mode 12 h, après-midi :<br>pixel haut-droit (PM)', taille=130, h=19, m=30, seconde=10, pm=True, f24=False) +
           mat('Mode 12 h, matin :<br>pas de zéro devant (7:30)', taille=130, h=7, m=30, seconde=10, f24=False) +
           mat('Snooze en attente :<br>le pixel clignote', taille=130, h=7, m=5, seconde=10, cloche=True, cloche_visible=False))

alarme_mx = (mat('Alarme : chiffres allumés<br>(¼ s)', taille=130, h=7, m=0, seconde=3, cloche=True) +
             mat('Alarme : chiffres éteints<br>(¼ s suivant)', taille=130, h=7, m=0, seconde=3, cloche=True, tout_cache=True))

reglage_mx = (mat('Réglage HEURE :<br>les heures clignotent', taille=130, h=7, m=30, seconde=None, cache_h=True) +
              mat('Réglage MINUTES :<br>les minutes clignotent', taille=130, h=7, m=30, seconde=None, cache_m=True))

# OLED
o_horloge = oled_horloge().svg(330)
o_horloge_12 = oled_horloge(rh=6, rm=45, f24=False, mel="TETRIS", snz=10).svg(240, 'Réveil 6:45 AM, format 12 h, Tetris, snooze 10 min')
o_horloge_snz = oled_horloge(snooze="07:05", rh=7, rm=0).svg(240, 'Snooze en attente : nouvelle sonnerie à 07:05')
o_horloge_off = oled_horloge(actif=False).svg(240, 'Réveil désactivé (OFF)')
o_sonne = oled_sonnerie(7, 0).svg(300)

menu = []
mels = ["FRERE JACQUES", "CLAIR DE LUNE", "LEVER SOLEIL", "TETRIS", "MACHINE LAVER"]
menu.append(oled_menu(0, h=7, m=30).svg(250))
menu.append(oled_menu(1, h=7, m=30).svg(250))
menu.append(oled_menu(2, h=6, m=45).svg(250))
menu.append(oled_menu(3, h=6, m=45).svg(250))
menu.append(oled_menu(4, actif=True).svg(250))
menu.append(oled_menu(5, f24=True).svg(250) + oled_menu(5, f24=False).svg(250))
menu.append(oled_menu(6, mel="TETRIS").svg(250))
menu.append(oled_menu(7, snz=5).svg(250))
menu_12h = oled_menu(2, h=6, m=45, f24=False).svg(250, 'Même écran en format 12 h : « 6:45 AM »')

# Façade (indicative)
facade = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 300" width="520" height="300" font-family="Helvetica, Arial" font-size="13">
<rect x="60" y="40" width="300" height="200" rx="18" fill="#e9ecef" stroke="#495057" stroke-width="2"/>
<rect x="80" y="62" width="150" height="150" rx="6" fill="#1b1b1f"/>
<g fill="#ff3b2f">''' + ''.join(f'<circle cx="{88+i*9.1+(6 if i>7 else 0):.1f}" cy="{70+j*9.1+(6 if j>7 else 0):.1f}" r="2.6" opacity="{1 if (i+j)%5==0 else .25}"/>' for i in range(16) for j in range(16)) + '''</g>
<rect x="248" y="62" width="96" height="50" rx="4" fill="#05070a" stroke="#333"/>
<text x="296" y="92" text-anchor="middle" fill="#8fd8ff" font-size="11" font-family="monospace">REVEIL ON</text>
<circle cx="275" cy="170" r="22" fill="#adb5bd" stroke="#495057" stroke-width="2"/><circle cx="275" cy="170" r="12" fill="#343a40"/>
<circle cx="325" cy="170" r="22" fill="#adb5bd" stroke="#495057" stroke-width="2"/><circle cx="325" cy="170" r="12" fill="#343a40"/>
<rect x="110" y="26" width="44" height="14" rx="4" fill="#0d6efd"/><rect x="190" y="26" width="44" height="14" rx="4" fill="#198754"/>
<g stroke="#495057" stroke-width="1.2" fill="none">
<path d="M132 26 L132 12 L40 12"/><path d="M212 26 L212 12 L420 12"/>
<path d="M155 212 L155 270 L40 270"/><path d="M344 87 L420 87"/><path d="M347 170 L420 170"/><path d="M300 240 L300 270 L420 270"/>
</g>
<text x="4" y="16">BTN1</text><text x="424" y="16">BTN2</text>
<text x="4" y="274">Matrice 16×16</text><text x="424" y="91">Écran OLED</text><text x="424" y="166">Capteur de</text><text x="424" y="181">main (HC-SR04)</text>
<text x="424" y="274">Buzzer (intérieur)</text>
</svg>'''

# ---------------------------------------------------------------- HTML
def menu_bloc(n, titre, img, corps):
    return f'''<div class="menu-item"><div class="mi-img">{img}</div><div class="mi-txt"><h4><span class="num">{n}/8</span> {titre}</h4>{corps}</div></div>'''

html = f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>DigiWake – Mode d'emploi</title>
<style>
@page {{ size: A4; margin: 16mm 16mm 18mm 16mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: "DejaVu Sans", Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #212529; margin: 0; }}
h1 {{ font-size: 20pt; color: #0b3d91; border-bottom: 3px solid #0b3d91; padding-bottom: 4px; margin: 0 0 10px; break-after: avoid; }}
h2 {{ font-size: 14pt; color: #0b3d91; margin: 18px 0 6px; break-after: avoid; }}
h3 {{ font-size: 11.5pt; margin: 14px 0 4px; color: #333; break-after: avoid; }}
h4 {{ margin: 0 0 4px; font-size: 11pt; }}
.chap {{ break-before: page; }}
p {{ margin: 4px 0 6px; }}
table {{ border-collapse: collapse; width: 100%; margin: 6px 0 10px; break-inside: avoid; font-size: 9.3pt; }}
th, td {{ border: 1px solid #ced4da; padding: 4px 6px; text-align: left; vertical-align: top; }}
th {{ background: #e7eef9; }}
.k {{ display: inline-block; padding: 0 6px; border-radius: 4px; color: #fff; font-weight: bold; font-size: 8.8pt; }}
.b1 {{ background: #0d6efd; }} .b2 {{ background: #198754; }} .bl {{ background: #6f42c1; }}
code {{ background: #f1f3f5; padding: 0 3px; border-radius: 3px; font-size: 9pt; }}
.note, .attn, .astuce {{ border-left: 4px solid; padding: 6px 10px; margin: 8px 0; break-inside: avoid; border-radius: 0 6px 6px 0; }}
.note {{ border-color: #0d6efd; background: #eef4ff; }}
.attn {{ border-color: #dc3545; background: #fdeeee; }}
.astuce {{ border-color: #198754; background: #ecf8f1; }}
.note b:first-child, .attn b:first-child, .astuce b:first-child {{ display: block; }}
figure {{ margin: 0; display: inline-block; text-align: center; vertical-align: top; }}
figcaption {{ font-size: 8.3pt; color: #555; margin-top: 2px; }}
figure.mx {{ margin: 3px 5px; }}
.row {{ display: flex; flex-wrap: wrap; justify-content: center; gap: 4px; margin: 6px 0; break-inside: avoid; }}
.film figure {{ margin: 2px 3px; }}
.two {{ display: flex; gap: 14px; align-items: flex-start; break-inside: avoid; }}
.two > div {{ flex: 1; }}
.menu-item {{ display: flex; gap: 12px; border: 1px solid #dee2e6; border-radius: 8px; padding: 8px; margin: 8px 0; break-inside: avoid; }}
.mi-img {{ flex: 0 0 262px; display: flex; flex-direction: column; gap: 4px; align-items: center; }}
.mi-txt {{ flex: 1; }}
.num {{ background: #0b3d91; color: #fff; border-radius: 10px; padding: 0 7px; font-size: 9pt; margin-right: 4px; }}
.cover {{ height: 255mm; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }}
.cover .t1 {{ font-size: 44pt; font-weight: bold; color: #0b3d91; letter-spacing: 2px; }}
.cover .t2 {{ font-size: 16pt; color: #444; margin: 6px 0 28px; }}
.cover .t3 {{ font-size: 10.5pt; color: #666; margin-top: 30px; }}
.toc {{ columns: 2; column-gap: 30px; font-size: 10.5pt; }}
.toc div {{ padding: 2px 0; border-bottom: 1px dotted #bbb; break-inside: avoid; }}
ol.lst, ul.lst {{ margin: 4px 0 8px; padding-left: 22px; }}
ol.lst li, ul.lst li {{ margin: 2px 0; }}
.legend span {{ display: inline-block; width: 12px; height: 12px; border: 2px solid; border-radius: 3px; vertical-align: -2px; margin-right: 4px; }}
.oled-lignes td:first-child {{ white-space: nowrap; font-family: monospace; }}
</style></head><body>

<section class="cover">
  <div class="t1">DigiWake</div>
  <div class="t2">Réveil numérique · Mode d'emploi</div>
  {svg_matrice(matrice(h=7, m=30, seconde=40, cloche=True), taille=230)}
  <div style="height:18px"></div>
  {oled_horloge(rh=7, rm=0).svg(230)}
  <div class="t3">Firmware v1.3 · Carte NeuroBoard-S3 (ESP32-S3)<br>Projet ECE ING1 · Électronique numérique · Décembre 2026</div>
</section>

<section class="chap">
<h1>Sommaire</h1>
<div class="toc">
<div>1. Présentation de l'appareil</div>
<div>2. Mise en service</div>
<div>3. Lire l'heure sur la matrice</div>
<div>4. L'écran OLED</div>
<div>5. Les deux boutons</div>
<div>6. Le menu des réglages</div>
<div>7. Le réveil : sonnerie, arrêt, snooze</div>
<div>8. Les sonneries</div>
<div>9. Luminosité automatique</div>
<div>10. Sauvegarde des réglages</div>
<div>11. Débrancher et rebrancher l'OLED</div>
<div>12. Commandes du moniteur série</div>
<div>13. Résumé du branchement</div>
<div>14. Dépannage</div>
<div>15. Caractéristiques techniques</div>
<div>Aide-mémoire (dernière page)</div>
</div>

<h2>Consignes de sécurité</h2>
<ul class="lst">
<li>Alimenter DigiWake uniquement en 5 V par le port USB (ordinateur, chargeur de téléphone de 1 A ou plus, batterie externe).</li>
<li>Débrancher l'USB avant de modifier le câblage.</li>
<li>Les entrées de l'ESP32-S3 n'acceptent pas plus de 3,3 V. Le capteur HC-SR04 est donc alimenté en 3,3 V (voir chapitre 13).</li>
<li>Ne pas regarder la matrice à pleine luminosité de très près pendant longtemps (mode test).</li>
</ul>

</section><section class="chap"><h1>1. Présentation de l'appareil</h1>
<p>DigiWake est un réveil qui affiche l'heure en grands chiffres sur une matrice de 256 LEDs rouges (16 × 16), garde l'heure même débranché grâce à une horloge à pile, et vous réveille avec une mélodie au choix. Un écran OLED montre la date et les réglages du réveil. Pour repousser la sonnerie de quelques minutes (snooze), il suffit de <b>passer la main devant le capteur</b>, sans rien toucher. Pour l'arrêter, on appuie sur n'importe quel bouton.</p>
<div style="text-align:center">{facade}</div>
<p style="text-align:center;font-size:8.5pt;color:#666">Disposition indicative : l'emplacement exact des éléments dépend du boîtier.</p>
<table>
<tr><th>Élément</th><th>Rôle</th></tr>
<tr><td><b>Matrice 16 × 16</b> (4 modules MAX7219)</td><td>Heure (heures en haut, minutes en bas), barre des secondes, voyants « réveil » et « PM ». Chiffres animés à chaque changement.</td></tr>
<tr><td><b>Écran OLED</b> 128 × 64</td><td>Date, état et heure du réveil, mélodie, durée du snooze, format. Affiche le menu des réglages et l'écran « DEBOUT ».</td></tr>
<tr><td><span class="k b1">BTN1</span> « MENU / SUIVANT »</td><td>Ouvre le menu, passe au réglage suivant, appui long : enregistrer et sortir.</td></tr>
<tr><td><span class="k b2">BTN2</span> « + / CHANGER »</td><td>Active ou désactive le réveil, augmente la valeur dans le menu (maintenu : défile vite).</td></tr>
<tr><td><b>Capteur ultrason</b> HC-SR04</td><td>Détecte la main pendant la sonnerie → snooze.</td></tr>
<tr><td><b>Buzzer</b> passif</td><td>Joue la mélodie choisie, et un bip quand on active/désactive le réveil.</td></tr>
<tr><td><b>Horloge RTC</b> DS1302 + pile CR2032</td><td>Garde l'heure et la date même quand DigiWake est débranché.</td></tr>
</table>
</section>

<section class="chap">
<h1>2. Mise en service</h1>
<h3>2.1 Brancher</h3>
<ol class="lst">
<li>Vérifier que la pile CR2032 est en place sur le module horloge.</li>
<li>Brancher le câble USB sur un chargeur 5 V ou un ordinateur. DigiWake démarre tout seul, il n'y a pas d'interrupteur.</li>
<li>En moins d'une seconde, l'heure apparaît sur la matrice et la date sur l'OLED.</li>
</ol>
<h3>2.2 Premier démarrage</h3>
<p>Si l'horloge n'a jamais été réglée (ou si sa pile est vide), DigiWake part de la date et de l'heure auxquelles le programme a été compilé. Réglez alors l'heure avec le menu (chapitre 6) ou, depuis un ordinateur, avec le moniteur série (chapitre 12) qui règle aussi la date.</p>
<p>Les réglages d'usine du réveil sont :</p>
<table>
<tr><th>Réglage</th><th>Valeur d'usine</th></tr>
<tr><td>Heure du réveil</td><td>07:00</td></tr>
<tr><td>Réveil</td><td>OFF (désactivé)</td></tr>
<tr><td>Format</td><td>24 h</td></tr>
<tr><td>Mélodie</td><td>FRERE JACQUES</td></tr>
<tr><td>Durée du snooze</td><td>5 min</td></tr>
</table>
<div class="note"><b>Bon à savoir</b>Au démarrage, DigiWake ne sonne jamais pendant la minute en cours, même si elle correspond à l'heure du réveil. Il sonnera la prochaine fois que cette heure arrivera.</div>

<h3>2.3 Fonctionnement autonome</h3>
<p>Une fois réglé, DigiWake n'a plus besoin de l'ordinateur : il suffit d'un chargeur de téléphone USB. Si on le débranche, l'heure continue d'avancer grâce à la pile, et tous les réglages du réveil sont conservés (chapitre 10).</p>
</section>

<section class="chap">
<h1>3. Lire l'heure sur la matrice</h1>
<div class="two">
<div style="flex:0 0 270px">{zones}</div>
<div>
<p>La matrice est un carré de 16 × 16 LEDs formé de 4 modules de 8 × 8. Elle est découpée en zones :</p>
<p class="legend"><span style="border-color:#3fa7ff"></span><b>Heures</b> : les 2 chiffres du haut (lignes 1 à 7).</p>
<p class="legend"><span style="border-color:#ffc83f"></span><b>Barre des secondes</b> : les 2 lignes du milieu, 14 LEDs par ligne.</p>
<p class="legend"><span style="border-color:#ff7af0"></span><b>Battement</b> : les 4 LEDs du centre clignotent à chaque seconde.</p>
<p class="legend"><span style="border-color:#3fd17a"></span><b>Minutes</b> : les 2 chiffres du bas (lignes 10 à 16).</p>
<p class="legend"><span style="border-color:#ffffff;background:#888"></span><b>Voyants</b> : coin haut-gauche = réveil activé, coin haut-droit = PM.</p>
<p>Exemple ci-contre : il est <b>07:30</b> et environ <b>40 secondes</b>, réveil activé.</p>
</div></div>

<h3>3.1 Les chiffres</h3>
<p>Les chiffres font 5 × 7 pixels. En format 24 h, l'heure a toujours 2 chiffres (07). En format 12 h, le zéro de gauche disparaît (7) et le voyant PM s'allume l'après-midi.</p>

<h3>3.2 La barre des secondes et le battement</h3>
<p>Les 2 lignes du milieu (32 LEDs) indiquent les secondes :</p>
<ul class="lst">
<li><b>Les 4 LEDs du centre</b> s'allument pendant la première demi-seconde de chaque seconde puis s'éteignent : c'est le « cœur » de l'horloge. S'il ne bat plus, l'appareil est bloqué.</li>
<li><b>Les 28 autres LEDs</b> forment une barre qui se remplit de gauche à droite :
  la <b>ligne du haut</b> pour les secondes 0 à 29, puis la <b>ligne du bas</b> pour les secondes 30 à 59 (la ligne du haut reste alors pleine).
  Il y a 14 LEDs pour 30 secondes, donc <b>une LED de plus toutes les 2,1 s environ</b>. La première LED est allumée dès la seconde 0.</li>
<li>Au passage à la minute suivante, la ligne du bas s’éteint et la ligne du haut repart de sa première LED.</li>
</ul>
<div class="row">{barre}</div>
<p style="font-size:9pt;color:#555">Lecture rapide : ligne du haut à moitié = environ 15 s ; ligne du haut pleine et ligne du bas à moitié = environ 45 s.</p>

<h3>3.3 Les voyants</h3>
<div class="row">{voyants}</div>
<table>
<tr><th>Voyant</th><th>Allumé fixe</th><th>Clignote (2 fois/s)</th><th>Éteint</th></tr>
<tr><td>Pixel haut-gauche (réveil)</td><td>Réveil activé (ON)</td><td>Snooze en attente : l'alarme va resonner</td><td>Réveil désactivé (OFF)</td></tr>
<tr><td>Pixel haut-droit (PM)</td><td>Format 12 h et heure entre 12:00 et 23:59</td><td>–</td><td>Matin en 12 h, ou format 24 h</td></tr>
</table>
</section>

<section class="chap">
<h3 style="margin-top:0">3.4 L'animation des chiffres</h3>
<p>Quand un chiffre change, il ne saute pas d'un coup : <b>l'ancien chiffre fait un petit saut puis tombe</b> hors de sa case, et le <b>nouveau tombe d'en haut, s'écrase un instant au sol, rebondit puis se pose</b> (effet de ressort amorti). Quand plusieurs chiffres changent en même temps, celui de droite part en premier et les autres suivent avec 0,14 s de décalage. L'animation dure environ 1 seconde.</p>
<p>Exemple : passage de 07:29 à 07:30 (images de la zone des minutes) :</p>
<div class="row film">{anim_frames}</div>
<p style="font-size:9pt;color:#555">Les chiffres ne s'animent pas pendant le réglage de l'heure dans le menu : la valeur change immédiatement.</p>

<h3>3.5 Pendant le réglage de l'heure</h3>
<p>Quand on règle l'heure ou les minutes dans le menu, la matrice montre l'heure en cours de réglage. La partie réglée <b>clignote</b> (2 fois par seconde), la barre des secondes disparaît et les 4 LEDs du centre restent allumées fixes.</p>
<div class="row">{reglage_mx}</div>

<h3>3.6 Pendant l'alarme</h3>
<p>Quand le réveil sonne, <b>les 4 chiffres clignotent</b> (2 fois par seconde) et la luminosité monte au niveau 10/15. La barre des secondes continue d'avancer normalement.</p>
<div class="row">{alarme_mx}</div>
</section>

<section class="chap">
<h1>4. L'écran OLED</h1>
<p>L'écran OLED a trois affichages : l'écran principal (heure affichée), le menu des réglages (chapitre 6) et l'écran d'alarme (chapitre 7). Il est mis à jour une fois par seconde, et aussitôt après chaque appui sur un bouton.</p>
<h3>4.1 Écran principal</h3>
<div class="two">
<div style="flex:0 0 350px">{o_horloge}</div>
<div><table class="oled-lignes">
<tr><th>Ligne</th><th>Signification</th></tr>
<tr><td>LUN 14/12/2026</td><td>Jour de la semaine (DIM, LUN, MAR, MER, JEU, VEN, SAM) et date JJ/MM/AAAA, lus dans l'horloge RTC.</td></tr>
<tr><td>REVEIL ON</td><td>État du réveil : ON = il sonnera, OFF = il ne sonnera pas.</td></tr>
<tr><td>07:00</td><td>Heure du réveil, en grand, dans le format choisi (ex. « 7:00 AM » en 12 h).</td></tr>
<tr><td>SNOOZE -&gt; 07:05</td><td>N'apparaît que si un snooze est en attente : heure de la prochaine sonnerie.</td></tr>
<tr><td>MEL: …</td><td>Mélodie choisie.</td></tr>
<tr><td>SNOOZE 5 MIN 24H</td><td>Durée du snooze et format d'affichage (24H ou 12H).</td></tr>
</table></div></div>
<div class="row">{o_horloge_off}{o_horloge_12}{o_horloge_snz}</div>
<div class="note"><b>Remarque</b>L'heure courante n'est pas répétée sur l'OLED : elle est sur la matrice. L'OLED sert à vérifier d'un coup d'œil <i>quand</i> et <i>comment</i> le réveil va sonner.</div>
<div class="astuce"><b>OLED absent ?</b>DigiWake fonctionne aussi sans l'écran OLED : l'heure, les boutons, le réveil et le snooze restent utilisables. Seul le menu devient difficile à suivre (on ne voit plus que l'heure clignoter sur la matrice). Voir chapitre 11.</div>

<h1 style="margin-top:22px">5. Les deux boutons</h1>
<p>DigiWake reconnaît trois façons d'appuyer :</p>
<table>
<tr><th>Geste</th><th>Définition</th></tr>
<tr><td><b>Appui court</b></td><td>Appuyer puis relâcher en moins de 0,8 s. L'action a lieu au <b>relâchement</b>.</td></tr>
<tr><td><b>Appui long</b></td><td>Garder le bouton enfoncé 0,8 s. L'action a lieu au bout des 0,8 s, sans attendre le relâchement.</td></tr>
<tr><td><b>Maintenu</b></td><td>Après l'appui long, tant que le bouton reste enfoncé, l'action est répétée toutes les 0,15 s (≈ 7 fois par seconde).</td></tr>
</table>
<h3>Que fait chaque bouton ?</h3>
<table>
<tr><th>Situation</th><th><span class="k b1">BTN1</span></th><th><span class="k b2">BTN2</span></th></tr>
<tr><td><b>Heure affichée</b></td><td>Court : ouvre le menu des réglages</td><td>Court : réveil ON ↔ OFF (bip aigu = ON, bip grave = OFF)</td></tr>
<tr><td><b>Dans le menu</b></td><td>Court : réglage suivant<br>Long : enregistrer et revenir à l'heure</td><td>Court : +1<br>Maintenu : défile vite</td></tr>
<tr><td><b>L'alarme sonne</b></td><td colspan="2" style="text-align:center">N'importe quel bouton : <b>arrêt définitif</b>, dès l'enfoncement</td></tr>
<tr><td><b>Snooze en attente</b></td><td colspan="2" style="text-align:center">N'importe quel bouton : <b>annule</b> la prochaine sonnerie</td></tr>
</table>
<div class="note"><b>Après un arrêt</b>Quand un bouton vient d'arrêter l'alarme ou d'annuler le snooze, DigiWake ignore les boutons jusqu'à ce qu'ils soient tous relâchés. On ne risque donc pas d'ouvrir le menu par erreur en coupant la sonnerie.</div>
</section>

<section class="chap">
<h1>6. Le menu des réglages</h1>
<p>Appuyez brièvement sur <span class="k b1">BTN1</span> quand l'heure est affichée. Le menu contient <b>8 réglages</b>, toujours dans le même ordre. Le bandeau du haut de l'OLED (en négatif) rappelle le numéro du réglage (1/8 … 8/8) et la dernière ligne rappelle les boutons :</p>
<table>
<tr><th>Rappel en bas de l'écran</th><th>Signification</th></tr>
<tr><td><code>B1:SUIV</code></td><td><span class="k b1">BTN1</span> court = réglage suivant</td></tr>
<tr><td><code>B2:+</code></td><td><span class="k b2">BTN2</span> = augmenter / changer la valeur (maintenu : défile vite)</td></tr>
<tr><td><code>LONG:OK</code></td><td><span class="k b1">BTN1</span> long = enregistrer tout et revenir à l'heure</td></tr>
</table>
<p><b>Les valeurs reviennent au début</b> quand elles dépassent leur maximum (après 23 h on revient à 0 h, après 59 min à 0, après 30 min de snooze à 1). Il n'y a pas de bouton « − » : pour descendre, on fait le tour.</p>
<p><b>Sortir du menu</b> : appui long sur <span class="k b1">BTN1</span> à tout moment, ou appui court sur <span class="k b1">BTN1</span> après le réglage 8/8, ou ne rien toucher pendant <b>30 secondes</b>. Dans les trois cas, tout est enregistré.</p>

{menu_bloc(1, "HEURE", menu[0], f'''<p>Règle l'<b>heure actuelle</b> (0 à 23). La valeur est visible en grand sur l'OLED, soulignée par un trait, et sur la <b>matrice</b> où les heures clignotent.</p>
<p><span class="k b2">BTN2</span> : +1 heure. En format 12 h, l'heure s'affiche en 12 h (avec AM/PM) mais on parcourt bien les 24 heures de la journée.</p>''')}
{menu_bloc(2, "MINUTES", menu[1], f'''<p>Règle les <b>minutes actuelles</b> (0 à 59). Le trait passe sous les minutes, et sur la matrice ce sont les minutes qui clignotent.</p>
<p>En quittant ce réglage (BTN1), la nouvelle heure est écrite dans l'horloge avec <b>les secondes remises à 0</b>. Astuce : pour être précis, appuyez sur BTN1 au moment où la minute change sur votre téléphone. Si on ne change rien, l'heure n'est pas touchée.</p>''')}
{menu_bloc(3, "REVEIL : HEURE", menu[2] + menu_12h, '''<p>Règle l'<b>heure du réveil</b> (0 à 23). Ce réglage et les suivants ne s'affichent que sur l'OLED ; la matrice continue d'afficher l'heure actuelle normalement.</p>''')}
{menu_bloc(4, "REVEIL : MINUTES", menu[3], '''<p>Règle les <b>minutes du réveil</b> (0 à 59). Maintenir BTN2 pour défiler vite (≈ 7 minutes par seconde).</p>''')}
{menu_bloc(5, "REVEIL ON/OFF", menu[4], '''<p>Active (<b>ON</b>) ou désactive (<b>OFF</b>) le réveil. Chaque appui sur BTN2 inverse l'état. Le voyant haut-gauche de la matrice suit ce réglage.</p>
<p>Passer à OFF annule aussi un snooze en attente. On peut faire la même chose sans ouvrir le menu : BTN2 court quand l'heure est affichée.</p>''')}
{menu_bloc(6, "FORMAT", menu[5], '''<p><b>24H</b> : 00:00 à 23:59. <b>12H AM/PM</b> : 12:00 AM à 11:59 PM ; sur la matrice, pas de zéro devant l'heure et le voyant PM (coin haut-droit) s'allume l'après-midi. Sur l'OLED, les heures sont suivies de AM ou PM.</p>''')}
{menu_bloc(7, "MELODIE", menu[6], '''<p>Choisit la sonnerie parmi 5 (voir chapitre 8). <b>À chaque appui sur BTN2, la nouvelle mélodie est jouée</b> pour qu'on puisse l'écouter. La musique s'arrête quand on passe au réglage suivant ou qu'on quitte le menu.</p>
<p>Ordre : FRERE JACQUES → CLAIR DE LUNE → LEVER SOLEIL → TETRIS → MACHINE LAVER → retour au début.</p>''')}
{menu_bloc(8, "DUREE SNOOZE", menu[7], '''<p>Temps entre le moment où l'on passe la main devant le capteur et la nouvelle sonnerie : de <b>1 à 30 minutes</b> (après 30, on revient à 1). Valeur d'usine : 5 min.</p>
<p>BTN1 court ici = enregistrer et revenir à l'heure.</p>''')}
<div class="attn"><b>Si le réveil sonne pendant le menu</b>Si l'heure du réveil arrive alors que le menu est ouvert, le menu est fermé, les réglages sont enregistrés et l'alarme démarre normalement.</div>
</section>

<section class="chap">
<h1>7. Le réveil : sonnerie, arrêt, snooze</h1>
<h3>7.1 Quand sonne-t-il ?</h3>
<p>DigiWake sonne quand <b>le réveil est sur ON</b> et que l'heure actuelle atteint l'heure du réveil (au début de la minute, seconde 0), <b>tous les jours</b>. Il sonne aussi à la fin d'un snooze.</p>
<h3>7.2 Pendant la sonnerie</h3>
<div class="two">
<div style="flex:0 0 320px">{o_sonne}</div>
<div><ul class="lst">
<li>L'OLED affiche <b>DEBOUT</b>, l'heure actuelle et le rappel : « MAIN = SNOOZE », « BOUTON = STOP ».</li>
<li>La matrice passe en luminosité forte et les chiffres clignotent.</li>
<li>La mélodie joue (moins de 10 s), puis un silence, et <b>elle recommence toutes les 10 secondes</b>.</li>
<li>Le réveil <b>ne s'arrête jamais tout seul</b> : il sonne jusqu'à ce qu'on le coupe.</li>
</ul></div></div>

<h3>7.3 Arrêter le réveil (STOP)</h3>
<p>Appuyez sur <span class="k b1">BTN1</span> ou <span class="k b2">BTN2</span> : la mélodie se coupe <b>dès que le bouton est enfoncé</b>. C'est un arrêt définitif pour aujourd'hui : le réveil <b>reste sur ON</b> et sonnera de nouveau demain à la même heure.</p>

<h3>7.4 Repousser la sonnerie (SNOOZE) avec la main</h3>
<p>Passez la main devant le capteur ultrason (à une dizaine de centimètres, sans le toucher) : la mélodie se coupe immédiatement et DigiWake resonnera après la durée de snooze réglée (5 min par défaut). Pendant l'attente :</p>
<ul class="lst">
<li>le voyant haut-gauche de la matrice <b>clignote</b> ;</li>
<li>l'OLED affiche « SNOOZE -&gt; HH:MM », l'heure de la prochaine sonnerie ;</li>
<li>on peut snoozer autant de fois qu'on veut ;</li>
<li>un appui sur n'importe quel bouton <b>annule</b> le snooze (plus de sonnerie aujourd'hui).</li>
</ul>
<h3>7.5 Comment le capteur reconnaît la main</h3>
<p>Juste avant de sonner, DigiWake <b>mesure la distance de l'objet qui se trouve devant lui</b> (mur, tête de lit, plafond…) : 5 mesures en 0,3 s, dont il garde la valeur du milieu. C'est la <b>référence</b>. Ainsi, le réveil fonctionne quel que soit l'endroit où il est posé.</p>
<p>Pendant la sonnerie, il mesure la distance toutes les 60 ms. Une main est reconnue quand <b>2 mesures de suite</b> (≈ 0,12 s) sont :</p>
<ul class="lst">
<li>plus courtes que la référence d'au moins <b>8 cm</b>, ou d'au moins <b>20 %</b> si la référence est loin (ex. : mur à 100 cm → main à moins de 80 cm) ;</li>
<li>ou, dans tous les cas, à moins de <b>10 cm</b> du capteur.</li>
</ul>
<p>Si rien n'est devant le capteur au moment de la référence (rien à moins de 4 m), tout objet à moins de 1,5 m compte comme une main.</p>
<div class="astuce"><b>Conseils</b>Gardez la main à plat, face au capteur, pendant un quart de seconde. Ne posez rien devant le capteur pendant la nuit : si l'objet est enlevé pendant la sonnerie, cela ne déclenche pas de snooze, mais un objet ajouté plus près, oui.</div>
<div class="note"><b>Résumé</b>Main = <b>SNOOZE</b> (ça resonnera) · Bouton = <b>STOP</b> (fini pour aujourd'hui) · Bouton pendant un snooze = <b>annulation</b>.</div>

<h1 style="margin-top:22px">8. Les sonneries</h1>
<p>Cinq mélodies sont enregistrées dans la mémoire de DigiWake. Chacune dure moins de 10 secondes et elle est rejouée toutes les 10 secondes tant que l'alarme sonne.</p>
<table>
<tr><th>N°</th><th>Nom affiché</th><th>Description</th><th>Durée</th></tr>
<tr><td>1</td><td><code>FRERE JACQUES</code></td><td>Comptine traditionnelle, début de l'air (14 notes).</td><td>6,4 s</td></tr>
<tr><td>2</td><td><code>CLAIR DE LUNE</code></td><td>« Au clair de la lune », premier vers (11 notes), lent et doux.</td><td>8,0 s</td></tr>
<tr><td>3</td><td><code>LEVER SOLEIL</code></td><td>Trois arpèges qui montent, de plus en plus aigus, puis une note longue : réveil en douceur.</td><td>6,3 s</td></tr>
<tr><td>4</td><td><code>TETRIS</code></td><td>Korobeiniki, chanson populaire russe connue comme musique du jeu Tetris (37 notes), rythmée.</td><td>9,6 s</td></tr>
<tr><td>5</td><td><code>MACHINE LAVER</code></td><td>« La Truite » de Schubert, l'air de fin de cycle de certains lave-linge. Les 4 premières mesures (30 notes), en La majeur.</td><td>9,3 s</td></tr>
</table>
<p>Chaque note est suivie d'une très courte coupure (10 % de sa durée) pour bien entendre les notes répétées. Pour choisir : menu, réglage 7/8 (MELODIE).</p>

<h1 style="margin-top:22px">9. Luminosité automatique</h1>
<table>
<tr><th>Moment</th><th>Luminosité de la matrice</th></tr>
<tr><td>Jour (de 7:00 à 21:59)</td><td>5 / 15</td></tr>
<tr><td>Nuit (de 22:00 à 6:59)</td><td>0 / 15 (le plus faible, pas éteint)</td></tr>
<tr><td>Alarme en cours</td><td>10 / 15</td></tr>
</table>
<p>La luminosité est volontairement modérée : allumer les 256 LEDs à fond pourrait demander plus de courant qu'un port USB n'en fournit.</p>

<h1 style="margin-top:22px">10. Sauvegarde des réglages</h1>
<table>
<tr><th>Information</th><th>Où elle est gardée</th><th>Quand elle est enregistrée</th></tr>
<tr><td>Heure et date</td><td>Horloge DS1302, alimentée par la pile CR2032</td><td>Dès qu'on quitte le réglage MINUTES, ou par le moniteur série</td></tr>
<tr><td>Heure du réveil, ON/OFF, format, mélodie, snooze</td><td>Mémoire Flash de l'ESP32-S3 (ne s'efface pas sans courant)</td><td>À la sortie du menu (appui long, fin du menu ou 30 s sans appui) et à chaque BTN2 court sur l'écran principal</td></tr>
<tr><td>Snooze en attente</td><td>Non sauvegardé</td><td>Perdu si on débranche DigiWake</td></tr>
</table>
<div class="attn"><b>Attention</b>Si l'on débranche DigiWake pendant que le menu est ouvert, les modifications du réveil faites depuis l'ouverture du menu sont perdues. Quittez toujours le menu avant de débrancher.</div>

<h1 style="margin-top:22px">11. Débrancher et rebrancher l'OLED</h1>
<p>L'écran OLED peut être débranché et rebranché <b>sans redémarrer</b> DigiWake. Le réveil vérifie chaque seconde si l'écran répond. S'il disparaît, tout le reste continue (heure, boutons, alarme, snooze). Dès qu'il revient, il est réinitialisé et l'affichage réapparaît en moins d'une seconde. Le moniteur série écrit <code>[OLED] ecran debranche</code> puis <code>[OLED] ecran rebranche</code>.</p>
<div class="attn"><b>Ordre des fils</b>Pour ménager l'écran : au rebranchement, <b>GND en premier</b>, puis VCC, puis SDA/SCL. Au débranchement, l'inverse (GND en dernier). Le plus sûr reste de le faire hors tension.</div>

<h1 style="margin-top:14px">12. Commandes du moniteur série</h1>
<p>Relier DigiWake à un ordinateur en USB et ouvrir le moniteur série à <b>115 200 bauds</b> (VS Code + PlatformIO : icône « prise »). Taper une commande puis Entrée :</p>
<table>
<tr><th>Commande</th><th>Effet</th></tr>
<tr><td><code>2026-12-14 07:29:50</code></td><td>Règle la date et l'heure (format AAAA-MM-JJ HH:MM:SS). Seule façon de régler la date.</td></tr>
<tr><td><code>sonner</code></td><td>Déclenche l'alarme immédiatement (pratique pour une démonstration).</td></tr>
<tr><td><code>etat</code></td><td>Affiche les réglages : heure du réveil, ON/OFF, format, mélodie, snooze.</td></tr>
<tr><td><code>test</code></td><td>Allume toutes les LEDs de la matrice pendant 3 s (contrôle des LEDs).</td></tr>
<tr><td>autre chose</td><td>Affiche la liste des commandes.</td></tr>
</table>
<p>DigiWake écrit aussi l'heure chaque seconde (preuve qu'il fonctionne) et des messages entre crochets :</p>
<table>
<tr><th>Message</th><th>Signification</th></tr>
<tr><td><code>=== DigiWake v1.3 ===</code> puis <code>[1/7]</code> … <code>[7/7]</code>, <code>Pret.</code></td><td>Démarrage étape par étape. Si ça s'arrête, la dernière étape affichée indique le module en cause.</td></tr>
<tr><td><code>[RTC] heure invalide -&gt; heure de compilation</code></td><td>L'horloge avait perdu l'heure (pile).</td></tr>
<tr><td><code>[HC-SR04] reference = 85.3 cm</code></td><td>Distance de référence mesurée juste avant la sonnerie.</td></tr>
<tr><td><code>[HC-SR04] d = … cm (ref …)</code></td><td>Distance mesurée, 2 fois par seconde pendant la sonnerie (« &lt;- proche » si plus courte).</td></tr>
<tr><td><code>[HC-SR04] main detectee</code>, <code>[Alarme] snooze 5 min -&gt; 07:05</code></td><td>Snooze déclenché par la main.</td></tr>
<tr><td><code>[Alarme] arret definitif</code></td><td>Alarme arrêtée ou snooze annulé par un bouton.</td></tr>
<tr><td><code>[Reglages] sauvegardes en Flash</code></td><td>Réglages enregistrés.</td></tr>
<tr><td><code>[Buzzer] melodie TETRIS</code></td><td>Une mélodie démarre.</td></tr>
</table>
<div class="astuce"><b>Démonstration en 1 minute</b>Régler le réveil sur ON à 07:30, taper <code>2026-12-14 07:29:50</code> : 10 secondes plus tard on voit les chiffres rebondir de 07:29 à 07:30, puis l'alarme sonne. Passer la main devant le capteur (snooze), puis appuyer sur un bouton (annulation).</div>

<h1 style="margin-top:14px">13. Résumé du branchement</h1>
<table>
<tr><th>Module</th><th>Broches du module → NeuroBoard-S3</th><th>Alimentation</th></tr>
<tr><td>Matrice 4 × MAX7219 (carré 2 × 2)</td><td>DIN → GPIO 39 · CLK → GPIO 40 · CS → GPIO 41</td><td><b>5 V</b></td></tr>
<tr><td>Horloge RTC DS1302</td><td>CLK → GPIO 45 · DAT → GPIO 48 · RST → GPIO 47</td><td>3,3 V (+ pile CR2032)</td></tr>
<tr><td>OLED SSD1306 (I2C, adresse 0x3C)</td><td>SDA → GPIO 8 · SCL → GPIO 9</td><td>3,3 V</td></tr>
<tr><td>BTN1</td><td>GPIO 1 et GND (pattes en diagonale)</td><td>– (pull-up interne)</td></tr>
<tr><td>BTN2</td><td>GPIO 2 et GND (pattes en diagonale)</td><td>– (pull-up interne)</td></tr>
<tr><td>Buzzer <b>passif</b></td><td>+ → GPIO 18 · − → GND</td><td>–</td></tr>
<tr><td>HC-SR04</td><td>TRIG → GPIO 13 · ECHO → GPIO 14 (<b>fil direct</b>)</td><td><b>3,3 V</b></td></tr>
</table>
<ul class="lst">
<li><b>Toutes les masses (GND) ensemble.</b> Deux rails séparés : 5 V pour la matrice seulement, 3,3 V pour le reste.</li>
<li><b>HC-SR04 en 3,3 V, sans pont diviseur</b> : alimenté en 3,3 V, sa sortie ECHO ne dépasse pas 3,3 V, ce que l'ESP32-S3 accepte. Testé et fonctionnel.</li>
</ul>
<div class="attn"><b>Si le HC-SR04 est remis en 5 V</b>Il faut alors remettre un pont diviseur sur ECHO (1 kΩ en série puis 2 kΩ vers GND), sinon la broche GPIO 14 peut être abîmée.</div>
<p>Matrice : une seule chaîne de 4 modules, montage « Z » (DIN sur le module en bas à droite). Détails : CABLAGE.md.</p>
</section>

<section class="chap">
<h1>14. Dépannage</h1>
<table>
<tr><th style="width:32%">Symptôme</th><th style="width:34%">Cause probable</th><th>Solution</th></tr>
<tr><td>Rien ne s'allume</td><td>Pas d'alimentation, câble USB « charge seule »</td><td>Changer de câble ou de chargeur ; vérifier dans le moniteur série que <code>Pret.</code> s'affiche.</td></tr>
<tr><td>Matrice noire, OLED allumé</td><td>5 V de la matrice non branché, ou fils sur le connecteur de sortie</td><td>Brancher VCC sur 5 V et les fils sur l'entrée (DIN) du module en bas à droite.</td></tr>
<tr><td>Seule la moitié basse de la matrice s'allume</td><td>Liaison entre les deux moitiés absente ou DOUT/DIN inversés</td><td>Vérifier les 5 fils de liaison (VCC, GND, DOUT→DIN, CS, CLK).</td></tr>
<tr><td>Chiffres mélangés, à l'envers ou en miroir</td><td>Ordre ou sens des modules différent du montage prévu</td><td>Corriger <code>TUILE_X / TUILE_Y / TUILE_ROT180</code> (ou <code>MATRICE_FLIP_LR/UD</code>) dans config.h.</td></tr>
<tr><td>La barre des secondes n'est pas au milieu ou va de droite à gauche</td><td>Ordre des modules faux</td><td>Même solution : elle doit partir du bord gauche, entre heures et minutes.</td></tr>
<tr><td>LEDs allumées au hasard</td><td>DIN et CLK inversés, GND manquant</td><td>Revoir le câblage de la matrice.</td></tr>
<tr><td>Les 4 LEDs du centre ne clignotent plus</td><td>Programme bloqué</td><td>Débrancher/rebrancher l'USB ; regarder le dernier message série.</td></tr>
<tr><td>L'heure est fausse après chaque débranchement</td><td>Pile CR2032 vide ou absente, fil DAT/RST débranché</td><td>Changer la pile, vérifier les fils, puis régler l'heure.</td></tr>
<tr><td>La date est fausse</td><td>La date ne se règle pas dans le menu</td><td>Utiliser la commande série <code>AAAA-MM-JJ HH:MM:SS</code>.</td></tr>
<tr><td>OLED vide</td><td>SDA/SCL inversés, VCC/GND débranché</td><td>Vérifier SDA → 8 et SCL → 9 ; l'écran revient tout seul quand il est bien branché.</td></tr>
<tr><td>Le réveil ne sonne pas</td><td>Réveil sur OFF (pas de pixel haut-gauche), mauvaise heure de réveil, format 12 h mal lu (AM/PM)</td><td>Vérifier l'écran principal de l'OLED. Tester avec la commande <code>sonner</code>.</td></tr>
<tr><td>Le buzzer est muet</td><td>Buzzer actif au lieu de passif, ou branché à l'envers</td><td>Utiliser un buzzer <b>passif</b>, patte + sur GPIO 18.</td></tr>
<tr><td>La main ne déclenche pas le snooze</td><td>Main trop loin ou trop près de l'objet de référence ; HC-SR04 mal branché (« -1 » dans le moniteur)</td><td>Approcher la main à moins de 10 cm. Vérifier TRIG 13 / ECHO 14 / 3,3 V. Tester avec le programme <code>debug_ultrason</code>.</td></tr>
<tr><td>Snooze déclenché sans la main</td><td>Objet ou personne qui passe devant le capteur, capteur instable</td><td>Dégager l'avant du capteur. Regarder les distances <code>[HC-SR04] d = …</code> pendant la sonnerie.</td></tr>
<tr><td>Un bouton ne fait rien</td><td>Pattes du même côté (toujours reliées entre elles)</td><td>Brancher deux pattes en diagonale.</td></tr>
<tr><td>Le menu s'est fermé tout seul</td><td>30 s sans appui</td><td>Normal : les réglages ont été enregistrés. Rouvrir avec BTN1.</td></tr>
</table>
</section>

<section class="chap">
<h1>15. Caractéristiques techniques</h1>
<table>
<tr><td>Carte</td><td>NeuroBoard-S3 (microcontrôleur ESP32-S3), firmware DigiWake v1.3</td></tr>
<tr><td>Alimentation</td><td>5 V par USB, chargeur 1 A minimum conseillé</td></tr>
<tr><td>Affichage principal</td><td>Matrice 16 × 16 LEDs rouges (4 × MAX7219 8 × 8), chiffres 5 × 7, environ 60 images/s, rafraîchie uniquement quand l'image change (pas de scintillement)</td></tr>
<tr><td>Affichage secondaire</td><td>OLED SSD1306 128 × 64, I2C 0x3C, branchable à chaud</td></tr>
<tr><td>Horloge</td><td>DS1302 avec pile CR2032, lue 50 fois par seconde</td></tr>
<tr><td>Formats</td><td>24 h ou 12 h AM/PM</td></tr>
<tr><td>Réveil</td><td>1 heure de réveil quotidienne, ON/OFF, 5 mélodies de moins de 10 s rejouées toutes les 10 s</td></tr>
<tr><td>Snooze</td><td>Sans contact (HC-SR04), 1 à 30 min, illimité</td></tr>
<tr><td>Boutons</td><td>2, anti-rebond 30 ms, appui long 0,8 s, répétition 0,15 s</td></tr>
<tr><td>Menu</td><td>8 réglages, fermeture automatique après 30 s</td></tr>
<tr><td>Sauvegarde</td><td>Réglages en mémoire Flash, heure dans la RTC</td></tr>
<tr><td>Luminosité</td><td>5/15 le jour, 0/15 la nuit (22 h – 7 h), 10/15 pendant l'alarme</td></tr>
</table>

<h1 style="margin-top:26px">Aide-mémoire</h1>
<table style="font-size:10pt">
<tr><th style="width:38%">Je veux…</th><th>Je fais…</th></tr>
<tr><td>Activer / désactiver le réveil</td><td><span class="k b2">BTN2</span> court (bip aigu = ON, bip grave = OFF)</td></tr>
<tr><td>Régler l'heure</td><td><span class="k b1">BTN1</span>, puis <span class="k b2">BTN2</span> pour les heures, <span class="k b1">BTN1</span>, <span class="k b2">BTN2</span> pour les minutes, puis <span class="k b1">BTN1</span> long</td></tr>
<tr><td>Régler l'heure du réveil</td><td><span class="k b1">BTN1</span> ×3, <span class="k b2">BTN2</span> (heure), <span class="k b1">BTN1</span>, <span class="k b2">BTN2</span> (minutes), <span class="k b1">BTN1</span> long</td></tr>
<tr><td>Changer la sonnerie</td><td><span class="k b1">BTN1</span> ×7, <span class="k b2">BTN2</span> jusqu'à la mélodie voulue, <span class="k b1">BTN1</span> long</td></tr>
<tr><td>Changer le snooze</td><td><span class="k b1">BTN1</span> ×8, <span class="k b2">BTN2</span>, <span class="k b1">BTN1</span> (court ou long)</td></tr>
<tr><td>Dormir 5 minutes de plus</td><td>Main devant le capteur pendant la sonnerie</td></tr>
<tr><td>Arrêter la sonnerie</td><td>N'importe quel bouton</td></tr>
<tr><td>Annuler un snooze en attente</td><td>N'importe quel bouton</td></tr>
<tr><td>Savoir si le réveil est actif</td><td>Pixel en haut à gauche de la matrice, ou « REVEIL ON » sur l'OLED</td></tr>
</table>
</section>
</body></html>'''

open('/home/user/notice/notice.html', 'w').write(html)
print('ok', len(html))
