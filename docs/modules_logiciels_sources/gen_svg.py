"""Génère un SVG par algorigramme dans le dossier donné."""
import sys, os
sys.dont_write_bytecode = True
from algorigrammes import A
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for nom, a in A.items():
    svg, W, H = a.svg()
    open(os.path.join(out, nom + ".svg"), "w").write(svg)
    print(f"{nom}: {W:.0f} x {H:.0f}")
