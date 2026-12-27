# ote.py nom[:rang] ... : retire du module des definitions de premier niveau (rang : 0 = premiere, -1 = derniere)
import ast, sys, os
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","src","pieces_fus_cabine.py"); s=open(M,encoding="utf8").read()
for q in sys.argv[1:]:
    nom,_,r=q.partition(":"); L=s.split("\n"); B=[]
    for n in ast.parse(s).body:
        k=n.name if isinstance(n,ast.FunctionDef) else (n.targets[0].id if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) else None)
        if k==nom: B.append((n.lineno-1,n.end_lineno))
    if not B: print("absent",nom); continue
    a,b=B[int(r or 0)]
    while b<len(L) and not L[b].strip() and a>0 and not L[a-1].strip(): b+=1
    del L[a:b]; s="\n".join(L); ast.parse(s); print("ote",nom,b-a,"lignes")
open(M,"w",encoding="utf8",newline="\n").write(s)
