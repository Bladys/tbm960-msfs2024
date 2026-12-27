# enregistre2.py <identifiant> <numero> : premiers enregistrements (sources, puis avion par morceaux de 400 Mo) a partir des index remplis par ajoute.sh. N'envoie rien. Ecrit commits.txt.
import os,subprocess,sys,shutil
W="H:/TBM 980/TBM 960"; H=W+"/TBM projet tempo/pause_2412/github"; qui,num=sys.argv[1:3]; FIN="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
def g(*a,index=None,entree=None):
    e=dict(os.environ); 
    if index: e["GIT_INDEX_FILE"]=H+"/"+index
    r=subprocess.run(["git","--git-dir="+H+"/depot.git","--work-tree="+W,*a],cwd=W,env=e,input=entree,capture_output=True)
    if r.returncode: raise SystemExit("ECHEC "+" ".join(a)[:120]+" : "+r.stderr.decode(errors="replace")[:400])
    return r.stdout
g("config","user.name",qui); g("config","user.email",f"{num}+{qui}@users.noreply.github.com")
g("update-index","--add","--","README.md",".gitattributes",".gitignore",index="index_sources")
def enr(index,parent,titre):
    t=g("write-tree","--missing-ok",index=index).decode().strip(); a=["commit-tree",t]+(["-p",parent] if parent else [])+["-m",titre,"-m",FIN]; return g(*a).decode().strip()
C=[enr("index_sources",None,"Sources du TBM 960 : scripts, notes et fichiers Blender")]
shutil.copyfile(H+"/index_sources",H+"/index_tout")
L=[x for x in g("ls-files","-s","-z",index="index_avion").split(b"\0") if x]; P=[[]]; s=0
for x in L:
    t=os.path.getsize(W+"/"+x.split(b"\t",1)[1].decode())
    if s+t>400e6 and P[-1]: P.append([]); s=0
    P[-1].append(x); s+=t
for i,p in enumerate(P,1):
    g("update-index","-z","--index-info",index="index_tout",entree=b"\0".join(p)+b"\0"); C.append(enr("index_tout",C[-1],f"Avion assemble, copie 8 ({i}/{len(P)})"))
g("update-ref","refs/heads/main",C[-1]); shutil.copyfile(H+"/index_tout",H+"/depot.git/index"); open(H+"/commits.txt","w").write("\n".join(C)+"\n")
n=len([x for x in g("ls-tree","-r","-z","--name-only","main").split(b"\0") if x]); print(len(C),"enregistrements,",n,"fichiers"); print(g("log","--format=%h %an <%ae> %s","main").decode())
