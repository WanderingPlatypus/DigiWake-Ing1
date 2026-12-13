"""
algo.py - Petit moteur de dessin d'algorigrammes (symboles ISO 5807) en SVG.

Chaque algorigramme est décrit dans algorigrammes.py : des blocs placés sur une
grille (colonne, ligne) et des flèches entre blocs. Ce fichier ne fait que le dessin.

Symboles :
  term  terminaison (début / fin / retour)      rectangle à bouts arrondis
  proc  traitement                               rectangle
  sub   sous-programme (appel de fonction)      rectangle à doubles côtés
  io    entrée / sortie (broche, série, I2C...) parallélogramme
  dec   décision (test)                          losange
"""
from html import escape

FONT = "Inter, 'DejaVu Sans', Arial, sans-serif"
FS = 13            # taille du texte dans les blocs
CW = 7.1           # largeur moyenne d'un caractère (px)
LH = 16            # hauteur d'une ligne de texte
GAP = 16           # palier horizontal au-dessus d'un bloc d'arrivée

STYLE = {
    "term": ("#dfe8f5", "#1f3b63"),
    "proc": ("#ffffff", "#222222"),
    "sub":  ("#efe8f8", "#3d2a63"),
    "io":   ("#e4f3e8", "#1f5130"),
    "dec":  ("#fff4d1", "#6b4e00"),
}


class Bloc:
    def __init__(self, ident, kind, text, c, r, w=None):
        self.id, self.kind, self.c, self.r = ident, kind, c, r
        self.lines = text.split("\n")
        n = max(len(l) for l in self.lines)
        k = len(self.lines)
        if kind == "dec":
            self.w = w or max(170, n * CW + 74)
            self.h = max(62, k * LH + 42)
        elif kind == "term":
            self.w = w or max(130, n * CW + 40)
            self.h = max(38, k * LH + 18)
        elif kind == "io":
            self.w = w or max(170, n * CW + 52)
            self.h = max(42, k * LH + 20)
        elif kind == "sub":
            self.w = w or max(170, n * CW + 46)
            self.h = max(42, k * LH + 20)
        else:
            self.w = w or max(160, n * CW + 30)
            self.h = max(42, k * LH + 20)

    def place(self, colw, rowh, mx, my):
        self.cx = mx + self.c * colw
        self.cy = my + self.r * rowh
        self.left, self.right = self.cx - self.w / 2, self.cx + self.w / 2
        self.top, self.bot = self.cy - self.h / 2, self.cy + self.h / 2


class Algo:
    def __init__(self, nom, titre, colw=250, rowh=82):
        self.nom, self.titre = nom, titre
        self.colw, self.rowh = colw, rowh
        self.blocs, self.fleches = {}, []

    # ---- description ----
    def b(self, ident, kind, text, c, r, w=None):
        self.blocs[ident] = Bloc(ident, kind, text, c, r, w)
        return self

    def f(self, a, b, label=None, side="b", via=None, enter="t"):
        self.fleches.append((a, b, label, side, via, enter))
        return self

    # ---- tracé des flèches (segments horizontaux / verticaux) ----
    def _route(self, a, b, side, via, enter):
        A, B = self.blocs[a], self.blocs[b]
        if side == "b":
            p0 = (A.cx, A.bot)
        elif side == "r":
            p0 = (A.right, A.cy)
        else:
            p0 = (A.left, A.cy)
        pts = [p0]
        if via is not None:
            gx = self.mx + via * self.colw
            if side == "b":
                pts += [(p0[0], p0[1] + 14), (gx, p0[1] + 14)]
            else:
                pts.append((gx, p0[1]))
            if enter == "t":
                yy = B.top - GAP
                pts += [(gx, yy), (B.cx, yy), (B.cx, B.top)]
            else:
                ex = B.left if enter == "l" else B.right
                pts += [(gx, B.cy), (ex, B.cy)]
        else:
            if enter == "t":
                if side == "b":
                    if abs(p0[0] - B.cx) < 1:
                        pts.append((B.cx, B.top))
                    else:
                        yy = B.top - GAP
                        pts += [(p0[0], yy), (B.cx, yy), (B.cx, B.top)]
                else:
                    pts += [(B.cx, p0[1]), (B.cx, B.top)]
            else:
                ex = B.left if enter == "l" else B.right
                if side == "b":
                    pts += [(p0[0], B.cy), (ex, B.cy)]
                else:
                    pts.append((ex, B.cy))
        # supprime les points en double
        out = [pts[0]]
        for p in pts[1:]:
            if abs(p[0] - out[-1][0]) > 0.5 or abs(p[1] - out[-1][1]) > 0.5:
                out.append(p)
        return out, p0

    # ---- dessin ----
    def _forme(self, B):
        fill, stroke = STYLE[B.kind]
        x, y, w, h = B.left, B.top, B.w, B.h
        a = f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"'
        if B.kind == "term":
            s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" {a}/>'
        elif B.kind == "proc":
            s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" {a}/>'
        elif B.kind == "sub":
            s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" {a}/>'
                 f'<line x1="{x+9:.1f}" y1="{y:.1f}" x2="{x+9:.1f}" y2="{y+h:.1f}" stroke="{stroke}" stroke-width="1.4"/>'
                 f'<line x1="{x+w-9:.1f}" y1="{y:.1f}" x2="{x+w-9:.1f}" y2="{y+h:.1f}" stroke="{stroke}" stroke-width="1.4"/>')
        elif B.kind == "io":
            k = 14
            s = (f'<polygon points="{x+k:.1f},{y:.1f} {x+w:.1f},{y:.1f} {x+w-k:.1f},{y+h:.1f} {x:.1f},{y+h:.1f}" {a}/>')
        else:
            s = (f'<polygon points="{B.cx:.1f},{y:.1f} {x+w:.1f},{B.cy:.1f} {B.cx:.1f},{y+h:.1f} {x:.1f},{B.cy:.1f}" {a}/>')
        n = len(B.lines)
        y0 = B.cy - (n - 1) * LH / 2 + 4.5
        t = "".join(
            f'<text x="{B.cx:.1f}" y="{y0 + i*LH:.1f}" text-anchor="middle">{escape(l)}</text>'
            for i, l in enumerate(B.lines))
        return s + t

    def svg(self):
        self.mx = 0
        for B in self.blocs.values():
            B.place(self.colw, self.rowh, 0, 0)
        routes = []
        for (a, b, label, side, via, enter) in self.fleches:
            pts, p0 = self._route(a, b, side, via, enter)
            routes.append((pts, p0, label, side))
        # boîte englobante
        xs, ys = [], []
        for B in self.blocs.values():
            xs += [B.left, B.right]; ys += [B.top, B.bot]
        for pts, *_ in routes:
            xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        pad = 26
        x0, y0 = min(xs) - pad, min(ys) - pad - 34
        W, H = max(xs) - x0 + pad, max(ys) - y0 + pad
        W = max(W, len(self.titre) * 7.6 + 2 * pad)

        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {W:.1f} {H:.1f}" '
               f'width="{W:.0f}" height="{H:.0f}" font-family="{FONT}" font-size="{FS}">',
               '<defs><marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
               'orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="#222"/></marker></defs>',
               f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{W:.1f}" height="{H:.1f}" fill="#ffffff"/>',
               f'<text x="{x0+pad:.1f}" y="{y0+pad+4:.1f}" font-size="15" font-weight="700" fill="#1f3b63">{escape(self.titre)}</text>']
        for pts, p0, label, side in routes:
            d = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts)
            out.append(f'<polyline points="{d}" fill="none" stroke="#222" stroke-width="1.5" marker-end="url(#fl)"/>')
        for B in self.blocs.values():
            out.append(self._forme(B))
        for pts, p0, label, side in routes:
            if not label:
                continue
            if side == "b":
                lx, ly, anc = p0[0] + 7, p0[1] + 14, "start"
            elif side == "r":
                lx, ly, anc = p0[0] + 6, p0[1] - 6, "start"
            else:
                lx, ly, anc = p0[0] - 6, p0[1] - 6, "end"
            out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anc}" font-size="12" '
                       f'font-weight="700" fill="#8a1c1c">{escape(label)}</text>')
        out.append("</svg>")
        return "\n".join(out), W, H
