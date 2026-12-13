/*
  melodies.h - Mélodies du réveil (ET3.6, ET4.3, ET4.4, ET4.5)
  ------------------------------------------------------------
  Chaque mélodie est un tableau constant de notes {fréquence en Hz, durée en ms}.
  Le mot-clé "const" place ces tableaux dans la mémoire Flash de l'ESP32-S3
  (et non en RAM), comme demandé par ET4.5.
  Une fréquence de 0 = silence. Chaque mélodie dure moins de 10 s (ET4.4).
*/
#pragma once
#include <Arduino.h>

struct Note {
  uint16_t freq;   // Hz (0 = silence)
  uint16_t duree;  // ms
};

// Notes (octaves 4 et 5)
#define DO4 262
#define RE4 294
#define MI4 330
#define FA4 349
#define SOL4 392
#define LA4 440
#define SI4 494
#define DO5 523
#define RE5 587
#define MI5 659
#define FA5 698
#define SOL5 784
#define LA5 880
#define SIL 0

// --- Mélodie 1 : "Frère Jacques" (air traditionnel) ~ 7,2 s ---
static const Note MELO_FRERE_JACQUES[] PROGMEM = {
  {DO4,400},{RE4,400},{MI4,400},{DO4,400},
  {DO4,400},{RE4,400},{MI4,400},{DO4,400},
  {MI4,400},{FA4,400},{SOL4,800},
  {MI4,400},{FA4,400},{SOL4,800},
};

// --- Mélodie 2 : "Au clair de la lune" (air traditionnel) ~ 8 s ---
static const Note MELO_CLAIR_LUNE[] PROGMEM = {
  {DO4,500},{DO4,500},{DO4,500},{RE4,500},
  {MI4,1000},{RE4,1000},
  {DO4,500},{MI4,500},{RE4,500},{RE4,500},
  {DO4,2000},
};

// --- Mélodie 3 : "Lever de soleil", arpège doux qui monte ~ 6,4 s ---
static const Note MELO_LEVER_SOLEIL[] PROGMEM = {
  {DO4,300},{MI4,300},{SOL4,300},{DO5,600},{SIL,200},
  {RE4,300},{FA4,300},{LA4,300},{RE5,600},{SIL,200},
  {MI4,300},{SOL4,300},{SI4,300},{MI5,600},{SIL,200},
  {SOL5,1200},
};

// --- Mélodie 4 : "Tetris" = Korobeiniki (chanson populaire russe) ~ 9,6 s ---
// Noire = 300 ms, croche = 150 ms
static const Note MELO_TETRIS[] PROGMEM = {
  {MI5,300},{SI4,150},{DO5,150},{RE5,300},{DO5,150},{SI4,150},
  {LA4,300},{LA4,150},{DO5,150},{MI5,300},{RE5,150},{DO5,150},
  {SI4,450},{DO5,150},{RE5,300},{MI5,300},
  {DO5,300},{LA4,300},{LA4,600},
  {RE5,450},{FA5,150},{LA5,300},{SOL5,150},{FA5,150},
  {MI5,450},{DO5,150},{MI5,300},{RE5,150},{DO5,150},
  {SI4,300},{SI4,150},{DO5,150},{RE5,300},{MI5,300},
  {DO5,300},{LA4,300},{LA4,600},
};

// --- Mélodie 5 : "Machine à laver" = air de fin de cycle des lave-linge Samsung,
// arrangement de "Die Forelle" (La Truite, Schubert). Transcrit de la partition
// fournie (La majeur). Accéléré à noire = 240 ms pour tenir en moins de 10 s (ET4.4) ~ 9,5 s ---
#define MI4b 311
#define FAd4 370
#define SOLd4 415
#define DOd5 554
static const Note MELO_FORELLE[] PROGMEM = {
  {MI4,120},                                                            // levée
  {LA4,120},{LA4,120},{DOd5,120},{DOd5,120},{LA4,240},{MI4,120},{MI4,120},
  {MI4,180},{MI4,60},{SI4,60},{LA4,60},{SOLd4,60},{FAd4,60},{MI4,240},{SIL,120},{MI4,120},
  {LA4,120},{LA4,120},{DOd5,120},{DOd5,120},{LA4,240},{MI4,120},{LA4,120},
  {SOLd4,120},{FAd4,60},{SOLd4,60},{LA4,120},{MI4b,120},{MI4,240},{SIL,120},{MI4,120},
  {SOLd4,120},{SOLd4,120},{LA4,60},{SOLd4,60},{FAd4,60},{SOLd4,60},{LA4,240},{MI4,120},{LA4,120},
  {SOLd4,120},{SOLd4,120},{SOLd4,60},{RE5,60},{SI4,60},{SOLd4,60},{LA4,240},{SIL,120},{LA4,120},
  {FAd4,120},{FAd4,120},{FAd4,120},{LA4,120},{LA4,240},{MI4,120},{MI4,120},
  {MI4,180},{MI4,60},{SI4,120},{SOLd4,120},{LA4,240},{SIL,120},{LA4,120},
  {SOLd4,60},{FAd4,60},{FAd4,120},{FAd4,60},{LA4,60},{SOLd4,60},{SI4,60},{LA4,240},{MI4,120},{MI4,120},
  {MI4,180},{MI4,60},{SI4,120},{SOLd4,120},{LA4,480},
};

struct Melodie {
  const char *nom;      // nom affiché sur l'OLED (majuscules, police 5x7)
  const Note *notes;
  uint8_t     nbNotes;
};

static const Melodie MELODIES[] = {
  { "FRERE JACQUES", MELO_FRERE_JACQUES, sizeof(MELO_FRERE_JACQUES) / sizeof(Note) },
  { "CLAIR DE LUNE", MELO_CLAIR_LUNE,    sizeof(MELO_CLAIR_LUNE)    / sizeof(Note) },
  { "LEVER SOLEIL",  MELO_LEVER_SOLEIL,  sizeof(MELO_LEVER_SOLEIL)  / sizeof(Note) },
  { "TETRIS",        MELO_TETRIS,        sizeof(MELO_TETRIS)        / sizeof(Note) },
  { "MACHINE LAVER", MELO_FORELLE,       sizeof(MELO_FORELLE)       / sizeof(Note) },
};
static const uint8_t NB_MELODIES = sizeof(MELODIES) / sizeof(Melodie);
