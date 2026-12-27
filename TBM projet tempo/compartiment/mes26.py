import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=200)
im = "865d"; T = dict(haute=[(1700, 152), (1560, 150), (1450, 148), (1380, 178), (1335, 235), (1318, 290)], seconde=[(1700, 200), (1600, 212), (1500, 225), (1420, 265), (1360, 320), (1320, 350)], grosse=[(1700, 255), (1600, 275), (1500, 300), (1430, 325)], main=[(1480, 370), (1420, 365), (1350, 385), (1315, 430), (1330, 490)], cables=[(1310, 245), (1260, 275), (1205, 305)], cables2=[(1310, 285), (1260, 310), (1205, 335)],
         tresse_h=[(1100, 500), (1200, 500), (1260, 490), (1275, 440), (1270, 390), (1290, 365), (1390, 320), (1430, 275), (1500, 245), (1600, 235), (1650, 232)], ruban_gris=[(1240, 370), (1330, 365)], miroir=[(1080, 110), (1150, 115), (1100, 225), (1150, 240)], carton=[(980, 290), (1025, 210), (1225, 230), (1215, 300)])
for n, P in T.items():
    for x in (10.0, 12.0, 14.0, 16.0):
        print("%-10s x %4.1f" % (n, x), " ".join("(%.1f %.1f)" % tuple(q[1:]) for q in coupe(im, P, 0, x)))
print("diametre haute %.2f seconde %.2f grosse %.2f tresse %.2f cable %.2f" % (M.diametre(im, (1450, 125), (1450, 170), np.array([13., 14, 67])), M.diametre(im, (1470, 215), (1490, 258), np.array([14., 13.4, 67])), M.diametre(im, (1590, 250), (1600, 312), np.array([15., 13, 68])), M.diametre(im, (1100, 480), (1100, 525), np.array([18., 10.5, 61])), M.diametre(im, (1258, 262), (1266, 285), np.array([12., 13, 64]))))
