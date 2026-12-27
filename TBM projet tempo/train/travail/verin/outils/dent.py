# points du noeud lus sur les deux gros plans, triangules ; repere T (X = x + 6,68 ; Y = y + 27,30 ; Z = z + 1,75)
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()):
    exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils/tole4.py",encoding="utf-8").read())
T=lambda p: np.round(np.asarray(p)+[6.68,27.30,1.75],2)
L={"pointe de la dent":((633.8,392.3),(613.5,422.9)),"fond de l'encoche":((604.4,412.9),(585.3,444.7)),"dent : naissance du bord de l'anneau":((598,331),(582,378)),"dessus du moignon C, bout":((606,303),(592,345)),"cordon C, dessus":((630,290),(617,329)),"cordon C, dessous":((655,370),(645,404))}
for k,(a,b) in L.items(): p,e=croise([ray("gp_rh",a),ray("gp_lh",b)]); print("%-38s T"%k,T(p),"ecart",np.round(e,2))
print()
import cotes_train as K
H2T=np.array(K.H2T); t_=lambda p: (H2T@np.r_[np.array(p,float),1])[:3]; C0=t_(K.PATTE_C["depart"]); C1=t_(K.PATTE_C["bout"]); DC=n_(C1-C0); print("K : C0 T",np.round(C0,2),"DC",np.round(DC,3)); Cr=loc(PT["C"]); print("photo : direction de C (anneau)",np.round(n_(Cr),3))
E={"cusp":((633.8,392.3),(613.5,422.9)),"bord bas tube":((630,377),(612,408)),"bord 2":((625,358),(610,392)),"bord 3":((617,333),(606,368)),"bord 4":((602,304),(596,338)),"bord haut":((588,285),(570,312)),"creux haut":((562,287),(546,316)),"cordon fin haut":((632,268),(625,300))}
P={}
for k,(a,b) in E.items(): p,e=croise([ray("gp_rh",a),ray("gp_lh",b)]); q=np.asarray(p)+[6.68,27.30,1.75]; P[k]=q; w=q-C0; s=w@DC; print("%-16s T"%k,np.round(q,2),"ecart %.2f"%e[0],"  s le long de C %.2f, distance a l'axe %.2f"%(s,np.linalg.norm(w-s*DC)))
