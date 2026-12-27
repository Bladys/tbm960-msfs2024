F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("else: q = adouci([(-.22, .20), (-.22, ht), (-l - .60, ht), (-l - .60, .20)], [.375] * 4)          # decalee vers l'arriere de la lame [V]",
    "else: q = adouci([(-.22, .245), (-.22, ht), (-l - .60, ht), (-l - .60, .245)], [.35] * 4)          # decalee vers l'arriere de la lame [V] ; la porte fermee passe a 0,04 dessous")
ech('A(extrusion(rentre(q, -.045), -.135, e0 + .01, fin="mastic_noir"), a)','A(extrusion([(x, max(y, .235 if k == 2 else .195)) for x, y in rentre(q, -.045)], -.135, e0 + .01, fin="mastic_noir"), a)')
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
