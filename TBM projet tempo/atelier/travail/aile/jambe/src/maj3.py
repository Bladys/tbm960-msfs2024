F='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py'
s=open(F,encoding='utf-8').read()
def coupe(debut,fin,neuf):
    global s
    assert s.count(debut)==1,(s.count(debut),debut); i=s.index(debut); j=s.index(fin,i); s=s[:i]+neuf+s[j:]
coupe("def p_contacteur():","def p_poussoir():",'''def p_contacteur():
    """equerre du contacteur : plaque arriere cernee de mastic noir et ses trois vis, semelle, tablette et gousset"""
    c = rect(1.24, 1.92, .16, .60, -3.33); q = bloc(c, -.115, 0, .025, "train_blanc").T(PATTE) + bloc(rentre(c, -.045), -.125, -.07, .012, "joint_noir").T(PATTE)
    for x, h in VIS_PATTE: q = q + revolution([(-.02, 0), (-.02, .25), (.02, .25), (.04, .215), (.12, .19), (.17, .11), (.18, 0)], 12, "anodise_noir", seuil=50).T(PATTE @ tra(x, -h, 0)) + six_pans(.32, .13, fin="visserie").T(PATTE @ tra(x, -h, -.57) @ rot("X", 180))
    XZ, YZ = np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]), np.array([[0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]])
    q = q + bloc(adouci([(.10, 2.50), (1.22, 2.50), (1.22, 3.25), (1.08, 4.20), (.10, 4.20)], [.05, .05, .3, .2, .1], 30), -.01, .12, .02, "train_blanc").T(CT @ XZ)
    q = q + bloc(adouci([(.10, .0), (.10, -.42), (1.05, -.98), (2.16, -.98), (2.16, .0)], [0, .2, .5, .36, .36], 24), 2.50, 2.64, .03, "train_blanc", bas=.02).T(CT)
    return q + bloc([(-.10, 2.62), (-.10, 3.95), (-.86, 2.62)][::-1], .91, 1.05, .015, "train_blanc", bas=.015).T(CT @ YZ)


''')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
