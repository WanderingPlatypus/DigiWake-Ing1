/*
  config.h - Câblage et réglages généraux de DigiWake
  ----------------------------------------------------
  Toutes les broches sont regroupées ici : si votre câblage change,
  il suffit de modifier ce fichier.
*/
#pragma once
#include <Arduino.h>

// ---------- Version du firmware ----------
#define DIGIWAKE_VERSION "1.2"

// ---------- Matrice 4 x MAX7219 (SPI logiciel, sortie seule) ----------
#define MATRICE_DIN    39
#define MATRICE_CLK    40
#define MATRICE_CS     41
#define MATRICE_NB      4      // 4 modules 8x8 chaînés, posés en carré 2x2 = 16x16 pixels
#define MATRICE_FLIP_LR true   // à inverser si chaque module est en miroir
#define MATRICE_FLIP_UD true   // à inverser si chaque module est à l'envers

// Position de chaque module dans le carré 2x2.
// Les modules sont numérotés comme dans l'ancien bandeau 1x4 vu de face :
// 0 = le plus à gauche ... 3 = le plus à droite (celui qui reçoit DIN).
// X : 0 = colonne de gauche, 1 = droite. Y : 0 = ligne du haut, 1 = bas.
// ROT180 : 1 si le module est retourné (tête en bas).
//
// Montage par défaut "Z" (voir CABLAGE.md) : moitié gauche du bandeau en haut,
// moitié droite en bas, même sens.
//      [0][1]
//      [2][3] <- DIN
#define TUILE_X      { 0, 1, 0, 1 }
#define TUILE_Y      { 0, 0, 1, 1 }
#define TUILE_ROT180 { 0, 0, 0, 0 }
// Montage "serpentin" (fils de liaison plus courts, côté gauche) :
//   #define TUILE_X      { 1, 0, 0, 1 }
//   #define TUILE_Y      { 0, 0, 1, 1 }
//   #define TUILE_ROT180 { 1, 1, 0, 0 }

// ---------- RTC DS1302 (liaison 3 fils) ----------
#define RTC_CLK        45
#define RTC_DAT        48
#define RTC_RST        47

// ---------- Boutons (vers GND, pull-up interne) ----------
#define BTN1_PIN        1      // BTN1 : "MENU / SUIVANT"  (+ appui long = sortir)
#define BTN2_PIN        2      // BTN2 : "+ / CHANGER"     (maintenu = défilement rapide)

// ---------- Écran OLED SSD1306 128x64 (I2C) ----------
#define OLED_SDA        8
#define OLED_SCL        9
#define OLED_ADRESSE 0x3C

// ---------- Buzzer passif (LEDC) ----------
#define BUZZER_PIN     18
#define BUZZER_CANAL    0      // canal LEDC réservé au buzzer (aucune autre PWM)

// ---------- HC-SR04 ----------
#define US_TRIG        13
#define US_ECHO        14      // en direct : HC-SR04 alimenté en 3,3 V, ECHO sort en 3,3 V
#define US_SEUIL_CM    10.0f   // à moins de 10 cm : toujours considéré comme une main
#define US_ECART_CM     8.0f   // la main doit être au moins 8 cm plus près que la référence
#define US_PORTEE_SANS_REF_CM 150.0f // si aucune référence (rien devant) : tout objet < 1,5 m

// ---------- Temps ----------
#define CYCLE_MELODIE_MS 10000UL   // ET4.4 / ET4.6 : la mélodie est relancée toutes les 10 s
#define APPUI_LONG_MS     800UL    // durée d'un appui long
#define MENU_TIMEOUT_MS 30000UL    // retour automatique à l'horloge après 30 s sans appui

// ---------- Luminosité de la matrice (0 à 15) ----------
#define LUM_JOUR   5
#define LUM_NUIT   0               // entre 22h et 7h
