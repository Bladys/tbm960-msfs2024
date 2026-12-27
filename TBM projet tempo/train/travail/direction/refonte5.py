S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:90], t.count(a)); t = t.replace(a, b)


rem('p = p + revolution([(-.06, .165), (-.06, .235), (.012, .235), (.014, .205), (.014, .165)], 16, "train_blanc", ferme=True, fins=["cadmium_jaune", "train_blanc", "train_blanc", "cadmium_jaune", "cadmium_jaune"])', 'p = p + revolution([(-.03, .165), (-.03, .235), (.013, .235), (.013, .20), (.004, .165)], 14, "train_blanc", ferme=True, fins=["cadmium_jaune", "train_blanc", "train_blanc", "cadmium_jaune", "cadmium_jaune"])')
rem('(Z_JOINT, .675), (Z_JOINT, 0)], 22, fin, seuil=30)', '(Z_JOINT, .675), (Z_JOINT, 0)], 20, fin, seuil=30)'); rem('(zc - .53, rt + .012)], 20, "mastic_creme"', '(zc - .53, rt + .012)], 18, "mastic_creme"')
rem('p = p + revolution([(zc - .55, rc - .20), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .57, r - .06), (zc - .30, r - .06)], 28,', 'p = p + revolution([(zc - .55, rc - .20), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .50, r - .06)], 28,')
rem('pr = [(z, 0), (z, r1 - .012), (z + .012, r1), (3.50, r1)', 'pr = [(z, 0), (z, r1), (3.50, r1)'); rem('pr = [(z, 0), (z, .300), (z + .015, .325), (z + .17, .325)', 'pr = [(z, 0), (z, .322), (z + .17, .325)')
rem('C = arc(0, 0, .766, 97.3, 278.2, 13)', 'C = arc(0, 0, .766, 97.3, 278.2, 14)'); rem('arc(a[0], a[1], .733, -130, 70, 13)', 'arc(a[0], a[1], .733, -130, 70, 14.5)'); rem('arc(b[0], b[1], .717, 15, 118, 13)', 'arc(b[0], b[1], .717, 15, 118, 15)'); rem("roulement(R, e, r, ri, n=17)", "roulement(R, e, r, ri)")
rem('revolution([(h - .02, 0), (h - .02, .195), (h + .006, .195), (h + .012, .185), (h + .012, .13), (h - .010, .12), (h - .010, 0)], 14, "acier_usine", seuil=30)', 'revolution([(h - .02, 0), (h - .02, .195), (h + .010, .19), (h + .012, .13), (h - .010, .115), (h - .010, 0)], 12, "acier_usine", seuil=30)')
rem('(y + .032, .755)], 26, "joint_brun"', '(y + .032, .755)], 22, "joint_brun"'); rem('(-e * .45, .312)], 16, "acier_phosphate", ferme=True, seuil=25)', '(-e * .45, .312)], 14, "acier_phosphate", ferme=True, seuil=25)')
rem('def rondelle(z, r, e=.05, n=10, fin="visserie"):', 'def rondelle(z, r, e=.05, n=9, fin="visserie"):')
rem('"g", 1020, pas=.042, vif=.03)', '"g", 980, pas=.042, vif=.03)'); rem('"g", 960, pas=.042, vif=.03)', '"g", 920, pas=.042, vif=.03)'); rem('"g", 1420, pas=.042, vif=.03)', '"g", 1360, pas=.042, vif=.03)'); rem('"DIR_CAME", 1980, pas=.042)', '"DIR_CAME", 1920, pas=.042)'); rem('"DIR_SUPPORT_RELAIS", 720,', '"DIR_SUPPORT_RELAIS", 660,')
open(S, "w", encoding="utf-8", newline="\n").write(t); print(len(t.splitlines()))
