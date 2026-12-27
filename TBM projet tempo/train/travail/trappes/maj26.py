F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("(u5, a, .05 - e_), (u5 + .05, a_, -e_)]","(u5, a, PEAU - e_), (u5 + .05, a_, -e_)]")
ech("([s_[5], s_[4], an[1][n6], an[0][n6]], NOIR), ([s_[4], an[2][n6], an[1][n6]], NOIR))","([s_[5], s_[4], an[2][n6], an[1][n6], an[0][n6]], NOIR))")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
