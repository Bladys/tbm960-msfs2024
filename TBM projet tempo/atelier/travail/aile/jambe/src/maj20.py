R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('revolution([(.635, r - .02), (.635, .57), (.65, .585), (.70, .585), (.70, r - .02)], 28, "inox", ferme=True).T(M) + creneaux(1.06, .34, r - .01, "cadmium_jaune", e=.13).T(M @ tra(0, 0, .69)) + goup(.50, .14).T(M @ tra(0, 0, .96) @ rot("Z", 30))',
  'revolution([(.635, r), (.635, .56), (.72, .56), (.72, .88), (.735, .90), (.775, .90), (.79, .88), (.79, r)], 28, "inox").T(M) + creneaux(1.06, .27, r - .01, "cadmium_jaune", e=.10).T(M @ tra(0, 0, .785)) + goup(.50, .14).T(M @ tra(0, 0, 1.0) @ rot("Z", 30))      # grande rondelle grise a distance de l\'oeil [M] photo AVEX arriere')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
