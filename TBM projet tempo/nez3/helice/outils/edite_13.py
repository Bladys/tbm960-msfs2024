# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/outils")
from ed import Ed
e = Ed("peindre.py")
e.r("ouvre = np.clip((41 - np.abs(ang - 90)) / 1.0, 0, 1) * devise", "ouvre = np.clip((45.5 - np.abs(ang - 90)) / 1.0, 0, 1) * devise")
e.fin()
