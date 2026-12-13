"""
algorigrammes.py - Un algorigramme simple par module (version présentée en soutenance).
Chaque algorigramme résume fidèlement le code du firmware v1.3. La version détaillée,
fonction par fonction, est dans algorigrammes_detailles.py.
"""
from algo import Algo

O, N = "Oui", "Non"
A = {}


def ajouter(a):
    A[a.nom] = a
    return a


# ---------------- HORLOGE ----------------
a = ajouter(Algo("horloge", "Module horloge : RTC DS1302 (horloge.cpp)"))
a.b("s", "term", "Début", 0, 0)
a.b("a", "sub", "Démarrer la RTC (liaison 3 fils),\nlancer son oscillateur", 0, 1)
a.b("d1", "dec", "Heure valide ?", 0, 2.1)
a.b("p1", "io", "Écrire l'heure\nde compilation", 1, 3.1)
a.b("w", "proc", "Attendre 20 ms (sans bloquer)", 0, 4.1)
a.b("b", "io", "Lire l'heure dans la RTC", 0, 5)
a.b("d2", "dec", "Nouvelle\nseconde ?", 0, 6)
a.b("c", "io", "Afficher HH:MM:SS\n(moniteur série)", 1, 7)
a.b("v", "sub", "Vérifier l'heure du réveil", 0, 8)
a.f("s", "a").f("a", "d1").f("d1", "p1", N, "r").f("d1", "w", O).f("p1", "w")
a.f("w", "b").f("b", "d2").f("d2", "c", O, "r").f("d2", "v", N).f("c", "v")
a.f("v", "w", None, "l", via=-0.8, enter="l")

# ---------------- MATRICE ----------------
a = ajouter(Algo("matrice", "Module matrice : affichage 16×16 sur 4 MAX7219 (matrice.cpp)", colw=280))
a.b("s", "term", "Début (toutes les 15 ms)", 0, 0)
a.b("a", "proc", "Dessiner l'heure dans l'image 16×16 :\nheures en haut, minutes en bas", 0, 1)
a.b("d1", "dec", "Un chiffre\na changé ?", 0, 2.1)
a.b("p1", "proc", "Animation : l'ancien tombe,\nle nouveau rebondit", 1, 3.1)
a.b("b", "proc", "Ajouter la barre des secondes,\nles 4 LEDs centrales et\nles indicateurs réveil / PM", 0, 4.2)
a.b("d2", "dec", "Image différente\nde la précédente ?", 0, 5.4)
a.b("c", "io", "Envoyer l'image aux\n4 MAX7219 (SPI)", 0, 6.6)
a.b("f", "term", "Fin", 0, 7.6)
a.f("s", "a").f("a", "d1").f("d1", "p1", O, "r").f("d1", "b", N).f("p1", "b").f("b", "d2")
a.f("d2", "c", O).f("c", "f").f("d2", "f", N, "r", via=1)

# ---------------- BOUTONS ----------------
a = ajouter(Algo("boutons", "Module boutons : anti-rebond et type d'appui (boutons.cpp)", colw=260))
a.b("s", "term", "Début (à chaque tour de loop)", 0, 0)
a.b("a", "io", "Lire la broche\n(0 = appuyé, pull-up)", 0, 1)
a.b("d1", "dec", "Changement stable\ndepuis 30 ms ?", 0, 2.1)
a.b("d2", "dec", "Relâché avant\n800 ms ?", 1, 3.1)
a.b("rc", "term", "Retour COURT", 2.05, 3.1)
a.b("d3", "dec", "Maintenu\n≥ 800 ms ?", 0, 4.4)
a.b("d4", "dec", "1re fois ?", 0, 5.6)
a.b("rl", "term", "Retour LONG", 1, 5.6)
a.b("d5", "dec", "150 ms depuis le\ndernier événement ?", 0, 6.8)
a.b("rr", "term", "Retour RÉPÉTÉ", 1, 6.8)
a.b("ra", "term", "Retour AUCUN", 0, 8)
a.f("s", "a").f("a", "d1").f("d1", "d2", O, "r").f("d1", "d3", N)
a.f("d2", "rc", O, "r", enter="l").f("d2", "d3", N)
a.f("d3", "d4", O).f("d3", "ra", N, "l", via=-0.8, enter="l")
a.f("d4", "rl", O, "r", enter="l").f("d4", "d5", N)
a.f("d5", "rr", O, "r", enter="l").f("d5", "ra", N)

# ---------------- OLED ----------------
a = ajouter(Algo("oled", "Module écran OLED : SSD1306 en I2C (oled.cpp)", colw=270))
a.b("s", "term", "Début", 0, 0)
a.b("a", "sub", "Démarrer l'I2C\n(SDA 8, SCL 9, 400 kHz)", 0, 1)
a.b("d1", "dec", "L'écran répond\nen 0x3C ?", 0, 2.1)
a.b("p1", "io", "Message « OLED absent »", 1, 3.1)
a.b("b", "sub", "Initialiser le SSD1306", 0, 3.1)
a.b("c", "proc", "Dessiner le texte dans le buffer\n(128 × 64 = 1024 octets)", 0, 4.3)
a.b("e", "io", "Envoyer le buffer par I2C", 0, 5.4)
a.b("d2", "dec", "Écran rebranché ?\n(test 1 fois / s)", 0, 6.5)
a.b("g", "sub", "Réinitialiser l'écran", 1, 7.5)
a.f("s", "a").f("a", "d1").f("d1", "p1", N, "r").f("d1", "b", O).f("b", "c").f("p1", "c")
a.f("c", "e").f("e", "d2").f("d2", "g", O, "r")
a.f("d2", "c", N, "l", via=-0.8, enter="l").f("g", "c", None, "r", via=1.75, enter="r")

# ---------------- BUZZER ----------------
a = ajouter(Algo("buzzer", "Module buzzer : mélodie non bloquante (buzzer.cpp + melodies.h)", colw=270))
a.b("s", "term", "Début (à chaque tour de loop)", 0, 0)
a.b("d0", "dec", "Alarme en\ncours ?", 0, 1)
a.b("d1", "dec", "10 s depuis le\ndébut de la mélodie ?", 0, 2.2)
a.b("p1", "io", "Rejouer la 1re note\n(ledcWriteTone)", 1, 3.2)
a.b("d2", "dec", "Durée de la note\nécoulée ?", 0, 3.6)
a.b("d3", "dec", "Encore des\nnotes ?", 0, 4.8)
a.b("p2", "io", "Silence jusqu'à\nla fin des 10 s", 1, 5.8)
a.b("p3", "io", "Jouer la note suivante\n(ledcWriteTone)", 0, 6)
a.b("f", "term", "Fin", 0, 7)
a.f("s", "d0").f("d0", "d1", O).f("d1", "p1", O, "r").f("d1", "d2", N)
a.f("d2", "d3", O).f("d3", "p3", O).f("d3", "p2", N, "r").f("p3", "f").f("p2", "f")
a.f("p1", "f", None, "r", via=1.75).f("d0", "f", N, "l", via=-0.8).f("d2", "f", N, "l", via=-0.8)

# ---------------- ULTRASON ----------------
a = ajouter(Algo("ultrason", "Module ultrason : détection de la main pendant l'alarme (ultrason.cpp)", colw=290))
a.b("s", "term", "Début (toutes les 60 ms)", 0, 0)
a.b("a", "io", "Impulsion de 10 µs sur TRIG", 0, 1)
a.b("b", "io", "Mesurer la durée de l'écho\nsur ECHO (max 25 ms)", 0, 2)
a.b("c", "proc", "d = durée × 0,034 / 2 (cm)", 0, 3)
a.b("d1", "dec", "d nettement plus courte que\nla référence, ou < 10 cm ?", 0, 4.2)
a.b("p0", "proc", "compteur = 0", 1, 5.2)
a.b("p1", "proc", "compteur = compteur + 1", 0, 5.4)
a.b("d2", "dec", "compteur ≥ 2 ?\n(2 fois de suite)", 0, 6.5)
a.b("rv", "term", "Retour vrai\n(main → snooze)", 1, 7.5)
a.b("rf", "term", "Retour faux", 0, 7.7)
a.f("s", "a").f("a", "b").f("b", "c").f("c", "d1").f("d1", "p1", O).f("d1", "p0", N, "r")
a.f("p1", "d2").f("d2", "rv", O, "r").f("d2", "rf", N).f("p0", "rf", None, "r", via=1.75)

# ---------------- RÉGLAGES ----------------
a = ajouter(Algo("reglages", "Module réglages : sauvegarde en Flash (reglages.cpp)", colw=250))
a.b("s", "term", "Début du chargement", 0, 0)
a.b("a", "io", "Lire les 6 réglages\ndans la Flash (NVS)", 0, 1)
a.b("d", "dec", "Valeurs dans\nles limites ?", 0, 2.1)
a.b("p", "proc", "Remettre la valeur\npar défaut", 1, 3.1)
a.b("f", "term", "Fin", 0, 4.1)
a.f("s", "a").f("a", "d").f("d", "p", N, "r").f("d", "f", O).f("p", "f")
a.b("s2", "term", "Début de la sauvegarde", 2.2, 0)
a.b("a2", "io", "Écrire les 6 réglages\ndans la Flash (NVS)", 2.2, 1)
a.b("f2", "term", "Fin", 2.2, 2)
a.f("s2", "a2").f("a2", "f2")

# ---------------- LOGIQUE GÉNÉRALE ----------------
a = ajouter(Algo("main", "Logique générale du réveil (main.cpp)", colw=290))
a.b("s", "term", "Début", 0, 0)
a.b("a", "sub", "Initialiser tous les modules\net charger les réglages", 0, 1)
a.b("b", "sub", "Lire les boutons (menu des réglages)\net le moniteur série", 0, 2)
a.b("c", "sub", "Lire l'heure (RTC)", 0, 3)
a.b("d1", "dec", "Heure du réveil\n(ou fin du snooze) ?", 0, 4.1)
a.b("p1", "proc", "Mesurer la référence ultrason\nlancer la mélodie : mode ALARME", 1, 5.1)
a.b("d2", "dec", "Mode ALARME ?", 0, 6.1)
a.b("d3", "dec", "Main devant\nle capteur ?", 0, 7.2)
a.b("p3", "proc", "SNOOZE : silence,\nre-sonne dans N minutes", 1, 8.2)
a.b("d4", "dec", "Bouton\nappuyé ?", 0, 8.6)
a.b("p4", "proc", "ARRÊT définitif", 1, 9.6)
a.b("e", "sub", "Faire avancer la mélodie,\nrafraîchir la matrice et l'OLED", 0, 10.6)
a.f("s", "a").f("a", "b").f("b", "c").f("c", "d1").f("d1", "p1", O, "r").f("d1", "d2", N).f("p1", "d2")
a.f("d2", "d3", O).f("d3", "p3", O, "r").f("d3", "d4", N).f("d4", "p4", O, "r")
a.f("p3", "e", None, "r", via=1.85).f("p4", "e").f("d4", "e", N)
a.f("d2", "e", N, "l", via=-0.85)
a.f("e", "b", None, "l", via=-1.05, enter="l")
