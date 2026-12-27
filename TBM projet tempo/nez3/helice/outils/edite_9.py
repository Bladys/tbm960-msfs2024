# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("peindre.py")
e.r("""d_deg = coin(av_ar(C.DEGIVREUR), C.DEGIVREUR_FIN[0] + (C.DEGIVREUR_FIN[1] - C.DEGIVREUR_FIN[0]) * np.minimum(SA / np.where(EXT, *C.DEGIVREUR)[None, :], 1) - RL, .25); deg = aa(d_deg)
""", """d_bout = C.DEGIVREUR_FIN[0] + (C.DEGIVREUR_FIN[1] - C.DEGIVREUR_FIN[0]) * np.minimum(SA / np.where(EXT, *C.DEGIVREUR)[None, :], 1) - RL
d_deg = coin(av_ar(C.DEGIVREUR), d_bout, .25); deg = aa(d_deg)
""")
e.r("h += .020 * rampe(d_deg, .05) + .030 * rampe(d_tapis, .16)", "h += .022 * np.minimum(rampe(d_deg, .05), rampe(d_bout, .15)) + .030 * rampe(d_tapis, .16)")
e.r("dehors, dedans = ell(a, b), ell(a - .18, b - .18)", "dehors, dedans = ell(a, b), ell(a - .17, b - .17)")
e.r("or_ = np.array([184, 152, 88.])", "or_ = np.array([172, 139, 76.])")
e.fin()
