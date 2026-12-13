/*
  test_boutons.cpp - Test unitaire du module boutons (BTN1 GPIO 1, BTN2 GPIO 2)
  ---------------------------------------------------------------------------
  Environnement PlatformIO : test_boutons
      pio run -e test_boutons -t upload && pio device monitor

  Test guidé : le moniteur série dit quoi faire, le programme vérifie tout seul.
  T1  BTN1 : 5 appuis brefs  -> exactement 5 événements COURT (anti-rebond)
  T2  BTN1 maintenu 2 s       -> 1 LONG à 800 ms, puis REPETE toutes les 150 ms
  T3  BTN2 : 5 appuis brefs  -> exactement 5 événements COURT
  T4  BTN2 maintenu 2 s       -> 1 LONG à 800 ms, puis REPETE toutes les 150 ms
  Le nombre de fronts bruts (rebonds compris) est affiché : il est souvent
  plus grand que le nombre d'appuis, ce qui montre que l'anti-rebond filtre.
*/
#include <Arduino.h>
#include "config.h"
#include "../boutons.h"
#include "test_outils.h"

struct Suivi {
  int      courts, longs, repetes;
  uint32_t fronts;          // changements bruts de la broche (rebonds compris)
  bool     brutPrec;
  uint32_t delaiLong;       // temps entre l'appui et l'événement LONG
  uint32_t tDernier;        // instant du dernier LONG / REPETE
  uint32_t repMin, repMax;  // intervalle entre deux REPETE
  bool     relache;         // le bouton a été relâché après le LONG
};
static Suivi s1, s2;

static void remettreAZero(Suivi &s) {
  s = Suivi();
  s.repMin = 999999; s.repMax = 0;
  s.brutPrec = false;
}

static const char *NOM_EVT[] = { "AUCUN", "COURT", "LONG", "REPETE" };

static void suivre(Bouton &b, Suivi &s, const char *nom) {
  bool brut = digitalRead(b.pin) == LOW;
  if (brut != s.brutPrec) { s.brutPrec = brut; s.fronts++; }

  EvtBouton e = boutonLire(b);
  uint32_t now = millis();
  if (e == EVT_AUCUN) {
    if (s.longs && !boutonAppuye(b)) s.relache = true;
    return;
  }
  if (e == EVT_COURT) s.courts++;
  if (e == EVT_LONG)  { s.longs++; s.delaiLong = now - b.tAppui; s.tDernier = now; }
  if (e == EVT_REPETE) {
    uint32_t dt = now - s.tDernier;
    s.tDernier = now;
    s.repetes++;
    s.repMin = min(s.repMin, dt); s.repMax = max(s.repMax, dt);
  }
  Serial.printf("      %6lu ms  %s : %s\n", (unsigned long)now, nom, NOM_EVT[e]);
}

static uint8_t  etape = 0;
static uint32_t tEtape = 0;
static const uint32_t DELAI_ETAPE = 30000;      // 30 s max par étape

static void annoncer() {
  remettreAZero(s1); remettreAZero(s2);
  tEtape = millis();
  switch (etape) {
    case 0: Serial.println("\n[T1] Appuyez 5 fois brievement sur BTN1 (GPIO 1)"); break;
    case 1: Serial.println("\n[T2] Maintenez BTN1 enfonce environ 2 s, puis relachez"); break;
    case 2: Serial.println("\n[T3] Appuyez 5 fois brievement sur BTN2 (GPIO 2)"); break;
    case 3: Serial.println("\n[T4] Maintenez BTN2 enfonce environ 2 s, puis relachez"); break;
  }
}

// Vérifie l'étape « 5 appuis courts »
static void finCourts(const char *id, const char *nom, Suivi &s) {
  char detail[80];
  snprintf(detail, sizeof(detail), "%d COURT, %d LONG, %lu fronts bruts", s.courts, s.longs,
           (unsigned long)s.fronts);
  verifier(id, nom, s.courts == 5 && s.longs == 0, detail);
}

// Vérifie l'étape « appui maintenu »
static void finLong(const char *id, const char *nom, Suivi &s) {
  char detail[96];
  snprintf(detail, sizeof(detail), "LONG a %lu ms, %d REPETE, ecart %lu-%lu ms",
           (unsigned long)s.delaiLong, s.repetes, (unsigned long)s.repMin, (unsigned long)s.repMax);
  bool ok = s.longs == 1 && s.delaiLong >= APPUI_LONG_MS && s.delaiLong <= APPUI_LONG_MS + 40 &&
            s.repetes >= 4 && s.repMin >= 145 && s.repMax <= 160 && s.courts == 0;
  verifier(id, nom, ok, detail);
}

void setup() {
  testEntete("BOUTONS (BTN1 / BTN2)", "boutons.cpp");
  boutonsInit();
  bool repos = digitalRead(BTN1_PIN) == HIGH && digitalRead(BTN2_PIN) == HIGH;
  verifier("T0", "Au repos les 2 entrees sont a 1 (pull-up)", repos);
  annoncer();
}

void loop() {
  suivre(btn1, s1, "BTN1");
  suivre(btn2, s2, "BTN2");
  uint32_t now = millis();
  bool fini = false, horsDelai = now - tEtape > DELAI_ETAPE;

  switch (etape) {
    case 0: if (s1.courts >= 5 && now - btn1.tChange > 1500) { finCourts("T1", "BTN1 : 5 appuis = 5 COURT", s1); fini = true; } break;
    case 1: if (s1.longs && s1.relache) { finLong("T2", "BTN1 : LONG 800 ms + REPETE 150 ms", s1); fini = true; } break;
    case 2: if (s2.courts >= 5 && now - btn2.tChange > 1500) { finCourts("T3", "BTN2 : 5 appuis = 5 COURT", s2); fini = true; } break;
    case 3: if (s2.longs && s2.relache) { finLong("T4", "BTN2 : LONG 800 ms + REPETE 150 ms", s2); fini = true; } break;
    default: return;
  }
  if (!fini && horsDelai) {
    Serial.println("      (pas d'action dans les 30 s)");
    verifier(etape == 0 ? "T1" : etape == 1 ? "T2" : etape == 2 ? "T3" : "T4", "Etape terminee a temps", false);
    fini = true;
  }
  if (fini) {
    etape++;
    if (etape < 4) annoncer();
    else           testBilan("BOUTONS");
  }
  delay(1);
}
