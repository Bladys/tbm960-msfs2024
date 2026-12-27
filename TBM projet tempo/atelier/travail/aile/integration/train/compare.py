import sys; R0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'; sys.dont_write_bytecode = True; sys.path[:0] = [R0 + 'travail/aile/jambe', R0 + 'commun', R0 + 'aile']
import numpy as np, cale
cale.charge(R0 + 'travail/aile/integration/train/train.npz'); S = R0 + 'travail/aile/integration/train/vues/'; Z = cale.Z
# seulement le train (jambe, bielle, roue) : l'aile et la porte ne servent pas ici
sans = tuple(n for n in map(str, Z["noms"]) if not n.startswith(("JAMBE", "PORTE_BIELLE", "ROUEP")))
cale.fais("b", dict(amorti=.64), (560, 200, 860, 560), 3, S + "comp_b.png", sans, "tout"); cale.fais("b", dict(amorti=.64), (640, 240, 860, 360), 6, S + "comp_b_chape.png", sans, "cote"); cale.fais("e", dict(amorti=.85), (340, 340, 560, 570), 4, S + "comp_e.png", sans, "cote")
