/*
  test_horloge.cpp - Test unitaire du module horloge (RTC DS1302)
  ---------------------------------------------------------------
  Environnement PlatformIO : test_horloge
      pio run -e test_horloge -t upload && pio device monitor

  T1  horlogeInit() démarre la RTC et l'heure lue est valide
  T2  la RTC a continué de compter pendant une coupure d'alimentation (pile CR2032)
  T3  précision : 10 secondes RTC = 10 s mesurées par l'ESP32 (millis)
  T4  écriture puis relecture d'une heure (horlogeRegler / horlogeLire)
  T5  passage de minuit et du nouvel an (23:59:58 -> 00:00:01 le lendemain)
  Après le test, l'heure d'origine est remise.

  Ensuite le programme affiche l'heure chaque seconde et la mémorise en Flash :
  débrancher l'USB, chronométrer la coupure, rebrancher -> T2 au redémarrage.
  Commande série : AAAA-MM-JJ HH:MM:SS pour régler l'heure.
*/
#include <Arduino.h>
#include <Preferences.h>
#include "config.h"
#include "../horloge.h"
#include "test_outils.h"

static Preferences memo;              // dernière heure vue, pour le test de coupure (T2)

static void ecrireHeure(const char *titre, const RtcDateTime &t) {
  Serial.printf("      %s %04u-%02u-%02u %02u:%02u:%02u\n", titre,
                t.Year(), t.Month(), t.Day(), t.Hour(), t.Minute(), t.Second());
}

// Attend le prochain changement de seconde de la RTC (max 1,5 s)
static RtcDateTime attendreNouvelleSeconde() {
  RtcDateTime t0 = horlogeLire();
  uint32_t debut = millis();
  RtcDateTime t = t0;
  while (t.Second() == t0.Second() && millis() - debut < 1500) { delay(1); t = horlogeLire(); }
  return t;
}

void setup() {
  testEntete("HORLOGE (RTC DS1302)", "horloge.cpp");
  char detail[80];

  // ---------- T1 : initialisation ----------
  horlogeInit();
  RtcDateTime t0 = horlogeLire();
  ecrireHeure("Heure lue au demarrage :", t0);
  verifier("T1", "horlogeInit() puis heure valide", horlogeValide() && t0.IsValid());

  // ---------- T2 : coupure d'alimentation ----------
  memo.begin("test_rtc", false);
  uint32_t avant = memo.getUInt("derniere", 0);
  if (avant == 0) {
    Serial.println("[T2] Pas encore de coupure : a la fin du test, debranchez l'USB");
    Serial.println("     environ 60 s (chronometre), puis rebranchez et rouvrez le moniteur.");
  } else {
    int32_t ecart = (int32_t)(t0.TotalSeconds() - avant);
    ecrireHeure("Derniere heure vue avant la coupure :", RtcDateTime(avant));
    Serial.printf("      La RTC a compte %ld s pendant la coupure.\n", (long)ecart);
    Serial.println("      -> comparer avec la duree chronometree (ecart attendu <= 2 s)");
    snprintf(detail, sizeof(detail), "%ld s comptees carte eteinte", (long)ecart);
    verifier("T2", "La RTC compte pendant la coupure", ecart > 0, detail);
  }

  // ---------- T3 : précision sur 10 s ----------
  Serial.println("[T3] Mesure de 10 secondes RTC avec millis()...");
  RtcDateTime d = attendreNouvelleSeconde();
  uint32_t m0 = millis();
  uint32_t s0 = d.TotalSeconds();
  RtcDateTime t = d;
  while (t.TotalSeconds() - s0 < 10 && millis() - m0 < 15000) { delay(1); t = horlogeLire(); }
  uint32_t dureeMs = millis() - m0;
  snprintf(detail, sizeof(detail), "10 s RTC = %lu ms ESP32", (unsigned long)dureeMs);
  verifier("T3", "Precision : 10 s RTC = 10 s +/- 0,2 s", dureeMs >= 9800 && dureeMs <= 10200, detail);

  // ---------- T4 + T5 : écriture / relecture, passage de minuit ----------
  RtcDateTime origine = attendreNouvelleSeconde();
  uint32_t mOrigine = millis();

  RtcDateTime essai(2026, 12, 31, 23, 59, 58);
  horlogeRegler(essai);
  RtcDateTime relu = horlogeLire();
  ecrireHeure("Ecrit :", essai);
  ecrireHeure("Relu  :", relu);
  verifier("T4", "Ecriture puis relecture de l'heure",
           relu.TotalSeconds() - essai.TotalSeconds() <= 1);

  delay(3000);
  RtcDateTime apres = horlogeLire();
  ecrireHeure("3 s plus tard :", apres);
  bool minuitOk = apres.Year() == 2027 && apres.Month() == 1 && apres.Day() == 1 &&
                  apres.Hour() == 0 && apres.Minute() == 0 && apres.Second() <= 2;
  verifier("T5", "Passage minuit + nouvel an (2027-01-01 00:00)", minuitOk);

  // On remet l'heure d'origine (+ le temps écoulé pendant le test)
  uint32_t ecoule = (millis() - mOrigine + 500) / 1000;
  horlogeRegler(RtcDateTime(origine.TotalSeconds() + ecoule));
  ecrireHeure("Heure d'origine remise :", horlogeLire());

  testBilan("HORLOGE");
  Serial.println("Affichage de l'heure chaque seconde (memorisee pour T2).");
  Serial.println("Commande : AAAA-MM-JJ HH:MM:SS pour regler l'heure.");
}

void loop() {
  static uint8_t derniere = 255;

  if (Serial.available()) {
    String ligne = Serial.readStringUntil('\n');
    int a, mo, j, h, mi, s;
    if (sscanf(ligne.c_str(), "%d-%d-%d %d:%d:%d", &a, &mo, &j, &h, &mi, &s) == 6) {
      horlogeRegler(RtcDateTime(a, mo, j, h, mi, s));
      Serial.println("Heure reglee.");
    }
  }

  RtcDateTime t = horlogeLire();
  if (t.IsValid() && t.Second() != derniere) {
    derniere = t.Second();
    ecrireHeure("RTC :", t);
    memo.putUInt("derniere", t.TotalSeconds());   // pour le test de coupure T2
  }
  delay(20);
}
