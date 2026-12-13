/*
  test_buzzer.cpp - Test unitaire du module buzzer + mélodies (GPIO 18, LEDC)
  -------------------------------------------------------------------------
  Environnement PlatformIO : test_buzzer
      pio run -e test_buzzer -t upload && pio device monitor

  T1  4 notes de référence (262, 440, 880, 1760 Hz) pendant 2 s chacune
      -> mesurer la fréquence à l'oscilloscope sur GPIO 18 (écart < 2 %)
  T2  chaque mélodie dure moins de 10 s (ET4.4)
  T3  les mélodies sont rangées en mémoire Flash, pas en RAM (ET4.5)
  T4  pour chaque mélodie : lecture NON bloquante (buzzerMettreAJour() < 1 ms)
      et relance automatique au bout de 10 s (ET4.6)
  T5  buzzerArreter() coupe le son immédiatement
*/
#include <Arduino.h>
#include "config.h"
#include "../buzzer.h"
#include "../melodies.h"
#include "test_outils.h"

// Lecture de l'état réel du périphérique LEDC (fréquence et rapport cyclique)
static uint32_t freqLedc() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  return ledcReadFreq(BUZZER_PIN);
#else
  return ledcReadFreq(BUZZER_CANAL);
#endif
}
static uint32_t dutyLedc() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  return ledcRead(BUZZER_PIN);
#else
  return ledcRead(BUZZER_CANAL);
#endif
}

static uint32_t dureeMelodie(const Melodie &m) {
  uint32_t total = 0;
  for (int i = 0; i < m.nbNotes; i++) total += m.notes[i].duree;
  return total;
}

void setup() {
  testEntete("BUZZER + MELODIES", "buzzer.cpp / melodies.h");
  char detail[96];
  buzzerInit();

  // ---------- T1 : fréquences ----------
  const uint16_t F[4] = { 262, 440, 880, 1760 };
  aVerifierALOeil("T1", "oscilloscope sur GPIO 18 : frequence mesuree = frequence demandee (+/- 2 %)");
  for (int i = 0; i < 4; i++) {
    Serial.printf("      %u Hz pendant 2 s...\n", F[i]);
    buzzerBip(F[i], 2000);
    delay(300);
  }

  // ---------- T2 : durée des mélodies ----------
  bool toutesCourtes = true;
  for (int i = 0; i < NB_MELODIES; i++) {
    uint32_t d = dureeMelodie(MELODIES[i]);
    Serial.printf("      %-16s : %2u notes, %5lu ms\n", MELODIES[i].nom, MELODIES[i].nbNotes, (unsigned long)d);
    if (d >= CYCLE_MELODIE_MS) toutesCourtes = false;
  }
  snprintf(detail, sizeof(detail), "%u melodies", NB_MELODIES);
  verifier("T2", "Chaque melodie dure moins de 10 s", toutesCourtes, detail);

  // ---------- T3 : stockage en Flash ----------
  // Sur l'ESP32-S3, les constantes en Flash sont lues à travers le cache
  // à partir de l'adresse 0x3C000000 ; la RAM interne commence à 0x3FC88000.
  bool enFlash = true;
  for (int i = 0; i < NB_MELODIES; i++) {
    uint32_t adr = (uint32_t)(uintptr_t)MELODIES[i].notes;
    bool f = adr >= 0x3C000000 && adr < 0x3E000000;
    Serial.printf("      %-16s : adresse 0x%08lX -> %s\n", MELODIES[i].nom, (unsigned long)adr,
                  f ? "Flash" : "RAM");
    enFlash &= f;
  }
  verifier("T3", "Melodies en memoire Flash (const)", enFlash);

  // ---------- T4 : lecture non bloquante + relance à 10 s ----------
  bool nonBloquant = true, relanceOk = true;
  for (int i = 0; i < NB_MELODIES; i++) {
    Serial.printf("      Ecoute de %s (10,3 s)...\n", MELODIES[i].nom);
    buzzerDemarrer(i);
    uint32_t debut = millis(), pire = 0;
    bool silenceAvant = false, relance = false;
    while (millis() - debut < 10300) {
      uint32_t t = micros();
      buzzerMettreAJour();
      pire = max(pire, (uint32_t)(micros() - t));
      uint32_t e = millis() - debut;
      if (e >= 9950 && e < 9990 && dutyLedc() == 0) silenceAvant = true;     // mélodie finie
      uint32_t f0 = MELODIES[i].notes[0].freq, f = freqLedc();
      if (e >= 10050 && dutyLedc() != 0 &&
          f * 50 >= f0 * 49 && f * 50 <= f0 * 51) relance = true;           // 1re note rejouée (+/- 2 %)
      delayMicroseconds(200);
    }
    buzzerArreter();
    bool ok = silenceAvant && relance;
    Serial.printf("        pire appel %lu us | silence avant 10 s : %s | relance a 10 s : %s\n",
                  (unsigned long)pire, silenceAvant ? "oui" : "non", relance ? "oui" : "non");
    nonBloquant &= pire < 1000;
    relanceOk &= ok;
    delay(500);
  }
  verifier("T4a", "buzzerMettreAJour() non bloquante (< 1 ms)", nonBloquant);
  verifier("T4b", "Melodie relancee toutes les 10 s", relanceOk);

  // ---------- T5 : arrêt ----------
  buzzerDemarrer(0);
  delay(50);
  buzzerMettreAJour();
  bool sonne = dutyLedc() != 0 && buzzerEnCours();
  buzzerArreter();
  bool coupe = dutyLedc() == 0 && !buzzerEnCours();
  verifier("T5", "buzzerArreter() coupe le son", sonne && coupe);

  testBilan("BUZZER");
}

void loop() {}
