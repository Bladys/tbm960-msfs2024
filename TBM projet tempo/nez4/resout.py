import io, ast
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez4/src/"
def lit(n): return io.open(D+n,encoding="utf-8").read()
def ecrit(n,t): ast.parse(t); assert "<<<<<<<" not in t and ">>>>>>>" not in t,n; io.open(D+n,"w",encoding="utf-8",newline="\n").write(t); print(n,"ok")
t=lit("pieces_capot.py"); i=t.index("<<<<<<< REUNI\n"); j=t.index(">>>>>>> portes\n")+len(">>>>>>> portes\n"); b=t[i:j]; a,c=b.split("=======\n"); a=a.split("\n",1)[1].split("\n"); c=c.split("\n")
t=t[:i]+a[0]+"\n"+c[1]+"\n"+t[j:]; ecrit("pieces_capot.py",t)
t=lit("decors.py"); i=t.index("<<<<<<< REUNI\n"); j=t.index(">>>>>>> arriere\n")+len(">>>>>>> arriere\n"); b=t[i:j].split("\n")
def ligne(nom,k): return [x for x in b if 'nom="%s"'%nom in x][k]
R=[ligne("voyant_huile",1),ligne("plaque_moteur",1),ligne("etiquette_alternateur",1),ligne("etiquette_compresseur",1),ligne("placard_huiles",0),ligne("placard_capacite",0)]; assert "51.89" in R[0] and "12.84" in R[2] and "s=46.9" in R[4]
t=t[:i]+"\n".join(R)+"\n"+t[j:]
i=t.index("<<<<<<< REUNI\n"); m=t.index("=======\n",i); j=t.index(">>>>>>> arriere\n")+len(">>>>>>> arriere\n"); t=t[:i]+t[i+len("<<<<<<< REUNI\n"):m]+t[j:]; ecrit("decors.py",t)
