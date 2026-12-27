R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r("tete = cylindre(paxe(D_TETE[0]), paxe(D_TETE[1]), 1.20, .10); f = union(f, tete, r=.32)","tete = cylindre(paxe(D_TETE[0]), paxe(D_TETE[1]), 1.20, .10); f = inter(union(f, tete, r=.32), plan(paxe(D_TETE[1]), AXE))")
r("(15.36, 13.9), (15.36, 15.05), (.2, 15.05)], [0, .9, .6, .05, 0], 15)","(15.22, 13.9), (15.22, 15.05), (.2, 15.05)], [0, .9, .6, .05, 0], 15)")
r("prisme([(-1.0, 12.1), (-1.85, 12.5), (-2.45, 13.6), (-3.2, 14.6), (-3.2, 15.9), (-2.5, 16.3), (-1.9, 17.2), (-1.0, 17.5)], PDH, .55, 1.10, .12), r=.35); f = union(f, corne, r=.22)",
  "prisme(adouci([(-1.15, 11.45), (-1.80, 11.9), (-2.25, 12.8), (-2.75, 13.75), (-3.2, 14.5), (-3.2, 16.1), (-2.65, 16.75), (-2.2, 17.5), (-1.80, 18.05), (-1.15, 18.3)], [0, .5, .8, .8, .3, .3, .8, .8, .5, 0], 20), PDH, .88, 1.46, .12), r=.40); f = union(f, corne, r=.28)      # sa toile s'evase dans le prolongement de la paroi [P] C-GOWX")
r("PLAQUE = P(mil(13.0) + .70, 13.30, 13.0)","PLAQUE = P(mil(12.86) + .70, 13.28, 12.86)")
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
