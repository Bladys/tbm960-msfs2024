import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
("def goutte(x0, a0, a1, w, h, ep=.045, n=9):", "def goutte(x0, a0, a1, w, h, ep=.055, n=9):"),
('"""coque en goutte posee sous la peau, ouverte derriere ; l\'interieur est noir"""', '"""coque en goutte posee sous la peau, ouverte derriere ; l\'interieur est noir. Le nez est assez rond pour que les deux tiges, a 10 mm de part et d\'autre du milieu, sortent de la peau sans toucher son bord a -14 deg"""'),
("* math.pi / 2) ** .54 if t > 0 else 0.0", "* math.pi / 2) ** .40 if t > 0 else 0.0"),
("g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .78, .05)", "g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .95, .05)"),
])
