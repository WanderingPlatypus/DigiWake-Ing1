/*
  matrice.h - Affichage de l'heure sur 4 matrices 8x8 MAX7219 en carré 2x2 (FS2)
  ----------------------------------------------------------------------------
  Écran de 16 x 16 pixels :
     lignes 0-6   : les heures (2 chiffres 5x7)
     ligne 7      : barre des secondes 0 à 29 (bas des 2 modules du haut)
     ligne 8      : barre des secondes 30 à 59 (haut des 2 modules du bas)
     lignes 9-15  : les minutes (2 chiffres 5x7)
  Les deux barres se remplissent de gauche à droite (EF2 / ET2.2).
  Coin haut-gauche = réveil activé (clignote pendant un snooze),
  coin haut-droit = PM en mode 12h.
*/
#pragma once
#include <Arduino.h>

#define CHIFFRE_VIDE 10    // case vide (ex : dizaine d'heure en mode 12h)

struct AffichageMatrice {
  uint8_t chiffres[4];     // H H M M (0-9 ou CHIFFRE_VIDE)
  int8_t  seconde;         // 0-59 (barre de progression), -1 = pas de barre (réglage)
  bool    cloche;          // réveil activé (ET5.2)
  bool    clocheClignote;  // snooze en attente
  bool    pm;              // allume l'indicateur PM
  uint8_t champClignotant; // 0 = aucun, 1 = heures, 2 = minutes (réglage ET3.1)
  bool    sonnerie;        // l'alarme sonne : les chiffres clignotent
  bool    animer;          // animation de défilement quand un chiffre change
};

void matriceInit();
void matriceAfficher(const AffichageMatrice &a);  // mémorise ce qu'il faut afficher
void matriceRafraichir();                         // dessine (appel fréquent, ~60 fps max)
void matriceLuminosite(uint8_t niveau);           // 0..15
void matriceReinit();                             // ré-envoie la config des MAX7219
void matriceTest(bool on);                        // mode test : toutes les LEDs
const uint16_t *matriceImage();                   // image 16x16 actuelle (bit x = colonne x)
