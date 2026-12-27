F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("        if e <= .045: return None\n","        if e <= .034: return None\n")
ech("CREUX = .150 ","CREUX = .145 ")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
