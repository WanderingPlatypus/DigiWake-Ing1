/*
  oled.h - Écran OLED SSD1306 128x64 en I2C (FS5 : afficher le menu)
  ------------------------------------------------------------------
  Pilote écrit à la main avec Wire (comme pour le test unitaire) :
  on dessine dans un buffer de 1024 octets (128 colonnes x 8 pages de 8 pixels)
  puis on l'envoie d'un coup à l'écran.
*/
#pragma once
#include <Arduino.h>

bool oledInit();                                           // false si l'écran ne répond pas
bool oledSurveiller(uint32_t now);                         // branchement à chaud : true si l'écran vient d'être rebranché
void oledEffacer();
void oledTexte(uint8_t x, uint8_t page, const char *txt);  // police 5x7 (1 page de haut)
void oledTexteGrand(uint8_t x, uint8_t page, const char *txt); // police x2 (2 pages de haut)
void oledInverserPage(uint8_t page);                       // surligne une ligne (sélection)
void oledEnvoyer();                                        // envoie le buffer à l'écran
