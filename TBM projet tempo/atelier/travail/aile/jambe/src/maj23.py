R0='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/'
F=R0+'pieces_aile_jambe.py'; s=open(F,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]); s=s.replace(a,b)
r('''    M = repere(PLAQUE, UX, UZ); q = bloc(rect(1.22, .64, .05)''','''    M = repere(PLAQUE, NBRAS, UZ); q = bloc(rect(1.22, .64, .05)''')
r('''def p_plaque_rivets():''','''NBRAS = norme(P(1, 0, -KU))                                                                 # normale a la face exterieure des bras, qui suivent leur plan milieu
def p_plaque_rivets():''')
r('BASE + P(*PLAQUE) + P(.047, 0, 0), UX, (0, 0, -1), 1.0, .54','BASE + PLAQUE + .047 * NBRAS, NBRAS, (0, 0, -1), 1.0, .54')
open(F,'w',encoding='utf-8',newline='\n').write(s); print('ok')
