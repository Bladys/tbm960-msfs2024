import os, difflib, sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; B=W+"nez3/base/"; lit=lambda f: open(f,"rb").read().replace(b"\r\n",b"\n").decode("utf-8")
L="helice capot_dehors portes bati arriere moteur train_haut train_jambe".split()
D={}
for l in L:
    d=W+"nez3/%s/src/"%l; D[l]=[n for n in os.listdir(d) if os.path.isfile(d+n) and n.endswith((".py",".html",".json",".md")) and (not os.path.exists(B+n) or lit(d+n)!=lit(B+n))]; print(l,D[l])
d=W+"nez2/src/"; print("nez2",[n for n in os.listdir(d) if os.path.isfile(d+n) and n.endswith((".py",".html",".json",".md")) and (not os.path.exists(B+n) or lit(d+n)!=lit(B+n))]); print("absents de la base:",[n for n in os.listdir(d) if not os.path.exists(B+n)])
for n in ("finitions.py","cuisson.py","cuire_moteur.py","formes.py","cotes_moteur.py"):
    for l in L:
        if n in D[l]:
            print("-----",n,l)
            for x in difflib.unified_diff(lit(B+n).split("\n"),lit(W+"nez3/%s/src/"%l+n).split("\n"),lineterm="",n=0):
                if not x.startswith(("---","+++")): print("   ",x[:330])
