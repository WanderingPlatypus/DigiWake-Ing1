/*
  reglages.h - Paramètres de l'utilisateur, sauvegardés en mémoire Flash
  ---------------------------------------------------------------------
  On utilise la bibliothèque Preferences (NVS de l'ESP32-S3) : les réglages
  sont conservés après une coupure de courant ou un reset.
*/
#pragma once
#include <Arduino.h>

struct Reglages {
  uint8_t reveilH;      // heure du réveil (0-23)
  uint8_t reveilM;      // minute du réveil (0-59)
  bool    reveilActif;  // ET3.4 : réveil activé ou non
  bool    format24h;    // ET3.3 : true = 24h, false = 12h AM/PM
  uint8_t melodie;      // ET3.6 : numéro de la mélodie choisie
  uint8_t snoozeMin;    // ET3.7 : durée du snooze en minutes (1-30)
};

extern Reglages reglages;

void reglagesCharger();      // lit la Flash (valeurs par défaut si vide)
void reglagesSauvegarder();  // écrit la Flash
