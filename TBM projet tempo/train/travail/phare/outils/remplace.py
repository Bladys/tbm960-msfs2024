# remplacements exacts dans mon module : lit des couples (avant, apres) dans un fichier .py qui definit L
import sys,runpy
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_phare.py"; t=open(f,encoding="utf-8").read()
for a,b in runpy.run_path(sys.argv[1])["L"]:
    n=t.count(a); assert n==1,(n,a[:120]); t=t.replace(a,b)
open(f,"w",encoding="utf-8",newline="\n").write(t); print("ok")
