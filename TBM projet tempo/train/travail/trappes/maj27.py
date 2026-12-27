F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("CREUX = .165 ","CREUX = .150 ")
ech("d_ = CREUX * (1 - .34 * ((7 * m + 5 * j + 3 * (c > 0)) % 5) / 4)","d_ = CREUX * (1 - .28 * ((2 * m + 3 * j + (j // 3) * m + 3 * (c > 0)) % 5) / 4)")
ech("[point(sc + .46 * rh * p, uc + .46 * rh * q, .5 * d_) for p, q in dirs[1::2]]","[point(sc + .56 * rh * p, uc + .56 * rh * q, .5 * d_) for p, q in dirs[1::2]]")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
