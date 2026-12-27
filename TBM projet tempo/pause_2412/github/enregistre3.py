# enregistre3.py "message" : un enregistrement de plus, a partir des deux index remplis par ajoute.sh. N'envoie rien.
import os,subprocess,sys,shutil
W="H:/TBM 980/TBM 960"; H=W+"/TBM projet tempo/pause_2412/github"; FIN="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
def g(*a,index=None,entree=None):
    e=dict(os.environ)
    if index: e["GIT_INDEX_FILE"]=H+"/"+index
    r=subprocess.run(["git","--git-dir="+H+"/depot.git","--work-tree="+W,*a],cwd=W,env=e,input=entree,capture_output=True)
    if r.returncode: raise SystemExit("ECHEC "+" ".join(a)[:120]+" : "+r.stderr.decode(errors="replace")[:400])
    return r.stdout
g("update-index","--add","--","README.md",".gitattributes",".gitignore",index="index_sources"); shutil.copyfile(H+"/index_sources",H+"/index_tout")
g("update-index","-z","--index-info",index="index_tout",entree=g("ls-files","-s","-z",index="index_avion")); t=g("write-tree","--missing-ok",index="index_tout").decode().strip(); vieux=g("rev-parse","main").decode().strip()
if t==g("rev-parse","main^{tree}").decode().strip(): print("rien de nouveau"); sys.exit(0)
c=g("commit-tree",t,"-p",vieux,"-m",sys.argv[1],"-m",FIN).decode().strip(); g("update-ref","refs/heads/main",c,vieux); L=g("diff-tree","-r","--name-status",vieux,c).decode(errors="replace").splitlines(); print(c[:7],":",len(L),"fichiers changes"); print("\n".join(L[:12]))
