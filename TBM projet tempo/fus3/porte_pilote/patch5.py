W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/"
f=W+"src/pieces_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('jusqu\'a la tole de la porte (trait fin de .015), jeu de .04','jusqu\'a la tole de la porte (jeu de .004 : on ne voit que le trait des deux biseaux), jeu de .04')
r('ar = K.point(au(s, .015)[0])','ar = K.point(au(s, .004)[0])')
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec")
f=W+"src/trous_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
r('"HAUTE": (7.25, -.90, 1.545,','"HAUTE": (7.25, -.90, 1.526,'); r('"BASSE": (-4.20, -1.36, 1.435,','"BASSE": (-4.20, -1.36, 1.417,')
r('son bord arriere mord de .03 in dans le trou de la porte.','son bord arriere mord de .01 in dans le trou de la porte.')
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec"); print("ok")
