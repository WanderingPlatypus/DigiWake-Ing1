"""Génère un SVG par algorigramme dans le dossier donné.
    python3 gen_svg.py <dossier>             -> algorigrammes simples (1 par module)
    python3 gen_svg.py <dossier> detailles   -> algorigrammes détaillés (1 par fonction)
"""
import sys, os
sys.dont_write_bytecode = True
if len(sys.argv) > 2 and sys.argv[2] == "detailles":
    from algorigrammes_detailles import A
else:
    from algorigrammes import A
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for nom, a in A.items():
    svg, W, H = a.svg()
    open(os.path.join(out, nom + ".svg"), "w").write(svg)
    print(f"{nom}: {W:.0f} x {H:.0f}")
