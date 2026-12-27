B = "../../../src/mouv_fus_porte_pilote.py"; t = open(B, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
rem("EXT_TOUR, EXT_BASCULE = -104.0, -22.0", "EXT_TOUR, EXT_BASCULE = -104.0, -27.0")
rem("y=-.12, pivot=(-.95, -.22), coude=(0.0, -.17), bout=(0.0, .74), angle=38.9)", "y=-.12, pivot=(-.85, -.22), coude=(0.0, -.17), bout=(0.0, .74), angle=40.5, axe=.10)")
rem("y=0.0, pivot=(-.95, -.30), coude=(0.0, -.25), bout=(0.0, .40), angle=25.1)", "y=0.0, pivot=(-.77, -.30), coude=(0.0, -.25), bout=(0.0, .40), angle=27.5, axe=.125)")
rem("y=0.0, pivot=(-.90, -.30), coude=(.08, -.25), bout=(.10, .50), angle=28.3)", "y=0.0, pivot=(-.77, -.30), coude=(.08, -.25), bout=(.10, .50), angle=29.6, axe=.125)")
rem("y=0.0, pivot=(-.75, -.25), coude=(0.0, -.20), bout=(0.0, .44), angle=32.4)", "y=0.0, pivot=(-.63, -.25), coude=(0.0, -.20), bout=(0.0, .44), angle=34.4, axe=.125)")
rem("angle : bascule qui rentre le doigt", "angle : bascule qui rentre le doigt ; axe : demi-longueur de son axe")
rem("CORDON = (np.array([23.60, 1.64, -116.30]), np.array([24.15, 1.86, -116.36]))", "CORDON = (np.array([23.60, 1.64, -116.30]), np.array([24.15, 1.86, -116.36])); CORDON_RET = 0.0")
open(B, "w", encoding="utf-8", newline="\n").write(t); print("mouv ecrit")
