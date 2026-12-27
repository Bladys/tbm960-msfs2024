# liste.py : triangles de chaque piece du module
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import pieces_fus_empennage as E
L=E.pieces(); s=0
for q in L: n=sum(len(f)-2 for f in q["p"].f); s+=n; print("%-32s %-24s %s %6d"%(q["nom"],q["os_"],q["atlas"],n))
print("total",s,len(L))
