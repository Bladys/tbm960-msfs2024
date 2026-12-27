import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "cotes_aile.py", [
 ("SPOILER_REPOS = 1.5      # axe : 30 mm DEVANT le bord avant et 12,5 sous l'extrados ; au neutre la plaque est deja levee de 1,5 deg (bord arriere a 2 mm au-dessus de la peau)",
  "SPOILER_REPOS = 2.4      # axe : 30 mm DEVANT le bord avant et 12,5 sous l'extrados ; au neutre la plaque est deja levee de 2,4 deg (bord arriere vers 4,5 mm au-dessus de la peau) : milieu entre le gauche (7,2 mm +-2) et le droit (au ras) de DGA 1372 au sol [M]"),
 ("_LOI = pchip([-20, -10, 0, 5, 10, 15], [-1.5, -1.5, 0, 11.0, 28.5, 56.5])           # aileron -> spoiler (deg en plus du neutre) : 58 deg pour +15 [O] ; 30 pour +10 [M] ; plaque dans la peau quand l'aileron descend",
  "_LOI = pchip([-20, -10, 0, 5, 10, 15], [-2.4, -2.4, 0, 10.1, 27.6, 55.6])           # aileron -> spoiler (deg en plus du neutre) ; angles totaux : 58 deg pour +15 [O], 30 pour +10 [M], 12,5 pour +5, 0 a partir de -10 : plaque dans la peau quand l'aileron descend"),
])
applique(A + "mouv_aile_gauchissement.py", [
 ('''    "TAB_TIGE_1": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[0])),
''', '''    "AILERON_JOINT": dict(anim="aileron", parent="AILE", origine=tuple(G.AILERON_I)),
    "TAB_TIGE_1": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[0])),
'''),
 ('''            "TAB_TIGE_1": A @ pose_tige(0, e["tab"]),''', '''            "AILERON_JOINT": G.tourne_aileron(max(float(e["aileron"]), 0.0)),      # fond sombre du joint avant : il reste sous la levre quand l'aileron descend (le nez blanc sort derriere lui), il rentre sous elle avec l'aileron quand il monte
            "TAB_TIGE_1": A @ pose_tige(0, e["tab"]),'''),
])
