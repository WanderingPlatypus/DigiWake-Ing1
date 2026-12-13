# Reproduit fidèlement l'affichage du firmware DigiWake v1.2 (matrice 16x16 + OLED 128x64)
import math

POLICE_M = [
  [0x3E,0x41,0x41,0x41,0x3E],[0x00,0x42,0x7F,0x40,0x00],[0x42,0x61,0x51,0x49,0x46],
  [0x21,0x41,0x45,0x4B,0x31],[0x18,0x14,0x12,0x7F,0x10],[0x27,0x45,0x45,0x45,0x39],
  [0x3C,0x4A,0x49,0x49,0x30],[0x01,0x71,0x09,0x05,0x03],[0x36,0x49,0x49,0x49,0x36],
  [0x06,0x49,0x49,0x29,0x1E],[0,0,0,0,0]]
VIDE = 10
CX = [2, 9, 2, 9]; CY = [0, 0, 9, 9]
BARRE_X = [0,1,2,3,4,5,6,9,10,11,12,13,14,15]
SORTIE_MS, ENTREE_DEB, ENTREE_MS, DECALAGE_MS = 300, 150, 900, 140

def ressort(t): return 1 - math.exp(-3.5*t)*math.cos(2.5*math.pi*t)
def y_ancien(e):
    if e <= 0: return 0
    if e >= SORTIE_MS: return 8
    u = e/SORTIE_MS; return int(round(14*u*u - 6*u))
def y_nouveau(e):
    d = e - ENTREE_DEB
    if d <= 0: return -8
    if d >= ENTREE_MS: return 0
    return int(round(-8*(1-ressort(d/ENTREE_MS))))

class Img:
    def __init__(s): s.p = set()
    def on(s, x, y):
        if 0 <= x < 16 and 0 <= y < 16: s.p.add((x, y))

def chiffre(img, i, n, dy=0, ecrase=0):
    for c in range(5):
        col = POLICE_M[n][c]
        if ecrase > 0:
            bas = col & 0x70; haut = col & (0x03 if ecrase >= 2 else 0x07)
            col = bas | (haut << ecrase)
        for r in range(7):
            yy = r + dy
            if yy < 0 or yy > 6: continue
            if col & (1 << r): img.on(CX[i]+c, CY[i]+yy)

def matrice(h, m, seconde=None, demi_s=True, cloche=False, cloche_visible=True,
            pm=False, f24=True, cache_h=False, cache_m=False, tout_cache=False, anim=None):
    """anim : dict {i: (ancien, nouveau, e_ms)} pour dessiner une case en cours d'animation"""
    img = Img()
    ha = h if f24 else (h % 12 or 12)
    ch = [VIDE if (not f24 and ha < 10) else ha//10, ha % 10, m//10, m % 10]
    if not tout_cache:
        for i in range(4):
            if (cache_h and i < 2) or (cache_m and i >= 2): continue
            if anim and i in anim:
                a, n, e = anim[i]
                if e < 0: chiffre(img, i, a); continue
                ya = y_ancien(e)
                if ya < 8: chiffre(img, i, a, ya)
                yn = y_nouveau(e)
                if yn > 0: chiffre(img, i, n, 0, min(yn, 2))
                else: chiffre(img, i, n, yn)
            else:
                chiffre(img, i, ch[i])
    if seconde is not None:
        s = seconde
        n1 = s*14//30 + 1 if s < 30 else 14
        n2 = 0 if s < 30 else (s-30)*14//30 + 1
        for k in range(n1): img.on(BARRE_X[k], 7)
        for k in range(n2): img.on(BARRE_X[k], 8)
    if seconde is None or demi_s:
        for x in (7, 8):
            for y in (7, 8): img.on(x, y)
    if cloche and cloche_visible: img.on(0, 0)
    if pm: img.on(15, 0)
    return img

def svg_matrice(img, taille=150, legende=None, surligne=None):
    """surligne : liste de (x0,y0,x1,y1,couleur) rectangles en coordonnées pixels"""
    pas = taille/16.8
    gap = pas*0.8
    def pos(v): return v*pas + (gap if v >= 8 else 0) + pas*0.5
    W = 16*pas + gap
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 {W+12:.1f} {W+12:.1f}" width="{taille}" height="{taille}">',
           f'<rect x="-6" y="-6" width="{W+12:.1f}" height="{W+12:.1f}" rx="6" fill="#1b1b1f"/>']
    for mx in range(2):
        for my in range(2):
            x0 = mx*(8*pas+gap); y0 = my*(8*pas+gap)
            out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{8*pas:.1f}" height="{8*pas:.1f}" fill="#0d0d10" rx="2"/>')
    if surligne:
        for (x0,y0,x1,y1,c) in surligne:
            a = pos(x0)-pas*0.5; b = pos(y0)-pas*0.5
            out.append(f'<rect x="{a-1:.1f}" y="{b-1:.1f}" width="{pos(x1)-pos(x0)+pas+2:.1f}" height="{pos(y1)-pos(y0)+pas+2:.1f}" fill="none" stroke="{c}" stroke-width="1.6" rx="2"/>')
    r = pas*0.36
    for y in range(16):
        for x in range(16):
            if (x, y) in img.p:
                out.append(f'<circle cx="{pos(x):.1f}" cy="{pos(y):.1f}" r="{r:.2f}" fill="#ff3b2f"/>')
            else:
                out.append(f'<circle cx="{pos(x):.1f}" cy="{pos(y):.1f}" r="{r:.2f}" fill="#2a1d1d"/>')
    out.append('</svg>')
    s = ''.join(out)
    if legende:
        s = f'<figure class="mx"><div>{s}</div><figcaption>{legende}</figcaption></figure>'
    return s

# ------------------------------------------------------------------ OLED
CARS = " 0123456789:=-ABCDEFGHIJKLMNOPQRSTUVWXYZ></.+"
POLICE_O = [
  [0,0,0,0,0],
  [0x3E,0x51,0x49,0x45,0x3E],[0x00,0x42,0x7F,0x40,0x00],[0x42,0x61,0x51,0x49,0x46],
  [0x21,0x41,0x45,0x4B,0x31],[0x18,0x14,0x12,0x7F,0x10],[0x27,0x45,0x45,0x45,0x39],
  [0x3C,0x4A,0x49,0x49,0x30],[0x01,0x71,0x09,0x05,0x03],[0x36,0x49,0x49,0x49,0x36],
  [0x06,0x49,0x49,0x29,0x1E],
  [0x00,0x36,0x36,0x00,0x00],[0x14,0x14,0x14,0x14,0x14],[0x08,0x08,0x08,0x08,0x08],
  [0x7E,0x11,0x11,0x11,0x7E],[0x7F,0x49,0x49,0x49,0x36],[0x3E,0x41,0x41,0x41,0x22],
  [0x7F,0x41,0x41,0x22,0x1C],[0x7F,0x49,0x49,0x49,0x41],[0x7F,0x09,0x09,0x09,0x01],
  [0x3E,0x41,0x49,0x49,0x7A],[0x7F,0x08,0x08,0x08,0x7F],[0x00,0x41,0x7F,0x41,0x00],
  [0x20,0x40,0x41,0x3F,0x01],[0x7F,0x08,0x14,0x22,0x41],[0x7F,0x40,0x40,0x40,0x40],
  [0x7F,0x02,0x0C,0x02,0x7F],[0x7F,0x04,0x08,0x10,0x7F],[0x3E,0x41,0x41,0x41,0x3E],
  [0x7F,0x09,0x09,0x09,0x06],[0x3E,0x41,0x51,0x21,0x5E],[0x7F,0x09,0x19,0x29,0x46],
  [0x46,0x49,0x49,0x49,0x31],[0x01,0x01,0x7F,0x01,0x01],[0x3F,0x40,0x40,0x40,0x3F],
  [0x1F,0x20,0x40,0x20,0x1F],[0x3F,0x40,0x38,0x40,0x3F],[0x63,0x14,0x08,0x14,0x63],
  [0x07,0x08,0x70,0x08,0x07],[0x61,0x51,0x49,0x45,0x43],
  [0x00,0x41,0x22,0x14,0x08],[0x08,0x14,0x22,0x41,0x00],[0x20,0x10,0x08,0x04,0x02],
  [0x00,0x60,0x60,0x00,0x00],[0x08,0x08,0x3E,0x08,0x08]]

class Oled:
    def __init__(s): s.b = [0]*1024
    def idx(s, c):
        c = c.upper()
        return CARS.index(c) if c in CARS else 0
    def texte(s, x, page, txt):
        for ch in txt:
            if x > 122: break
            g = POLICE_O[s.idx(ch)]
            for c in range(5): s.b[page*128+x+c] = g[c]
            x += 6
    def grand(s, x, page, txt):
        for ch in txt:
            if x > 117: break
            g = POLICE_O[s.idx(ch)]
            for c in range(5):
                et = 0
                for b in range(8):
                    if g[c] & (1 << b): et |= 3 << (2*b)
                for d in range(2):
                    s.b[page*128+x+2*c+d] = et & 0xFF
                    s.b[(page+1)*128+x+2*c+d] = et >> 8
            x += 12
    def inverser(s, page):
        for x in range(128): s.b[page*128+x] ^= 0xFF
    def svg(s, largeur=300, legende=None):
        e = largeur/128
        parts = []
        for page in range(8):
            for x in range(128):
                v = s.b[page*128+x]
                for bit in range(8):
                    if v & (1 << bit):
                        y = page*8+bit
                        parts.append(f'M{x},{y}h1v1h-1z')
        h = largeur*64/128
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 136 72" width="{largeur+2*4*e:.0f}" height="{h+2*4*e:.0f}">'
               f'<rect x="-4" y="-4" width="136" height="72" rx="3" fill="#05070a"/>'
               f'<path d="{"".join(parts)}" fill="#8fd8ff" shape-rendering="crispEdges"/></svg>')
        if legende:
            svg = f'<figure class="ol"><div>{svg}</div><figcaption>{legende}</figcaption></figure>'
        return svg

def fmt(h, m, f24):
    if f24: return f"{h:02d}:{m:02d}"
    return f"{(h%12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"

def oled_horloge(jour="LUN", date="14/12/2026", actif=True, rh=7, rm=0, f24=True,
                 snooze=None, mel="FRERE JACQUES", snz=5):
    o = Oled()
    o.texte(0, 0, f"{jour} {date}")
    o.texte(0, 2, "REVEIL"); o.texte(44, 2, "ON" if actif else "OFF")
    o.grand(0, 3, fmt(rh, rm, f24))
    if snooze: o.texte(0, 5, f"SNOOZE -> {snooze}")
    o.texte(0, 6, f"MEL: {mel}")
    o.texte(0, 7, f"SNOOZE {snz} MIN   {'24H' if f24 else '12H'}")
    return o

NOMS = ["HEURE", "MINUTES", "REVEIL : HEURE", "REVEIL : MINUTES",
        "REVEIL ON/OFF", "FORMAT", "MELODIE", "DUREE SNOOZE"]

def oled_menu(item, h=7, m=30, f24=True, actif=True, mel="FRERE JACQUES", snz=5):
    o = Oled()
    o.texte(0, 0, f"REGLAGES      {item+1}/8"); o.inverser(0)
    o.texte(0, 2, NOMS[item])
    if item <= 3:
        o.grand(0, 4, fmt(h, m, f24))
        ha = h if f24 else ((h % 12) or 12)
        n = 2 if (f24 or ha >= 10) else 1
        if item in (0, 2): o.texte(0, 6, "----" if n == 2 else "--")
        else: o.texte((n+1)*12, 6, "----")
    elif item == 4: o.grand(0, 4, "ON" if actif else "OFF")
    elif item == 5: o.grand(0, 4, "24H" if f24 else "12H AM/PM")
    elif item == 6: o.texte(0, 4, mel)
    elif item == 7: o.grand(0, 4, f"{snz} MIN")
    o.texte(0, 7, "B1:SUIV B2:+ LONG:OK")
    return o

def oled_sonnerie(h=7, m=0, f24=True):
    o = Oled()
    o.grand(16, 1, "DEBOUT !")
    o.texte(40, 3, fmt(h, m, f24))
    o.texte(0, 5, "MAIN   = SNOOZE"); o.texte(0, 6, "BOUTON = STOP")
    return o
