from pts25 import *
for j, g in ((1, 1.5), (1, .5), (0, .5), (4, .5), (4, 1.5), (3, 1.5)):
    dl = np.array([-1.0])
    for _ in range(4): dl = REL(Q.K.point(Q.bord5([(j, g)], dl, dl, 0.0), dl - .1))[12]
    for de in (0, -.1, -.16, -.17, -.25, -.42, -.7):
        for c in (0.0, .05): 
            B = Q.bord5([(j, g)], dl + de, dl, c); P = Q.K.point(B, dl + de); r = REL(P); pe = Q.paroi5(B, dl + de, dl); print("coin %d %.1f dl %.3f de %.2f c %.3f -> d %.3f dl(REL) %.3f w %.3f paroi %.4f paroi5 exacte %.4f  %s" % (j, g, dl[0], de, c, r[2, 0], r[12, 0], r[4, 0], Q.paroi(r)[0], pe[0], P[0].round(2)))
