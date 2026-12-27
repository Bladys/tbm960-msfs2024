F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("(48.1, .50, .17), (49.3, .47, .10), (50.8, .62, .18), (52.8, .83, .12), (55.2, .80, .20)","(48.1, .50, .17), (49.3, .45, .10), (50.3, .57, .15), (51.6, .60, .19), (52.8, .83, .12), (55.2, .80, .20)")
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
