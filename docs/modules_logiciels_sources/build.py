"""
build.py - Génère le dossier « Modules logiciels » (soutenance 2) en HTML,
puis pdf.js le convertit en PDF.
    python3 build.py <dossier_sortie>
Le contenu des protocoles est dans contenu.py. Les algorigrammes
viennent de algorigrammes.py.
"""
import sys, os, html
sys.dont_write_bytecode = True
from algorigrammes import A

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
e = html.escape

from contenu import MODULES, MAIN, TOUS

# ---------------------------------------------------------------------------
#  Mise en page
# ---------------------------------------------------------------------------
CSS = """
@page { size: A4; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; }
body { font-family: Inter, 'DejaVu Sans', Arial, sans-serif; font-size: 10.2pt; color: #1b1b1b; line-height: 1.42; margin: 0; }
h1 { font-size: 21pt; color: #1f3b63; margin: 0 0 4mm; }
h2 { font-size: 15pt; color: #1f3b63; border-bottom: 2px solid #1f3b63; padding-bottom: 1.5mm; margin: 0 0 3mm; }
h3 { font-size: 11.5pt; color: #1f3b63; margin: 4mm 0 1.5mm; }
p { margin: 1.2mm 0; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
table { border-collapse: collapse; width: 100%; margin: 1.5mm 0 2.5mm; }
th, td { border: 1px solid #9aa7b8; padding: 1.3mm 2mm; vertical-align: top; text-align: left; }
th { background: #e6edf6; color: #1f3b63; font-weight: 700; }
code, .code { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 8.8pt; }
.fig { text-align: center; margin: 2mm 0; page-break-inside: avoid; }
.fig svg { max-width: 100%; height: auto; }
.cap { font-size: 8.8pt; color: #555; text-align: center; margin-top: 1mm; }
.meta { color: #444; font-size: 9.5pt; margin-bottom: 2mm; }
.box { border: 1px solid #c8d3e1; background: #f6f9fc; padding: 2mm 3mm; border-radius: 2mm; margin: 2mm 0; }
.res td.blank { height: 9mm; }
.res td { font-size: 9.2pt; }
.case { white-space: nowrap; }
ol, ul { margin: 1mm 0 1mm 5mm; padding-left: 3mm; }
li { margin: 0.6mm 0; }
.cover { display: flex; flex-direction: column; justify-content: center; height: 250mm; }
.cover .sous { font-size: 13pt; color: #444; }
.leg td { vertical-align: middle; }
.small { font-size: 8.8pt; color: #555; }
.nobreak { page-break-inside: avoid; }
"""

def svg_de(nom, max_h_mm=None):
    svg, W, H = A[nom].svg()
    style = ""
    if max_h_mm:
        style = f' style="max-height:{max_h_mm}mm;width:auto;max-width:100%"'
    return svg.replace("<svg ", f"<svg{style} ", 1), W, H

def figure(nom, num):
    svg, W, H = svg_de(nom)
    # hauteur maxi disponible sur une page : ~240 mm
    largeur_mm = 182
    h_mm = H * largeur_mm / W
    if h_mm > 222:
        svg, W, H = svg_de(nom, 222)
    return (f'<div class="fig">{svg}<div class="cap">Figure {num} : algorigramme {e(A[nom].titre)} '
            f'(fichier image : algorigrammes/{nom}.png)</div></div>')

def legende():
    from algo import Algo
    rows = []
    for kind, nom, sens in [("term", "Début / Fin", "Terminaison : début, fin ou retour d'une fonction"),
                            ("proc", "Traitement", "Calcul, affectation de variable"),
                            ("sub", "Sous-programme", "Appel d'une autre fonction (détaillée dans son propre algorigramme)"),
                            ("io", "Entrée / sortie", "Lecture ou écriture d'une broche, du bus I2C / SPI, du moniteur série"),
                            ("dec", "Décision", "Test : une sortie « Oui », une sortie « Non »")]:
        a = Algo("leg", "")
        a.b("x", kind, nom, 0, 0)
        s, W, H = a.svg()
        s = s.replace("<svg ", f'<svg style="height:15mm;width:auto" ', 1)
        rows.append(f"<tr><td style='width:55mm;text-align:center'>{s}</td><td><b>{nom}</b><br>{sens}</td></tr>")
    return "<table class='leg'>" + "".join(rows) + "</table>"

def table_resultats(m):
    lignes = "".join(
        f"<tr><td class='case'><b>{t}</b></td><td>{e(v)}</td><td>{e(att)}</td><td class='blank'></td>"
        f"<td class='case'>☐ Oui<br>☐ Non</td></tr>"
        for (t, v, att) in m["tests"])
    return ("<table class='res'><tr><th style='width:9mm'>Test</th><th style='width:50mm'>Vérification</th>"
            "<th>Résultat attendu (critère de validation)</th><th style='width:40mm'>Résultat obtenu</th>"
            "<th style='width:15mm'>Validé</th></tr>" + lignes + "</table>")

def section(m, num_mod, compteur):
    out = [f'<div class="page"><h2>{num_mod}. {e(m["titre"])}</h2>',
           f'<div class="meta">Fichiers : <code>{e(m["fichiers"])}</code> · Exigences : {e(m["exig"])} · '
           f'Programme de test : <code>env:{e(m["env"])}</code></div>',
           f'<h3>Rôle du module</h3><p>{e(m["role"])}</p>',
           '<h3>Fonctions du module</h3><table><tr><th style="width:62mm">Fonction</th><th>Rôle</th></tr>' +
           "".join(f"<tr><td><code>{e(f)}</code></td><td>{e(r)}</td></tr>" for f, r in m["fonctions"]) + "</table></div>"]
    for nom in m["algos"]:
        compteur[0] += 1
        out.append(f'<div class="page"><h3>Algorigramme du module</h3>{figure(nom, compteur[0])}</div>')
    out.append('<div class="page">')
    out.append(f'<h3>Protocole de test unitaire</h3>')
    out.append(f'<p><b>Objectif.</b> {e(m["objectif"])}</p>')
    out.append(f'<p><b>Matériel.</b> {e(m["materiel"])}</p>')
    out.append('<p><b>Procédure.</b></p><ol>' + "".join(f"<li>{e(x)}</li>" for x in m["etapes"]) + "</ol>")
    out.append('<p><b>Critère global.</b> Le module est validé si tous les tests sont « Oui » '
               '(et, pour les tests automatiques, si le moniteur série affiche « MODULE VALIDE »).</p>')
    out.append('<h3>Preuves de test et validation</h3>')
    out.append(table_resultats(m))
    out.append('<div class="box"><b>Preuves à joindre :</b><ul>' + "".join(f"<li>{e(x)}</li>" for x in m["preuves"]) + "</ul>"
               '<b>Conclusion :</b> module ☐ validé ☐ non validé — remarque : ..........................................................</div>')
    out.append("</div>")
    return "\n".join(out)

# ---------- pages ----------
pages = []
pages.append(f"""<div class="page cover">
<h1>DigiWake<br>Modules logiciels</h1>
<p class="sous">Soutenance 2 · ECE ING1 · Électronique numérique</p>
<p class="sous">Réveil sur NeuroBoard-S3 (ESP32-S3) · firmware v1.3</p>
<div class="box" style="margin-top:12mm">
Pour chaque module logiciel : <b>algorigramme</b> (symboles ISO 5807, fidèle au code), <b>protocole de test
unitaire</b> (objectif, matériel, procédure, critères) et <b>tableau de preuves</b> (résultat obtenu, validé ou non).
Chaque module a son propre programme de test PlatformIO qui appelle les vraies fonctions du module et écrit
« OK » ou « ECHEC » sur le moniteur série.
</div></div>""")

recap = "".join(
    f"<tr><td>{i+1}</td><td>{e(m['titre'])}</td><td><code>{e(m['fichiers'].replace('src/', ''))}</code></td>"
    f"<td>{len(m['tests'])}</td><td><code>{e(m['env'])}</code></td></tr>"
    for i, m in enumerate(TOUS))
pages.append(f"""<div class="page"><h2>Organisation du logiciel</h2>
<p>Le firmware est découpé en modules : un fichier <code>.h</code> (ce que le module sait faire) et un fichier
<code>.cpp</code> (comment il le fait) par composant. <code>main.cpp</code> ne contient que la logique du réveil et
appelle les modules. Toutes les broches sont dans <code>include/config.h</code>.</p>
<table><tr><th>#</th><th>Module</th><th>Fichiers</th><th>Tests</th><th>Programme de test</th></tr>{recap}</table>
<p class="small">Un algorigramme par module, qui résume le fonctionnement du code. La version détaillée (18 algorigrammes, un par fonction) est dans <code>docs/algorigrammes/detailles/</code>, utile pour répondre aux questions.</p>
<p class="small">Le module <code>melodies.h</code> ne contient que des données (5 tableaux constants de notes) : il est testé avec le buzzer (tests T2 et T3).</p>
<h3>Symboles utilisés dans les algorigrammes (norme ISO 5807)</h3>{legende()}
</div>""")

pages.append("""<div class="page"><h2>Lancer un test unitaire</h2>
<p>Chaque programme de test est dans <code>src/tests/</code> et a son environnement PlatformIO. Il compile
<b>uniquement</b> le fichier de test et le module testé : on teste le module seul, avec son vrai code.</p>
<ol>
<li>Ouvrir le dossier du firmware dans VS Code (PlatformIO).</li>
<li>Dans la barre du bas, cliquer sur l'environnement (<code>env:NeuroBoardS3</code>) et choisir par exemple <code>env:test_horloge</code>.</li>
<li>Cliquer sur Upload (→), puis sur Monitor (prise). En ligne de commande :
<code>pio run -e test_horloge -t upload</code> puis <code>pio device monitor</code>.</li>
<li>Suivre les consignes du moniteur série. Faire une capture d'écran du moniteur à la fin (bilan).</li>
<li>Remettre <code>env:NeuroBoardS3</code> pour reprogrammer le réveil.</li>
</ol>
<h3>Ce qu'affiche un test</h3>
<div class="box code" style="white-space:pre;font-size:8.3pt">==================================================
 DigiWake - TEST UNITAIRE : MATRICE (4 x MAX7219, 16x16)
 Module teste : matrice.cpp   (firmware v1.3)
==================================================
[T1] A VERIFIER A L'OEIL : les 256 LEDs sont allumees pendant 3 s (aucune eteinte)
[T2] Chiffres 0 a 9 dans les 4 cases .............. OK   (0 pixel(s) faux sur 10 x 4 x 35)
      s =  0 : ligne 7 =  1 LEDs (attendu  1), ligne 8 =  0 (attendu  0)
      ...
[T3] Barre des secondes (7 valeurs) ............... OK
[T4] Indicateurs reveil (0,0) et PM (15,0) ........ OK
[T5] matriceRafraichir() &lt; 5 ms ................... OK   (pire cas ... us)
--------------------------------------------------
 BILAN MATRICE : 4 OK / 0 ECHEC -&gt; MODULE VALIDE
--------------------------------------------------</div>
<p>Les tests marqués « À VÉRIFIER À L'ŒIL » (LEDs, sons, écran) se valident par une photo, une vidéo ou une capture
d'oscilloscope. Les autres sont vérifiés par le programme lui-même.</p>
<h3>Preuves : comment les présenter</h3>
<ul>
<li>Une capture du moniteur série par module (avec la ligne BILAN), recadrée et lisible.</li>
<li>Les photos / vidéos / captures d'oscilloscope demandées dans chaque module.</li>
<li>Remplir la colonne « Résultat obtenu » avec la valeur mesurée (ex. « 10 006 ms », « 20,3 cm ») et cocher Validé.</li>
<li>Un test « Non » n'est pas une faute : il faut dire pourquoi et ce qui a été corrigé (c'est aussi une preuve de méthode).</li>
</ul></div>""")

compteur = [0]
for i, m in enumerate(TOUS):
    pages.append(section(m, i + 1, compteur))

synth = "".join(
    f"<tr><td>{e(m['titre'])}</td><td>{len(m['tests'])}</td><td class='blank'></td><td class='case'>☐ Oui ☐ Non</td></tr>"
    for m in TOUS)
pages.append(f"""<div class="page"><h2>Synthèse de validation des modules</h2>
<table class="res"><tr><th>Module</th><th>Nb de tests</th><th style="width:45mm">Tests OK / total</th><th>Module validé</th></tr>{synth}</table>
<p class="small">Algorigrammes générés à partir de <code>docs/modules_logiciels_sources/algorigrammes.py</code>
(images PNG et SVG dans <code>docs/algorigrammes/</code>, version détaillée dans <code>docs/algorigrammes/detailles/</code>). Programmes de test : <code>src/tests/</code>.</p></div>""")

doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>DigiWake - Modules logiciels</title>
<style>{CSS}</style></head><body>{''.join(pages)}</body></html>"""
open(os.path.join(OUT, "modules_logiciels.html"), "w").write(doc)
print("HTML ecrit,", compteur[0], "algorigrammes")
