import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('''EMPREINTE = _courbe(EMPREINTE)


def au_ras''', '''def au_ras''')
r('''def cordon():
''', '''EMPREINTE = _courbe(EMPREINTE)


def cordon():
''')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement")
