# ed.py : remplacements verifies dans un de mes modules ; usage : from ed import R ; R("pieces"|"mouv", [(avant, apres[, n])...])
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/%s_fus_empennage.py"
def R(q,L):
    f=B%q; s=open(f,encoding="utf8").read()
    for t in L:
        n=t[2] if len(t)>2 else 1; assert s.count(t[0])==n,(s.count(t[0]),t[0][:90]); s=s.replace(t[0],t[1])
    open(f,"w",encoding="utf8").write(s); print("ok",q,len(L))
