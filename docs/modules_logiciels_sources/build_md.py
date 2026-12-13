"""
build_md.py - Même contenu que le PDF, en Markdown.
    python3 build_md.py <fichier.md> <chemin des images depuis le .md>
ex. : python3 build_md.py ../modules_logiciels.md algorigrammes
"""
import sys
sys.dont_write_bytecode = True
from contenu import TOUS

sortie, img = sys.argv[1], sys.argv[2].rstrip("/")
L = []
w = L.append

w("# DigiWake – Modules logiciels (soutenance 2)\n")
w("Réveil sur NeuroBoard-S3 (ESP32-S3) · firmware v1.3 · ECE ING1, électronique numérique\n")
w("Pour chaque module logiciel : **algorigramme** (symboles ISO 5807, fidèle au code), **protocole de test unitaire** "
  "(objectif, matériel, procédure, critères) et **preuves de test** (résultat obtenu, validé ou non). "
  "Chaque module a son programme de test PlatformIO (`src/tests/`) qui appelle les vraies fonctions du module "
  "et écrit `OK` / `ECHEC` sur le moniteur série, puis `MODULE VALIDE` ou `MODULE NON VALIDE`.\n")

w("## Sommaire\n")
w("| # | Module | Fichiers | Tests | Programme de test |\n|---|---|---|---|---|")
for i, m in enumerate(TOUS):
    w(f"| {i+1} | [{m['titre']}](#module-{m['id']}) | `{m['fichiers'].replace('src/', '')}` | {len(m['tests'])} | `{m['env']}` |")
w("\nLe module `melodies.h` ne contient que des données (5 tableaux constants de notes) : il est testé avec le buzzer (T2 et T3).\n")

w("## Symboles des algorigrammes (ISO 5807)\n")
w("| Symbole | Signification |\n|---|---|")
for s, t in [("Rectangle arrondi (bleu)", "Début, fin ou retour d'une fonction"),
             ("Rectangle", "Traitement : calcul, affectation"),
             ("Rectangle à doubles côtés (violet)", "Sous-programme : appel d'une autre fonction"),
             ("Parallélogramme (vert)", "Entrée / sortie : broche, bus I2C / SPI, moniteur série"),
             ("Losange (jaune)", "Décision : une sortie Oui, une sortie Non")]:
    w(f"| {s} | {t} |")
w(f"\nLa version détaillée (18 algorigrammes, un par fonction) est dans [`{img}/detailles/`]({img}/detailles/).\n")

w("## Lancer un test unitaire\n")
w("1. Ouvrir le dossier du firmware dans VS Code (PlatformIO).\n"
  "2. Dans la barre du bas, choisir l'environnement, par exemple `env:test_horloge`.\n"
  "3. Upload (→), puis Monitor (prise). En ligne de commande : `pio run -e test_horloge -t upload` puis `pio device monitor`.\n"
  "4. Suivre les consignes du moniteur série, faire une capture du bilan.\n"
  "5. Remettre `env:NeuroBoardS3` pour reprogrammer le réveil.\n")
w("Exemple de sortie :\n")
w("```text\n==================================================\n DigiWake - TEST UNITAIRE : MATRICE (4 x MAX7219, 16x16)\n"
  " Module teste : matrice.cpp   (firmware v1.3)\n==================================================\n"
  "[T1] A VERIFIER A L'OEIL : les 256 LEDs sont allumees pendant 3 s (aucune eteinte)\n"
  "[T2] Chiffres 0 a 9 dans les 4 cases .............. OK   (0 pixel(s) faux sur 10 x 4 x 35)\n"
  "[T3] Barre des secondes (7 valeurs) ............... OK\n"
  "[T4] Indicateurs reveil (0,0) et PM (15,0) ........ OK\n"
  "[T5] matriceRafraichir() < 5 ms ................... OK   (pire cas ... us)\n"
  "--------------------------------------------------\n BILAN MATRICE : 4 OK / 0 ECHEC -> MODULE VALIDE\n"
  "--------------------------------------------------\n```\n")
w("Les tests « À VÉRIFIER À L'ŒIL » (LEDs, sons, écran) se valident par une photo, une vidéo ou une capture d'oscilloscope. "
  "Les autres sont vérifiés par le programme lui-même. Un test « Non » n'est pas une faute : dire pourquoi et ce qui a été corrigé.\n")

for i, m in enumerate(TOUS):
    w("---\n")
    w(f'<a id="module-{m["id"]}"></a>\n')
    w(f"## {i+1}. {m['titre']}\n")
    w(f"**Fichiers :** `{m['fichiers']}` · **Exigences :** {m['exig']} · **Programme de test :** `env:{m['env']}`\n")
    w(f"### Rôle\n\n{m['role']}\n")
    w("| Fonction | Rôle |\n|---|---|")
    for f, r in m["fonctions"]:
        w(f"| `{f}` | {r} |")
    w("")
    w("### Algorigramme\n")
    for nom in m["algos"]:
        w(f"![Algorigramme {m['titre']}]({img}/{nom}.png)\n")
    w("### Protocole de test unitaire\n")
    w(f"**Objectif.** {m['objectif']}\n")
    w(f"**Matériel.** {m['materiel']}\n")
    w("**Procédure.**\n")
    for k, x in enumerate(m["etapes"]):
        w(f"{k+1}. {x}")
    w("\n**Critère global.** Le module est validé si tous les tests sont « Oui » "
      "(et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).\n")
    w("### Preuves de test et validation\n")
    w("| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |\n|---|---|---|---|---|")
    for t, v, att in m["tests"]:
        w(f"| **{t}** | {v} | {att} |  | ☐ Oui ☐ Non |")
    w("\n**Preuves à joindre :**\n")
    for x in m["preuves"]:
        w(f"- {x}")
    w("\n**Conclusion :** module ☐ validé ☐ non validé. Remarque : …\n")

w("---\n\n## Synthèse de validation\n")
w("| Module | Nombre de tests | Tests OK / total | Module validé |\n|---|---|---|---|")
for m in TOUS:
    w(f"| {m['titre']} | {len(m['tests'])} |  | ☐ Oui ☐ Non |")
w("")
open(sortie, "w").write("\n".join(L))
print("ecrit", sortie)
