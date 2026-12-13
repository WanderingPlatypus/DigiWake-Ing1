/*
  =====================================================================
   DigiWake - Réveil connecté (ECE ING1, Électronique numérique 2026)
  =====================================================================
  Carte : NeuroBoard-S3 (ESP32-S3)

  Ce fichier contient la logique générale (machine à états). Chaque module
  matériel a son propre fichier :
     horloge.cpp   RTC DS1302          (FS1, ET1.x)
     matrice.cpp   4 x MAX7219 en 2x2  (FS2, ET2.x) heure + barre des secondes
     boutons.cpp   2 boutons           (FS3)
     oled.cpp      écran SSD1306       (FS5, ET5.x)
     buzzer.cpp    buzzer + mélodies   (FS4, ET4.x)
     ultrason.cpp  HC-SR04             (FS6, ET6.x)
     reglages.cpp  sauvegarde Flash (Preferences)

  ---------------- Utilisation des 2 boutons ----------------
  Affichage de l'heure :
     BTN1 court  -> ouvre le menu des réglages
     BTN2 court  -> active / désactive le réveil
  Dans le menu :
     BTN1 court  -> réglage suivant (après le dernier : retour à l'heure)
     BTN2 court  -> +1 sur la valeur affichée (maintenu : défile vite)
     BTN1 long   -> enregistre et revient à l'heure
  Pendant l'alarme :
     main devant le capteur (< 10 cm) -> SNOOZE (ET6.2)
     n'importe quel bouton            -> ARRÊT définitif (ET6.3, ET6.4)
  Un bouton pendant l'attente du snooze annule aussi le réveil.

  ---------------- Commandes du moniteur série (115200) ----------------
     2026-12-07 14:30:00   règle date + heure
     sonner                déclenche l'alarme tout de suite (démo)
     etat                  affiche les réglages
     test                  allume toutes les LEDs de la matrice 3 s
  =====================================================================
*/

#include <Arduino.h>
#include "config.h"
#include "reglages.h"
#include "horloge.h"
#include "matrice.h"
#include "boutons.h"
#include "oled.h"
#include "buzzer.h"
#include "melodies.h"
#include "ultrason.h"

// ---------------------------------------------------------------------
//  États du système
// ---------------------------------------------------------------------
enum Mode { MODE_HORLOGE, MODE_MENU, MODE_SONNERIE };
static Mode mode = MODE_HORLOGE;

// Les réglages du menu, dans l'ordre où BTN1 les fait défiler
enum ItemMenu {
  ITEM_HEURE,        // ET3.1 : réglage de l'heure (affichée sur la MATRICE)
  ITEM_MINUTE,
  ITEM_REVEIL_H,     // ET3.2 : heure du réveil (affichée sur l'OLED)
  ITEM_REVEIL_M,
  ITEM_REVEIL_ACTIF, // ET3.4
  ITEM_FORMAT,       // ET3.3
  ITEM_MELODIE,      // ET3.6
  ITEM_SNOOZE,       // ET3.7
  NB_ITEMS
};
static const char *NOM_ITEM[NB_ITEMS] = {
  "HEURE", "MINUTES", "REVEIL : HEURE", "REVEIL : MINUTES",
  "REVEIL ON/OFF", "FORMAT", "MELODIE", "DUREE SNOOZE"
};
static uint8_t  item = 0;
static uint8_t  editH, editM;          // heure en cours de réglage
static bool     heureModifiee = false;
static uint32_t tDernierAppui = 0;     // pour quitter le menu après 30 s

// Snooze : on mémorise la minute de la journée (0..1439) du prochain réveil
static bool     snoozeActif = false;
static uint16_t snoozeCible = 0;

// Après un appui qui arrête l'alarme, on ignore les boutons jusqu'au relâchement
static bool     ignorerBoutons = false;

// Dernière heure lue
static RtcDateTime maintenant;
static int8_t   derniereSeconde = -1;
static int16_t  derniereMinuteVerifiee = -1;
static bool     oledAMettreAJour = true;

// ---------------------------------------------------------------------
//  Outils
// ---------------------------------------------------------------------
static uint16_t minuteDuJour(uint8_t h, uint8_t m) { return h * 60 + m; }

// Convertit 0-23 en heure affichée selon le format (ET3.3 / EF4)
static uint8_t heureAffichee(uint8_t h) {
  if (reglages.format24h) return h;
  uint8_t h12 = h % 12;
  return h12 == 0 ? 12 : h12;
}

// Écrit "07:30" ou "7:30 AM" dans txt
static void formaterHeure(char *txt, size_t n, uint8_t h, uint8_t m) {
  if (reglages.format24h) snprintf(txt, n, "%02u:%02u", h, m);
  else snprintf(txt, n, "%u:%02u %s", heureAffichee(h), m, h < 12 ? "AM" : "PM");
}

// ---------------------------------------------------------------------
//  Alarme
// ---------------------------------------------------------------------
static void demarrerAlarme() {
  ultrasonCalibrer();                            // distance de référence juste avant de sonner
  mode = MODE_SONNERIE;
  buzzerDemarrer(reglages.melodie);
  oledAMettreAJour = true;
  Serial.println("[Alarme] DRING !");
}

static void snoozer() {                          // ET6.2
  buzzerArreter();
  uint16_t mdj = minuteDuJour(maintenant.Hour(), maintenant.Minute());
  snoozeCible = (mdj + reglages.snoozeMin) % 1440;
  snoozeActif = true;
  mode = MODE_HORLOGE;
  oledAMettreAJour = true;
  Serial.printf("[Alarme] snooze %u min -> %02u:%02u\n",
                reglages.snoozeMin, snoozeCible / 60, snoozeCible % 60);
}

static void arreterAlarme() {                    // ET6.3 / ET6.4
  buzzerArreter();
  snoozeActif = false;
  mode = MODE_HORLOGE;
  oledAMettreAJour = true;
  Serial.println("[Alarme] arret definitif");
}

// Appelée à chaque nouvelle minute
static void verifierAlarme() {
  uint16_t mdj = minuteDuJour(maintenant.Hour(), maintenant.Minute());
  if (mdj == derniereMinuteVerifiee) return;
  derniereMinuteVerifiee = mdj;
  if (mode == MODE_SONNERIE) return;

  bool heureReveil = reglages.reveilActif &&
                     mdj == minuteDuJour(reglages.reveilH, reglages.reveilM);
  bool finSnooze   = snoozeActif && mdj == snoozeCible;
  if (heureReveil || finSnooze) {
    if (mode == MODE_MENU) { buzzerArreter(); reglagesSauvegarder(); }
    snoozeActif = false;
    demarrerAlarme();
  }
}

// ---------------------------------------------------------------------
//  Menu
// ---------------------------------------------------------------------
static void enregistrerHeureSiModifiee() {
  if (!heureModifiee) return;
  horlogeReglerHeureMinute(editH, editM);
  heureModifiee = false;
  derniereMinuteVerifiee = -1;
  Serial.printf("[Menu] nouvelle heure %02u:%02u\n", editH, editM);
}

static void ouvrirMenu() {
  mode = MODE_MENU;
  item = ITEM_HEURE;
  editH = maintenant.Hour();
  editM = maintenant.Minute();
  heureModifiee = false;
  tDernierAppui = millis();
  oledAMettreAJour = true;
}

static void fermerMenu() {
  enregistrerHeureSiModifiee();
  buzzerArreter();                     // arrête l'écoute de la mélodie
  reglagesSauvegarder();
  mode = MODE_HORLOGE;
  oledAMettreAJour = true;
}

static void itemSuivant() {
  if (item == ITEM_MINUTE)  enregistrerHeureSiModifiee();
  if (item == ITEM_MELODIE) buzzerArreter();
  item++;
  if (item >= NB_ITEMS) { fermerMenu(); return; }
  oledAMettreAJour = true;
}

static void incrementer() {
  switch (item) {
    case ITEM_HEURE:        editH = (editH + 1) % 24; heureModifiee = true; break;
    case ITEM_MINUTE:       editM = (editM + 1) % 60; heureModifiee = true; break;
    case ITEM_REVEIL_H:     reglages.reveilH = (reglages.reveilH + 1) % 24; break;
    case ITEM_REVEIL_M:     reglages.reveilM = (reglages.reveilM + 1) % 60; break;
    case ITEM_REVEIL_ACTIF:
      reglages.reveilActif = !reglages.reveilActif;
      if (!reglages.reveilActif) snoozeActif = false;
      break;
    case ITEM_FORMAT:       reglages.format24h = !reglages.format24h; break;
    case ITEM_MELODIE:
      reglages.melodie = (reglages.melodie + 1) % NB_MELODIES;
      buzzerDemarrer(reglages.melodie);      // on fait écouter la mélodie choisie
      break;
    case ITEM_SNOOZE:       reglages.snoozeMin = reglages.snoozeMin % 30 + 1; break;
  }
  oledAMettreAJour = true;
}

// ---------------------------------------------------------------------
//  Gestion des boutons selon le mode
// ---------------------------------------------------------------------
static void gererBoutons() {
  EvtBouton e1 = boutonLire(btn1);
  EvtBouton e2 = boutonLire(btn2);
  bool unAppui = boutonAppuye(btn1) || boutonAppuye(btn2);

  // Après un arrêt d'alarme, on attend que les deux boutons soient relâchés
  if (ignorerBoutons) {
    if (!unAppui) ignorerBoutons = false;
    return;
  }

  switch (mode) {
    case MODE_SONNERIE:
      // ET6.4 : arrêt dès l'enfoncement, sans attendre le relâchement
      if (unAppui) { arreterAlarme(); ignorerBoutons = true; }
      break;

    case MODE_HORLOGE:
      if (snoozeActif && unAppui) {          // annule le snooze en attente
        arreterAlarme();
        ignorerBoutons = true;
        break;
      }
      if (e1 == EVT_COURT) ouvrirMenu();
      if (e2 == EVT_COURT) {
        reglages.reveilActif = !reglages.reveilActif;
        reglagesSauvegarder();
        buzzerBip(reglages.reveilActif ? 1760 : 880, 60);
        oledAMettreAJour = true;
      }
      break;

    case MODE_MENU:
      if (e1 != EVT_AUCUN || e2 != EVT_AUCUN) tDernierAppui = millis();
      if (e1 == EVT_COURT) itemSuivant();
      else if (e1 == EVT_LONG) fermerMenu();
      if (e2 == EVT_COURT || e2 == EVT_LONG || e2 == EVT_REPETE) incrementer();
      if (mode == MODE_MENU && millis() - tDernierAppui > MENU_TIMEOUT_MS) fermerMenu();
      break;
  }
}

// ---------------------------------------------------------------------
//  Affichages
// ---------------------------------------------------------------------
static void mettreAJourMatrice() {
  AffichageMatrice a;
  bool reglageHeure = (mode == MODE_MENU && item <= ITEM_MINUTE);
  uint8_t h = reglageHeure ? editH : maintenant.Hour();
  uint8_t m = reglageHeure ? editM : maintenant.Minute();
  uint8_t ha = heureAffichee(h);

  // En 12h, pas de zéro devant l'heure (" 7:30" au lieu de "07:30")
  a.chiffres[0] = (!reglages.format24h && ha < 10) ? CHIFFRE_VIDE : ha / 10;
  a.chiffres[1] = ha % 10;
  a.chiffres[2] = m / 10;
  a.chiffres[3] = m % 10;
  a.seconde        = reglageHeure ? -1 : maintenant.Second();
  a.cloche         = reglages.reveilActif || snoozeActif;
  a.clocheClignote = snoozeActif;
  a.pm             = !reglages.format24h && h >= 12;
  a.champClignotant = reglageHeure ? (item == ITEM_HEURE ? 1 : 2) : 0;
  a.sonnerie       = (mode == MODE_SONNERIE);
  a.animer         = !reglageHeure;
  matriceAfficher(a);

  // Luminosité : plus faible la nuit, forte pendant l'alarme
  uint8_t hr = maintenant.Hour();
  if (mode == MODE_SONNERIE)       matriceLuminosite(10);
  else if (hr >= 22 || hr < 7)     matriceLuminosite(LUM_NUIT);
  else                             matriceLuminosite(LUM_JOUR);
}

static const char *JOURS[7] = { "DIM", "LUN", "MAR", "MER", "JEU", "VEN", "SAM" };

static void dessinerOledHorloge() {
  char txt[24];
  snprintf(txt, sizeof(txt), "%s %02u/%02u/%04u", JOURS[maintenant.DayOfWeek() % 7],
           maintenant.Day(), maintenant.Month(), maintenant.Year());
  oledTexte(0, 0, txt);

  // ET5.2 : l'état du réveil est toujours visible
  oledTexte(0, 2, "REVEIL");
  oledTexte(44, 2, reglages.reveilActif ? "ON" : "OFF");
  formaterHeure(txt, sizeof(txt), reglages.reveilH, reglages.reveilM);
  oledTexteGrand(0, 3, txt);

  if (snoozeActif) {
    snprintf(txt, sizeof(txt), "SNOOZE -> %02u:%02u", snoozeCible / 60, snoozeCible % 60);
    oledTexte(0, 5, txt);
  }
  snprintf(txt, sizeof(txt), "MEL: %s", MELODIES[reglages.melodie].nom);
  oledTexte(0, 6, txt);
  snprintf(txt, sizeof(txt), "SNOOZE %u MIN   %s", reglages.snoozeMin,
           reglages.format24h ? "24H" : "12H");
  oledTexte(0, 7, txt);
}

static void dessinerOledMenu() {
  char txt[24];
  snprintf(txt, sizeof(txt), "REGLAGES      %u/%u", item + 1, NB_ITEMS);
  oledTexte(0, 0, txt);
  oledInverserPage(0);
  oledTexte(0, 2, NOM_ITEM[item]);

  switch (item) {
    case ITEM_HEURE:
    case ITEM_MINUTE:
    case ITEM_REVEIL_H:
    case ITEM_REVEIL_M: {
      bool    reglageHeure = (item == ITEM_HEURE || item == ITEM_MINUTE);
      uint8_t h = reglageHeure ? editH : reglages.reveilH;
      uint8_t m = reglageHeure ? editM : reglages.reveilM;
      bool    surHeures = (item == ITEM_HEURE || item == ITEM_REVEIL_H);
      formaterHeure(txt, sizeof(txt), h, m);
      oledTexteGrand(0, 4, txt);
      // petit trait sous le champ en cours de réglage (caractères de 12 px)
      uint8_t nbChiffresH = (reglages.format24h || heureAffichee(h) >= 10) ? 2 : 1;
      if (surHeures) oledTexte(0, 6, nbChiffresH == 2 ? "----" : "--");
      else           oledTexte((nbChiffresH + 1) * 12, 6, "----");
      break;
    }
    case ITEM_REVEIL_ACTIF: oledTexteGrand(0, 4, reglages.reveilActif ? "ON" : "OFF"); break;
    case ITEM_FORMAT:       oledTexteGrand(0, 4, reglages.format24h ? "24H" : "12H AM/PM"); break;
    case ITEM_MELODIE:      oledTexte(0, 4, MELODIES[reglages.melodie].nom); break;
    case ITEM_SNOOZE:
      snprintf(txt, sizeof(txt), "%u MIN", reglages.snoozeMin);
      oledTexteGrand(0, 4, txt);
      break;
  }
  oledTexte(0, 7, "B1:SUIV B2:+ LONG:OK");   // 21 caractères max sur une ligne de l'OLED
}

static void dessinerOledSonnerie() {
  oledTexteGrand(16, 1, "DEBOUT !");
  char txt[24];
  formaterHeure(txt, sizeof(txt), maintenant.Hour(), maintenant.Minute());
  oledTexte(40, 3, txt);
  oledTexte(0, 5, "MAIN   = SNOOZE");
  oledTexte(0, 6, "BOUTON = STOP");
}

static void mettreAJourOled() {
  if (!oledAMettreAJour) return;
  oledAMettreAJour = false;
  oledEffacer();
  if (mode == MODE_HORLOGE)      dessinerOledHorloge();
  else if (mode == MODE_MENU)    dessinerOledMenu();
  else                           dessinerOledSonnerie();
  oledEnvoyer();
}

// ---------------------------------------------------------------------
//  Moniteur série
// ---------------------------------------------------------------------
static void gererSerie() {
  if (!Serial.available()) return;
  String ligne = Serial.readStringUntil('\n');
  ligne.trim();

  int a, mo, j, h, mi, s;
  if (sscanf(ligne.c_str(), "%d-%d-%d %d:%d:%d", &a, &mo, &j, &h, &mi, &s) == 6) {
    horlogeRegler(RtcDateTime(a, mo, j, h, mi, s));
    derniereMinuteVerifiee = -1;
    Serial.printf("Heure reglee : %04d-%02d-%02d %02d:%02d:%02d\n", a, mo, j, h, mi, s);
  } else if (ligne == "sonner") {
    demarrerAlarme();
  } else if (ligne == "test") {
    matriceTest(true); delay(3000); matriceTest(false);
  } else if (ligne == "etat") {
    Serial.printf("Reveil %02u:%02u %s | %s | melodie %s | snooze %u min\n",
                  reglages.reveilH, reglages.reveilM, reglages.reveilActif ? "ON" : "OFF",
                  reglages.format24h ? "24h" : "12h", MELODIES[reglages.melodie].nom,
                  reglages.snoozeMin);
  } else {
    Serial.println("Commandes : AAAA-MM-JJ HH:MM:SS | sonner | etat | test");
  }
}

// ---------------------------------------------------------------------
//  setup / loop
// ---------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("\n=== DigiWake v" DIGIWAKE_VERSION " ===");

  // Chaque étape est affichée : si le démarrage se bloque, le dernier message dit où
  Serial.println("[1/7] reglages");  reglagesCharger();
  Serial.println("[2/7] boutons");   boutonsInit();
  Serial.println("[3/7] buzzer");    buzzerInit();
  Serial.println("[4/7] ultrason");  ultrasonInit();
  Serial.println("[5/7] matrice");   matriceInit();
  Serial.println("[6/7] RTC");       horlogeInit();
  Serial.println("[7/7] OLED");
  if (!oledInit()) Serial.println("[OLED] absent (rien en 0x3C, SDA 8 / SCL 9) : il sera detecte des qu'il est branche");

  maintenant = horlogeLire();
  derniereMinuteVerifiee = minuteDuJour(maintenant.Hour(), maintenant.Minute()); // pas d'alarme au démarrage
  mettreAJourMatrice();
  Serial.println("Pret. Tapez une commande (ex : 2026-12-07 14:30:00).");
}

void loop() {
  static uint32_t tRtc = 0, tImage = 0, tReinit = 0;
  uint32_t now = millis();

  gererSerie();
  gererBoutons();

  // Lecture de la RTC 50 fois par seconde
  if (now - tRtc >= 20) {
    tRtc = now;
    RtcDateTime t = horlogeLire();
    if (t.IsValid()) {
      maintenant = t;
      if (t.Second() != derniereSeconde) {
        derniereSeconde = t.Second();
        oledAMettreAJour = true;            // OLED rafraîchi au plus 1 fois / s
        // Battement sur le moniteur série : si ces lignes s'arrêtent, la carte est bloquée
        Serial.printf("%02u:%02u:%02u\n", t.Hour(), t.Minute(), t.Second());
      }
      verifierAlarme();
    }
  }

  // Pendant l'alarme : surveiller la main devant le HC-SR04
  if (mode == MODE_SONNERIE && ultrasonMainDetectee()) snoozer();

  buzzerMettreAJour();                     // fait avancer la mélodie

  mettreAJourMatrice();
  if (now - tImage >= 15) { tImage = now; matriceRafraichir(); }      // ~60 images/s max
  if (now - tReinit >= 2000) { tReinit = now; matriceReinit(); }      // auto-réparation

  if (oledSurveiller(now)) oledAMettreAJour = true;  // OLED débranché/rebranché à chaud
  mettreAJourOled();
}
