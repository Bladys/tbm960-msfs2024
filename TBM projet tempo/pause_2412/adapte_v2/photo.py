# photo.py <sortie.json> : nom, taille et date de chaque fichier du projet d'ORIGINE (et des avions installes, et de la memoire de Claude). Lecture seule.
import os,json,sys,time
t=time.time(); D={}
for R in ("H:/TBM 980/TBM 960","H:/tbm 2/TBM 960","C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community2024","C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/memory"):
    p=[R]; n=0
    while p:
        try: it=list(os.scandir("\\\\?\\"+p.pop().replace("/","\\")))
        except OSError as e: print("illisible",e); continue
        for e in it:
            s=e.stat(follow_symlinks=False)
            if s.st_file_attributes&0x400: continue                       # raccourcis non suivis
            q=e.path[4:].replace("\\","/")
            if e.is_dir(follow_symlinks=False): p.append(q)
            else: D[q]=[s.st_size,s.st_mtime_ns]; n+=1
    print(R,n)
json.dump(D,open(sys.argv[1],"w")); print(len(D),"fichiers,",int(time.time()-t),"s")
