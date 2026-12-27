exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/outils/patch3.py", encoding="utf-8").read().split('patch("pieces_fus_vitrage.py"')[0])
patch("pieces_fus_cabine.py", [
("""    L = [np.asarray(S.point(th, b, e)).copy() for e in (d, d + .12)]
""",
"""    L = [np.asarray(S.point(th, b, e)).copy() for e in (d, d + np.where(np.abs(T_SOUTE) > .85, .32, .12))]          # en bas la peau tourne vite : a .12 in les facettes gauches de la face et du dos se croisaient
"""),
])
