# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("peindre.py")
e.r("# degivreur : film mat a peine plus terne que la peinture, caoutchouc, tapis chauffant et nervures (epaisseurs estimees)\nc *= (1 - .06 * film)[..., None];",
    "# degivreur : film mat, caoutchouc un peu plus clair que la peinture a l'ombre (N330KT), bout en biseau, tapis chauffant et nervures (epaisseurs estimees)\nc *= (1 + .14 * film)[..., None];")
e.r("cd = np.array([.0145, .0148, .0155], np.float32)", "cd = np.array([.0205, .0206, .0208], np.float32)")
e.r("h += .022 * np.minimum(rampe(d_deg, .05), rampe(d_bout, .15)) + .030 * rampe(d_tapis, .16)", "h += .040 * np.minimum(rampe(d_deg, .11), rampe(d_bout, .28)) + .030 * rampe(d_tapis, .16)")
e.fin()
e = Ed("exporter.py")
e.r('"FAISCEAUX_DEGIVRAGE": (.40, 0, 0)', '"FAISCEAUX_DEGIVRAGE": (.22, 0, 0)')
e.r('"ETIQUETTE": (1, 0, 0), "PIED": (.45, .20, 0), "CONTREPOIDS": (.40, .14, 0)}\n', '"ETIQUETTE": (1, 0, 0), "PIED": (.45, .20, 0), "CONTREPOIDS": (.40, .14, 0)}\nPART0 = {"FAISCEAUX_DEGIVRAGE": .58}                 # premier niveau : pieces allegees, le cone les cache\n')
e.r("p = 1.0 if q == 0 else PART[n][q - 1]", "p = PART0.get(n, 1.0) if q == 0 else PART[n][q - 1]")
e.fin()
