#include "buzzer.h"
#include "melodies.h"
#include "config.h"

static bool     enCours    = false;
static uint8_t  melo       = 0;
static uint8_t  indexNote  = 0;
static uint32_t tNote      = 0;     // début de la note en cours
static uint32_t tCycle     = 0;     // début du cycle de 10 s
static bool     finMelodie = false; // mélodie finie, on attend la fin du cycle
static bool     dansPause  = false; // petite coupure entre deux notes

// --- Compatibilité core Arduino ESP32 2.x / 3.x ---
static void ton(uint16_t f) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWriteTone(BUZZER_PIN, f);
#else
  ledcWriteTone(BUZZER_CANAL, f);
#endif
}

void buzzerInit() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttachChannel(BUZZER_PIN, 1000, 8, BUZZER_CANAL);
#else
  ledcSetup(BUZZER_CANAL, 1000, 8);
  ledcAttachPin(BUZZER_PIN, BUZZER_CANAL);
#endif
  ton(0);
}

static void jouerNote(uint8_t i) {
  const Note &n = MELODIES[melo].notes[i];
  ton(n.freq);
  tNote = millis();
  dansPause = false;
}

void buzzerDemarrer(uint8_t numMelodie) {
  melo       = numMelodie % NB_MELODIES;
  enCours    = true;
  finMelodie = false;
  indexNote  = 0;
  tCycle     = millis();
  jouerNote(0);
  Serial.printf("[Buzzer] melodie %s\n", MELODIES[melo].nom);
}

void buzzerArreter() {
  enCours = false;
  ton(0);
}

bool buzzerEnCours() { return enCours; }

void buzzerMettreAJour() {
  if (!enCours) return;
  uint32_t now = millis();

  // ET4.6 : toutes les 10 s, la mélodie recommence depuis le début
  if (now - tCycle >= CYCLE_MELODIE_MS) {
    tCycle = now;
    finMelodie = false;
    indexNote = 0;
    jouerNote(0);
    return;
  }
  if (finMelodie) return;               // silence jusqu'à la fin du cycle

  const Melodie &m = MELODIES[melo];
  uint16_t duree = m.notes[indexNote].duree;
  uint32_t ecoule = now - tNote;

  // Les 10 derniers % de chaque note sont muets pour bien séparer les notes
  if (!dansPause && ecoule >= duree * 9UL / 10) {
    ton(0);
    dansPause = true;
  }
  if (ecoule >= duree) {
    indexNote++;
    if (indexNote >= m.nbNotes) { finMelodie = true; ton(0); }
    else jouerNote(indexNote);
  }
}

void buzzerBip(uint16_t freq, uint16_t ms) {
  if (enCours) return;                  // ne pas couper la mélodie
  ton(freq);
  delay(ms);
  ton(0);
}
