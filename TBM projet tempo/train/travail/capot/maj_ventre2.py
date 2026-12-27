S=open("ventre_nouveau.py",encoding="utf-8").read()
def r(a,b,n=1):
    global S
    assert S.count(a)==n,(S.count(a),a[:90]); S=S.replace(a,b)
r('(10.42, -44.2), (10.98, -44.4), (11.38, -44.85), (11.58, -45.6), (11.66, -46.6), (11.68, -47.6)','(10.42, -44.2), (10.90, -44.36), (11.20, -44.78), (11.36, -45.5), (11.52, -46.4), (11.66, -47.4)')
r('C = [tuple(q) for q in CONTOUR_GOUL]; P = [(x, min(s, A_S + 49.47)) for x, s in rentre(C, -.62)]; p = p + sur_ventre(extrusion(P,','C = [tuple(q) for q in CONTOUR_GOUL]; P = rect(4.30, 6.10, .75, 10.22, A_S + 46.42); p = p + sur_ventre(extrusion(P,')
r('t = -3.15; c = o + u * t;','t = -4.02; c = o + u * t;')
r('T0 = ((-4.62, .24), (-4.56, .15), (-4.44, .05), (-4.25, 0), (-2.6, 0), (-1.0, 0))','T0 = ((-4.72, .24), (-4.66, .15), (-4.54, .05), (-4.36, 0), (-2.6, 0), (-1.0, 0))')
r('(.62, R - .010), (.62, R - .055)], 48, "alu_brut", ferme=True, seuil=40)','(.62, R - .010), (.62, R - .055)], 48, EXT, ferme=True, seuil=40)')
open("ventre_nouveau.py","w",encoding="utf-8",newline="\n").write(S)
Q=open("purges_nouveau.py",encoding="utf-8").read()
def r2(a,b):
    global Q
    assert Q.count(a)==1,(Q.count(a),a[:90]); Q=Q.replace(a,b)
r2('six_pans(.88, .72, fin=n, z0=.07) + revolution([(.76, .44), (.88, .40), (1.18, .19), (1.28, .17), (2.28, .155), (2.32, .14), (2.32, .09), (2.15, .09), (2.15, 0)], 16, n)','six_pans(.92, .86, fin=n, z0=.07) + revolution([(.90, .46), (1.02, .43), (1.32, .20), (1.42, .17), (2.28, .155), (2.32, .14), (2.32, .09), (2.15, .09), (2.15, 0)], 16, n)')
r2('repere((0, 0, .42), (1, .35, 0))','repere((0, 0, .80), (1, .35, 0))')
open("purges_nouveau.py","w",encoding="utf-8",newline="\n").write(Q)
