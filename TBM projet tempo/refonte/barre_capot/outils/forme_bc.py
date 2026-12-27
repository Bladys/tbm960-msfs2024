# -*- coding: utf-8 -*-
"""forme_moteur.py avec les noms des pieces de la porte : raidisseurs:1 -> PORTE_G_INT ; vis_porte:1 -> VIS_PORTE_G (vis et loquets)."""
import sys, os
sys.dont_write_bytecode = True
ICI_ = os.path.dirname(os.path.abspath(__file__)); F_ = os.path.join(os.path.dirname(os.path.dirname(ICI_)), "outils", "forme_moteur.py"); T_ = open(F_, encoding="utf-8").read(); a = 'COTE = dict(tirant_porte=("TIRANT_*", "TIGE_*"))'; assert T_.count(a) == 1
T_ = T_.replace(a, 'COTE = dict(tirant_porte=("TIRANT_*", "TIGE_*"), raidisseurs=("PORTE_*_INT",), vis_porte=("VIS_PORTE_*",), palettes_porte=("PALETTE_*", "PALETTE_AR_*"))\ndef _vis(c, P=pieces_capot):\n    n = "PORTE_G" if c > 0 else "PORTE_D"; return P.visserie_capot()[n] + P.loquets()[n]\npieces_capot.vis_porte = _vis\npieces_capot.palettes_porte = lambda c, P=pieces_capot: [p for _, p in P.palettes(c)[0]]')
__file__ = F_; exec(compile(T_, F_, "exec"))
