#include "reglages.h"
#include <Preferences.h>

Reglages reglages;
static Preferences prefs;

void reglagesCharger() {
  prefs.begin("digiwake", true);                 // lecture seule
  reglages.reveilH     = prefs.getUChar("revH", 7);
  reglages.reveilM     = prefs.getUChar("revM", 0);
  reglages.reveilActif = prefs.getBool("actif", false);
  reglages.format24h   = prefs.getBool("f24", true);
  reglages.melodie     = prefs.getUChar("melo", 0);
  reglages.snoozeMin   = prefs.getUChar("snooze", 5);
  prefs.end();

  // Sécurité si la Flash contient des valeurs incohérentes
  if (reglages.reveilH > 23)  reglages.reveilH = 7;
  if (reglages.reveilM > 59)  reglages.reveilM = 0;
  if (reglages.snoozeMin < 1 || reglages.snoozeMin > 30) reglages.snoozeMin = 5;
}

void reglagesSauvegarder() {
  prefs.begin("digiwake", false);                // lecture / écriture
  prefs.putUChar("revH",   reglages.reveilH);
  prefs.putUChar("revM",   reglages.reveilM);
  prefs.putBool ("actif",  reglages.reveilActif);
  prefs.putBool ("f24",    reglages.format24h);
  prefs.putUChar("melo",   reglages.melodie);
  prefs.putUChar("snooze", reglages.snoozeMin);
  prefs.end();
  Serial.println("[Reglages] sauvegardes en Flash");
}
