# contours de la platine lus dans une seule vue, ramenes sur un plan de la platine
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
import tri_platine as T, repere_anneau as A, numpy as np
from scipy.optimize import least_squares
R3=np.stack([T.x,T.v,T.w]); o=T.o
def surplan(v,uv,axe,val,x0=(0,0,2)):
    i=dict(x=0,v=1,w=2)[axe]; l=[k for k in range(3) if k!=i]
    def f(p): q=np.zeros(3); q[i]=val; q[l]=p; return A.pj(v,A.glob(o+q@R3),False)[0]-np.array(uv,float)
    s=least_squares(f,[x0[k] for k in l]); return np.round(s.x,2)
def suite(t,v,L,axe,val): print(t,"(%s=%.2f)"%(axe,val)); print("   "+"  ".join("%s"%(tuple(float(c) for c in surplan(v,p,axe,val)),) for p in L))
if __name__=="__main__":
    print("\nplan de l'ame : couples (v, w)")
    for xv in (-.30,-.15):
        suite("dessus de l'ame","rh1",[(200.5,525.3),(250,527),(293,528.5),(298,552)],"x",xv)
        suite("dessous de l'ame","rh1",[(293,558),(283,557.7),(262,559.3),(253.5,561),(246,557.2),(240,556.5),(197,562.2),(194,564),(191,568)],"x",xv)
    suite("bossage","rh1",[(171.5,536),(176,527),(184,525.2),(200.5,525.3),(205.3,549.5),(176,553.5),(185,536.8),(195,536.8),(185,528.8)],"x",-.30)
    suite("vis, axes","rh1",[(253.5,553),(259.5,553),(288.5,548),(188,557)],"x",-.18)
    suite("ame vue de lh3 : dessous(haut de l'image) puis dessus","lh3",[(700,295),(750,310),(780,320),(660,318),(700,341),(740,362),(770,377),(716,309.5),(775,360)],"x",-.18)
    print("\nplan de la semelle : couples (x, w)")
    for vv in (-.30,-.5): suite("semelle","lh4",[(690,189),(625,224),(621,214.5),(617,211),(612,210),(588,210),(583,208.5),(636,200),(623,200),(649,200),(636,187),(636,213)],"v",vv)
    suite("nervure (haut)","lh4",[(648.5,168),(654.5,166),(665,199),(667.5,198.5)],"v",-.1); suite("dessus de l'ame","lh4",[(583,208),(600,197.5),(630,179),(648,168),(650,163),(671,152.5),(676,160)],"v",.3)
    print("\naile exterieure : couples (v, w)"); suite("aile","lh1",[(582,427),(641,426),(580.5,430),(581,440),(587,438.5),(633.5,438.5),(594,439.4),(626,439.2),(587,444),(633.5,443.7)],"x",1.55)
    suite("ame vue de lh1","lh1",[(546.5,418.5),(549,410),(570,406.5),(600,402),(610,399.5),(621,397.7),(626,400),(630,404),(630,413)],"x",-.05); suite("rotule exterieure","lh1",[(621,408),(615.7,408),(626.3,408),(621,403),(621,413)],"x",.2)
