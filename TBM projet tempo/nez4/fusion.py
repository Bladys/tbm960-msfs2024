"""Reunit les huit lots de corrections du nez : nez4/src = nez2/src (etape livree) + differences de chaque lot avec la base commune nez3/base.   python fusion.py"""
import os, subprocess, shutil, sys, ast, re
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; B=W+"nez3/base/"; M=W+"nez2/src/"; D=W+"nez4/src/"; lit=lambda f: open(f,"rb").read().replace(b"\r\n",b"\n"); L="helice capot_dehors portes bati arriere moteur train_haut train_jambe".split(); conf=[]
if os.path.isdir(D): shutil.rmtree(D)
shutil.copytree(M, D, ignore=shutil.ignore_patterns("__pycache__"))
r=subprocess.run([sys.executable,"-X","utf8",W+"nez3/coupe_durites.py",D+"pieces_alentour.py"],capture_output=True,text=True); print("durites:",r.stdout.strip(),r.stderr[-300:])
T=W+"nez4/_"
def fus(mine,base,their,lab):
    for k,v in zip("mbt",(mine,base,their)): open(T+k,"wb").write(v)
    r=subprocess.run(["git","merge-file","-p","-L","REUNI","-L","BASE","-L",lab,T+"m",T+"b",T+"t"],capture_output=True); return r.stdout,r.returncode
FIN={}
for l in L:
    d=W+"nez3/%s/src/"%l
    for n in sorted(os.listdir(d)):
        if not os.path.isfile(d+n) or not n.endswith((".py",".html",".json")): continue
        t=lit(d+n); b=lit(B+n) if os.path.exists(B+n) else b""
        if t==b: continue
        if n=="finitions.py":
            bl=b.decode().split("\n"); neuves=[x for x in t.decode().split("\n") if x not in bl]; FIN[l]=neuves; continue
        m=lit(D+n) if os.path.exists(D+n) else b""
        if m==b: open(D+n,"wb").write(t); print("%-13s copie  %s"%(l,n)); continue
        s,c=fus(m,b,t,l); open(D+n,"wb").write(s); print("%-13s FUSION %s conflits %d"%(l,n,c))
        if c: conf.append((l,n))
t=lit(D+"finitions.py").decode(); lignes=t.split("\n"); fin=next(i for i,x in enumerate(lignes) if x.startswith("}") and i>40); ajout=[]
for l,q in FIN.items():
    for x in q:
        nom=re.match(r'\s*"(\w+)"',x).group(1); ou=[i for i,y in enumerate(lignes) if re.match(r'\s*"%s"\s*:'%nom,y)]
        if ou: lignes[ou[0]]=x; print("finition modifiee",nom,"par",l)
        else: ajout.append(x); print("finition ajoutee",nom,"par",l)
lignes[fin:fin]=ajout; t="\n".join(lignes); ast.parse(t); open(D+"finitions.py","w",encoding="utf-8",newline="\n").write(t)
for k in "mbt":
    if os.path.exists(T+k): os.remove(T+k)
print("CONFLITS",conf)
