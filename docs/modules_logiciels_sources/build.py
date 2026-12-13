"""
build.py - Génère le dossier « Modules logiciels » (soutenance 2) en HTML,
puis pdf.js le convertit en PDF.
    python3 build.py <dossier_sortie>
Le contenu des protocoles est écrit ci-dessous (MODULES). Les algorigrammes
viennent de algorigrammes.py.
"""
import sys, os, html
sys.dont_write_bytecode = True
from algorigrammes import A

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
e = html.escape

# ---------------------------------------------------------------------------
#  Contenu : un dictionnaire par module
# ---------------------------------------------------------------------------
MODULES = [
  dict(
    id="horloge", titre="Module horloge (RTC DS1302)", fichiers="src/horloge.h, src/horloge.cpp",
    exig="FS1, ET1.1, ET1.3",
    role="Compter le temps. Le DS1302 compte l'heure avec son quartz 32,768 kHz et continue sur sa pile "
         "CR2032 quand la carte est éteinte. Le module cache la bibliothèque RTC (liaison 3 fils) derrière "
         "5 fonctions simples. Dans loop(), l'heure est relue toutes les 20 ms.",
    fonctions=[("horlogeInit()", "démarre la liaison 3 fils, enlève la protection, lance l'oscillateur ; heure de compilation si l'heure est invalide"),
               ("horlogeLire()", "renvoie l'heure actuelle (RtcDateTime)"),
               ("horlogeRegler(t)", "écrit une date et une heure complètes"),
               ("horlogeReglerHeureMinute(h, m)", "change l'heure en gardant la date (menu)"),
               ("horlogeValide()", "vrai si la RTC contient une heure valide")],
    algos=["horloge_init", "horloge_lecture"],
    env="test_horloge",
    objectif="Vérifier que le module lit et écrit correctement l'heure dans le DS1302, que l'heure avance à la bonne vitesse et qu'elle continue à être comptée quand la carte n'est plus alimentée.",
    materiel="NeuroBoard-S3, module DS1302 avec pile CR2032 (CLK 45, DAT 48, RST 47), câble USB, chronomètre (téléphone).",
    etapes=["Choisir l'environnement env:test_horloge, Upload, puis ouvrir le moniteur série (115200 bauds).",
            "Lire les résultats T1, T3, T4 et T5 (le programme remet ensuite l'heure d'origine).",
            "Laisser tourner 10 s (l'heure s'affiche chaque seconde), puis débrancher l'USB et lancer le chronomètre.",
            "Après environ 60 s, rebrancher et rouvrir le moniteur : lire T2 et comparer avec le chronomètre."],
    tests=[("T1", "horlogeInit() puis horlogeValide()", "« OK », heure lue cohérente"),
           ("T2", "Comptage pendant une coupure de l'alimentation", "durée comptée par la RTC = durée chronométrée à ± 2 s"),
           ("T3", "Précision sur 10 s (comparée à millis())", "10 000 ms ± 200 ms"),
           ("T4", "Écriture 2026-12-31 23:59:58 puis relecture", "valeur relue identique (± 1 s)"),
           ("T5", "Passage de minuit et du nouvel an", "3 s plus tard : 2027-01-01 00:00:00 à 00:00:02")],
    preuves=["Capture du moniteur série de la 1re exécution (T1, T3, T4, T5 et le BILAN).",
             "Capture du moniteur série après la coupure (ligne T2) + photo ou capture du chronomètre.",
             "Photo du montage RTC branché."]),

  dict(
    id="matrice", titre="Module matrice (4 × MAX7219 en carré 16 × 16)", fichiers="src/matrice.h, src/matrice.cpp",
    exig="FS2, ET2.1 à ET2.3, ET3.1",
    role="Afficher l'heure : heures en haut, minutes en bas (chiffres 5 × 7), barre des secondes sur les 2 lignes "
         "du milieu, battement des 4 LEDs centrales, indicateurs réveil et PM. Le module dessine d'abord dans une "
         "image 16 × 16 en mémoire, puis la convertit pour les 4 modules chaînés et ne l'envoie que si elle a changé "
         "(pas de scintillement). Quand un chiffre change, l'ancien tombe et le nouveau rebondit (ressort amorti).",
    fonctions=[("matriceInit()", "initialise les 4 MAX7219 (SPI logiciel DIN 39, CLK 40, CS 41)"),
               ("matriceAfficher(a)", "mémorise ce qu'il faut afficher et lance les animations des chiffres qui changent"),
               ("matriceRafraichir()", "dessine l'image et l'envoie (appelée toutes les 15 ms)"),
               ("matriceLuminosite(n)", "intensité 0 à 15 (faible la nuit)"),
               ("matriceReinit()", "renvoie la configuration des MAX7219 toutes les 2 s (auto-réparation)"),
               ("matriceTest(on)", "allume toutes les LEDs (mode test du MAX7219)"),
               ("matriceImage()", "donne l'image 16 × 16 actuelle (utilisée par le test)")],
    algos=["matrice_afficher", "matrice_rafraichir"],
    env="test_matrice",
    objectif="Vérifier que le module allume les bonnes LEDs : chiffres, barre des secondes et indicateurs, que l'image est envoyée rapidement, et que l'animation est fluide.",
    materiel="NeuroBoard-S3, 4 matrices MAX7219 en carré (alimentation 5 V), câble USB, téléphone pour filmer.",
    etapes=["Choisir env:test_matrice, Upload, ouvrir le moniteur série.",
            "Pendant 3 s toutes les LEDs s'allument (T1) : vérifier qu'aucune n'est éteinte.",
            "Le programme compare automatiquement l'image dessinée avec la police de référence (T2), compte les LEDs "
            "de la barre pour 7 valeurs de secondes (T3), vérifie les indicateurs (T4) et chronomètre l'envoi (T5).",
            "Il affiche ensuite l'image 16 × 16 en texte (#) sur le moniteur, puis une démonstration accélérée "
            "12:58:50 → 13:00 en boucle (T6) : filmer la matrice."],
    tests=[("T1", "Les 256 LEDs s'allument", "aucune LED éteinte (à l'œil)"),
           ("T2", "Chiffres 0 à 9 dans les 4 cases", "0 pixel faux sur 1 400"),
           ("T3", "Barre des secondes pour 0, 1, 14, 29, 30, 45, 59 s", "nombre de LEDs = attendu pour les 7 valeurs"),
           ("T4", "Indicateur réveil (coin haut-gauche) et PM (coin haut-droit)", "éteints puis allumés"),
           ("T5", "Durée de matriceRafraichir() avec envoi complet", "< 5 ms"),
           ("T6", "Démonstration 12:58:50 → 13:00", "barre qui avance, 4 LEDs qui battent, chiffres qui rebondissent")],
    preuves=["Capture du moniteur série avec T2 à T5, l'image en # et le BILAN.",
             "Photo de la matrice toute allumée (T1).",
             "Courte vidéo (10 s) de la démonstration T6."]),

  dict(
    id="boutons", titre="Module boutons (BTN1, BTN2)", fichiers="src/boutons.h, src/boutons.cpp",
    exig="FS3",
    role="Lire les 2 boutons de réglage (câblés vers GND, pull-up interne) sans être gêné par les rebonds, et "
         "reconnaître le type d'appui : court (relâché avant 800 ms), long (800 ms, une seule fois) et répété "
         "(toutes les 150 ms tant que le bouton reste enfoncé, pour faire défiler vite une valeur).",
    fonctions=[("boutonsInit()", "met GPIO 1 et GPIO 2 en entrée avec pull-up"),
               ("boutonLire(b)", "à appeler à chaque tour : renvoie AUCUN, COURT, LONG ou REPETE"),
               ("boutonAppuye(b)", "état stable du bouton (après anti-rebond)")],
    algos=["boutons_lire"],
    env="test_boutons",
    objectif="Vérifier que chaque appui donne exactement un événement malgré les rebonds, et que les durées 30 ms / 800 ms / 150 ms sont respectées.",
    materiel="NeuroBoard-S3, BTN1 sur GPIO 1, BTN2 sur GPIO 2 (vers GND), câble USB.",
    etapes=["Choisir env:test_boutons, Upload, ouvrir le moniteur série.",
            "Suivre les consignes affichées : 5 appuis brefs sur BTN1, puis BTN1 maintenu 2 s, puis la même chose avec BTN2.",
            "Chaque événement s'affiche avec son heure en ms ; le programme vérifie tout seul les nombres et les durées.",
            "Le nombre de « fronts bruts » affiché montre les rebonds réellement présents sur la broche."],
    tests=[("T0", "Entrées au repos", "GPIO 1 et GPIO 2 à 1 (pull-up)"),
           ("T1", "BTN1 : 5 appuis brefs", "exactement 5 COURT, aucun LONG"),
           ("T2", "BTN1 maintenu 2 s", "1 LONG entre 800 et 840 ms, puis REPETE toutes les 150 ms (145 à 160 ms)"),
           ("T3", "BTN2 : 5 appuis brefs", "exactement 5 COURT, aucun LONG"),
           ("T4", "BTN2 maintenu 2 s", "1 LONG entre 800 et 840 ms, puis REPETE toutes les 150 ms")],
    preuves=["Capture du moniteur série complet (événements horodatés + lignes T0 à T4 + BILAN).",
             "Relever dans la capture le nombre de fronts bruts : s'il est supérieur à 10 pour 5 appuis, il y avait des rebonds et ils ont été filtrés."]),

  dict(
    id="oled", titre="Module écran OLED (SSD1306 128 × 64, I2C)", fichiers="src/oled.h, src/oled.cpp",
    exig="FS5, ET3.2, ET5.1, ET5.2",
    role="Afficher le menu des réglages et l'état du réveil. Pilote écrit à la main avec Wire : le texte est dessiné "
         "dans un buffer de 1024 octets (128 colonnes × 8 pages), puis envoyé d'un coup par paquets de 16 octets. "
         "L'écran peut être débranché et rebranché à chaud : le réveil continue et l'écran est réinitialisé.",
    fonctions=[("oledInit()", "démarre l'I2C (SDA 8, SCL 9, 400 kHz) et configure l'écran ; faux s'il ne répond pas"),
               ("oledSurveiller(t)", "1 fois par seconde : détecte un débranchement / rebranchement"),
               ("oledEffacer(), oledTexte(), oledTexteGrand(), oledInverserPage()", "dessinent dans le buffer"),
               ("oledEnvoyer()", "envoie le buffer à l'écran")],
    algos=["oled_init", "oled_envoyer", "oled_surveiller"],
    env="test_oled",
    objectif="Vérifier que l'écran répond, que l'image complète est transmise sans erreur et assez vite, que les textes sont lisibles et que le branchement à chaud fonctionne.",
    materiel="NeuroBoard-S3, OLED SSD1306 (VCC 3,3 V, SDA 8, SCL 9), câble USB, téléphone pour les photos.",
    etapes=["Choisir env:test_oled, Upload, ouvrir le moniteur série.",
            "Lire T1 (avec la liste des adresses I2C trouvées) et T2 (durée d'envoi).",
            "Regarder les 4 mires de 3 s (T3) et les photographier.",
            "T4 : débrancher le fil VCC de l'OLED, attendre le message « débranché », le rebrancher : le compteur "
            "doit réapparaître et T4 s'affiche OK."],
    tests=[("T1", "oledInit() et scan du bus I2C", "écran trouvé en 0x3C"),
           ("T2", "Envoi d'une image complète (1024 octets)", "< 50 ms et aucune erreur I2C"),
           ("T3", "Mires : texte, menu avec ligne inversée, tout blanc, effacé", "textes nets, aucun pixel mort (à l'œil)"),
           ("T4", "Débranchement puis rebranchement du VCC", "« débranché » puis « rebranché », l'affichage revient")],
    preuves=["Capture du moniteur série (T1, T2, T4 et BILAN).",
             "Photos de la mire texte, de la mire menu et de l'écran tout blanc.",
             "Photo ou vidéo de l'écran qui revient après le rebranchement (T4)."]),

  dict(
    id="buzzer", titre="Module buzzer et mélodies", fichiers="src/buzzer.h, src/buzzer.cpp, src/melodies.h",
    exig="FS4, ET3.6, ET4.1 à ET4.6",
    role="Jouer la mélodie du réveil sur le buzzer passif avec ledcWriteTone() (PWM du périphérique LEDC, GPIO 18). "
         "Le lecteur n'est pas bloquant : buzzerMettreAJour() est appelée à chaque tour de loop() et change de note "
         "au bon moment, ce qui permet d'arrêter l'alarme à tout moment. La mélodie recommence toutes les 10 s. "
         "Les 5 mélodies sont des tableaux const {fréquence, durée} rangés en mémoire Flash (melodies.h).",
    fonctions=[("buzzerInit()", "associe GPIO 18 au canal LEDC 0"),
               ("buzzerDemarrer(n)", "lance la mélodie n en boucle (cycle de 10 s)"),
               ("buzzerMettreAJour()", "fait avancer la mélodie (à appeler très souvent)"),
               ("buzzerArreter()", "silence immédiat"),
               ("buzzerBip(f, ms)", "bip court de confirmation (réveil ON / OFF)")],
    algos=["buzzer_maj", "buzzer_demarrer"],
    env="test_buzzer",
    objectif="Vérifier la fréquence produite, la durée des mélodies (< 10 s), leur rangement en Flash, la lecture non bloquante, la relance toutes les 10 s et l'arrêt immédiat.",
    materiel="NeuroBoard-S3, buzzer passif sur GPIO 18, oscilloscope (sonde sur GPIO 18, masse sur GND), câble USB.",
    etapes=["Brancher l'oscilloscope sur GPIO 18. Choisir env:test_buzzer, Upload, ouvrir le moniteur série.",
            "T1 : 4 notes de 2 s (262, 440, 880, 1760 Hz) : mesurer la fréquence à l'oscilloscope et faire une capture pour 440 Hz.",
            "T2 et T3 sont automatiques (durées et adresses mémoire des mélodies).",
            "T4 : les 5 mélodies sont jouées 10,3 s chacune ; le programme mesure le pire temps d'appel de "
            "buzzerMettreAJour() et vérifie la relance de la 1re note à 10 s.",
            "Pour la preuve de la relance, faire une capture oscilloscope en base de temps lente (1 s/div) sur 12 s.",
            "T5 : arrêt."],
    tests=[("T1", "Fréquence mesurée pour 262, 440, 880, 1760 Hz", "écart < 2 % (à l'oscilloscope)"),
           ("T2", "Durée de chaque mélodie", "< 10 s pour les 5 (6,4 s à 9,6 s attendus)"),
           ("T3", "Adresse mémoire des mélodies", "entre 0x3C000000 et 0x3DFFFFFF (Flash)"),
           ("T4a", "Temps d'exécution de buzzerMettreAJour()", "< 1 ms (non bloquant)"),
           ("T4b", "Relance de la mélodie au bout de 10 s", "silence juste avant 10 s, 1re note juste après"),
           ("T5", "buzzerArreter()", "son coupé (rapport cyclique 0)")],
    preuves=["Capture oscilloscope du signal à 440 Hz (fréquence affichée par l'oscilloscope).",
             "Capture oscilloscope sur 12 s montrant la mélodie puis sa relance à 10 s.",
             "Capture du moniteur série (tableau des durées, adresses, T4, BILAN).",
             "Optionnel : vidéo avec le son d'une mélodie."]),

  dict(
    id="ultrason", titre="Module capteur à ultrasons (HC-SR04)", fichiers="src/ultrason.h, src/ultrason.cpp",
    exig="FS6, ET6.1, ET6.2",
    role="Détecter la main devant le réveil pendant l'alarme (snooze). Une mesure = impulsion de 10 µs sur TRIG, "
         "puis durée de l'écho sur ECHO : d (cm) = durée (µs) × 0,034 / 2. Juste avant de sonner, on mesure une distance "
         "de référence (médiane de 5 mesures). Pendant l'alarme, 2 mesures de suite nettement plus courtes que la "
         "référence (8 cm ou 20 % de moins), ou à moins de 10 cm, signifient qu'une main est passée.",
    fonctions=[("ultrasonInit()", "TRIG 13 en sortie, ECHO 14 en entrée"),
               ("ultrasonMesurerCm()", "une mesure en cm, −1 si pas d'écho (timeout 25 ms)"),
               ("ultrasonCalibrer()", "mesure la distance de référence (médiane de 5)"),
               ("ultrasonMainDetectee()", "vrai si une main est détectée (1 mesure toutes les 60 ms)")],
    algos=["ultrason_mesure", "ultrason_calibrer", "ultrason_detection"],
    env="test_ultrason",
    objectif="Vérifier le câblage, la précision des distances mesurées, que la mesure ne bloque jamais longtemps le programme, et que la main est détectée sans fausse détection.",
    materiel="NeuroBoard-S3, HC-SR04 alimenté en 3,3 V (TRIG 13, ECHO 14), règle ou mètre, un carton plat comme obstacle, câble USB.",
    etapes=["Choisir env:test_ultrason, Upload, ouvrir le moniteur série : T1 s'affiche.",
            "Poser le carton à 10 cm mesurés à la règle et taper « m 10 ». Recommencer à 20, 50 et 100 cm (T2).",
            "Tourner le capteur vers le plafond ou le vide et taper « v » (T3).",
            "Taper « d », ne rien bouger pendant 3 s, puis passer la main devant le capteur quand le message le demande (T4).",
            "Taper « b » pour le bilan. (Le programme debug_ultrason reste disponible pour voir la distance en continu.)"],
    tests=[("T1", "ECHO au repos", "ECHO = 0"),
           ("T2", "Distances réelles 10, 20, 50 et 100 cm (20 mesures chacune)", "moyenne à ± 1,5 cm, au moins 90 % de mesures valides"),
           ("T3", "Durée d'une mesure sans écho", "< 30 ms"),
           ("T4", "Détection de la main", "détectée après la consigne, aucune fausse détection pendant les 3 s d'attente")],
    preuves=["Capture du moniteur série avec les 4 lignes T2 (moyenne, min, max), T3, T4 et le BILAN.",
             "Photo du montage avec le carton et la règle (une des distances).",
             "Optionnel : capture oscilloscope TRIG (10 µs) + ECHO."]),

  dict(
    id="reglages", titre="Module réglages (sauvegarde en Flash)", fichiers="src/reglages.h, src/reglages.cpp",
    exig="conservation des réglages (ET3.x)",
    role="Garder les réglages de l'utilisateur (heure et minute du réveil, réveil ON/OFF, format 24 h / 12 h, "
         "mélodie, durée du snooze) après une coupure de courant. On utilise la bibliothèque Preferences (NVS de "
         "l'ESP32-S3, en Flash). À la lecture, une valeur incohérente est remplacée par la valeur par défaut.",
    fonctions=[("reglagesCharger()", "lit la Flash (valeurs par défaut si vide) et corrige les valeurs hors limites"),
               ("reglagesSauvegarder()", "écrit les 6 réglages en Flash")],
    algos=["reglages"],
    env="test_reglages",
    objectif="Vérifier que les réglages écrits sont relus à l'identique, que des valeurs incohérentes sont corrigées, et que les réglages survivent à une coupure d'alimentation.",
    materiel="NeuroBoard-S3 seule, câble USB.",
    etapes=["Choisir env:test_reglages, Upload, ouvrir le moniteur série : T1, T2 et T3 s'affichent.",
            "Débrancher l'USB 10 s, rebrancher, rouvrir le moniteur : T4 s'affiche.",
            "Le programme remet ensuite les réglages d'origine de l'utilisateur."],
    tests=[("T1", "Lecture des réglages actuels", "valeurs dans les plages autorisées"),
           ("T2", "Écriture de 21:45 / ON / 12 h / mélodie 3 / snooze 17 puis relecture", "valeurs relues identiques"),
           ("T3", "Valeurs incohérentes en Flash (99 h, 77 min, snooze 0)", "corrigées en 7 h, 0 min, 5 min"),
           ("T4", "Relecture après une coupure d'alimentation", "valeurs d'essai toujours présentes")],
    preuves=["Capture du moniteur série de la 1re partie (T1 à T3).",
             "Capture du moniteur série après la coupure (T4 et réglages d'origine remis)."]),
]

# Le module « logique générale » est testé avec le vrai firmware (commandes série)
MAIN = dict(
    id="main", titre="Logique générale du réveil (machine à états)", fichiers="src/main.cpp",
    exig="EF1 à EF6, ET3.x, ET6.2 à ET6.4",
    role="Relier les modules. Le réveil est toujours dans un de ces 3 modes : HORLOGE (affichage de l'heure), "
         "MENU (réglages) ou ALARME (sonnerie). loop() ne contient aucune attente : à chaque tour elle lit les "
         "commandes série, les boutons, la RTC (toutes les 20 ms), surveille la main pendant l'alarme, fait "
         "avancer la mélodie et rafraîchit les écrans. verifierAlarme() décide de sonner à chaque nouvelle minute.",
    fonctions=[("setup()", "initialise les modules dans l'ordre (étapes 1/7 à 7/7 affichées)"),
               ("loop()", "boucle principale non bloquante"),
               ("verifierAlarme()", "heure du réveil ou fin du snooze → demarrerAlarme()"),
               ("gererBoutons()", "action des boutons selon le mode"),
               ("snoozer(), arreterAlarme()", "main = snooze, bouton = arrêt définitif"),
               ("gererSerie()", "commandes AAAA-MM-JJ HH:MM:SS, sonner, etat, test")],
    algos=["main_setup", "main_loop", "main_verifier_alarme", "main_gerer_boutons"],
    env="NeuroBoardS3 (firmware complet)",
    objectif="Vérifier, avec tous les modules branchés et le vrai firmware, l'enchaînement des modes : démarrage, réglages, déclenchement de l'alarme, snooze par la main, arrêt par un bouton.",
    materiel="Montage complet, câble USB, moniteur série, téléphone pour filmer.",
    etapes=["Choisir env:NeuroBoardS3, Upload, ouvrir le moniteur série.",
            "Taper « etat », puis régler l'heure 1 minute avant le réveil, par ex. « 2026-12-14 06:59:50 » "
            "(réveil réglé à 07:00 et ON dans le menu).",
            "Attendre la sonnerie, passer la main devant le capteur, attendre la fin du snooze, puis appuyer sur un bouton.",
            "Ouvrir le menu (BTN1), parcourir les 8 réglages, attendre 30 s sans appui."],
    tests=[("T1", "Démarrage", "« [1/7] » à « [7/7] » puis « Pret », l'heure s'affiche chaque seconde"),
           ("T2", "Commande « 2026-12-14 06:59:50 »", "« Heure reglee », la matrice affiche 06:59"),
           ("T3", "Réveil 07:00 ON, heure 06:59:50", "à 07:00:00 « [Alarme] DRING ! », mélodie, chiffres qui clignotent"),
           ("T4", "Main devant le capteur pendant l'alarme", "« main detectee » puis « snooze 5 min -> 07:05 », silence"),
           ("T5", "Fin du snooze", "nouvelle sonnerie à 07:05"),
           ("T6", "Appui sur un bouton pendant l'alarme", "« arret definitif », silence immédiat"),
           ("T7", "BTN1 dans l'affichage de l'heure, puis BTN1 × 8", "les 8 réglages défilent sur l'OLED, retour à l'heure"),
           ("T8", "Menu ouvert, 30 s sans appui", "retour à l'heure et « sauvegardes en Flash »"),
           ("T9", "Commande « sonner », puis BTN2", "alarme immédiate puis arrêt")],
    preuves=["Capture du moniteur série de toute la séquence T1 à T6 (horodatée par les lignes HH:MM:SS).",
             "Vidéo de 30 s : sonnerie, main devant le capteur, silence (T3 et T4).",
             "Photos de l'OLED dans le menu et pendant l'alarme."])

TOUS = MODULES + [MAIN]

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
        out.append(f'<div class="page"><h3>{num_mod}.{m["algos"].index(nom)+1} Algorigramme</h3>{figure(nom, compteur[0])}</div>')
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
    f"<td>{len(m['algos'])}</td><td>{len(m['tests'])}</td><td><code>{e(m['env'])}</code></td></tr>"
    for i, m in enumerate(TOUS))
pages.append(f"""<div class="page"><h2>Organisation du logiciel</h2>
<p>Le firmware est découpé en modules : un fichier <code>.h</code> (ce que le module sait faire) et un fichier
<code>.cpp</code> (comment il le fait) par composant. <code>main.cpp</code> ne contient que la logique du réveil et
appelle les modules. Toutes les broches sont dans <code>include/config.h</code>.</p>
<table><tr><th>#</th><th>Module</th><th>Fichiers</th><th>Algo.</th><th>Tests</th><th>Programme de test</th></tr>{recap}</table>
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
(images PNG et SVG dans <code>docs/algorigrammes/</code>). Programmes de test : <code>src/tests/</code>.</p></div>""")

doc = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>DigiWake - Modules logiciels</title>
<style>{CSS}</style></head><body>{''.join(pages)}</body></html>"""
open(os.path.join(OUT, "modules_logiciels.html"), "w").write(doc)
print("HTML ecrit,", compteur[0], "algorigrammes")
