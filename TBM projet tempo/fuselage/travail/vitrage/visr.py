"""toutes les vis du cadre relevees sur quatre photos -> points H ; abscisse le long de la couture (pouces reels) et ecart a la couture"""
from visk import *
CC,_=ns["couture"](); CP=K0.point(T.au_long(CC,np.linspace(0,T.longueur(CC,False)[-1],1200),False)); LR=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CP,axis=0),axis=1))]; LR-=np.interp(0,-CP[::1,0]*-1,LR) if False else LR[np.abs(CP[:,0]).argmin()]
def abs_(r):
    d=np.linalg.norm(CP-r,axis=1); i=int(d.argmin()); return LR[i],d[i]
def vu_(t,R,trie=True):
    print(t)
    L=[(abs_(r),r) for r in R]; L.sort(key=lambda q:q[0][0]) if trie else None
    for i,((s,e),r) in enumerate(L): print("   s %7.2f  e %.2f  (%.2f %.2f %.2f)  pas %s"%(s,e,*r,"%.2f"%np.linalg.norm(L[i+1][1]-r) if i+1<len(L) else "-"))
KT1=[(72,45),(172,75),(270,103),(380,148),(496,205),(600,272),(688,335),(803,405)]; KT2=[(425,98),(525,150),(632,217),(712,278),(783,254),(848,187),(873,327),(948,247)]
N91=[(272,520),(326,483),(378,450),(429,417),(480,385),(529,355),(579,326),(627,300),(676,273),(721,247),(768,224),(812,202),(855,179),(902,156),(941,139),(981,120)]
N61=[(8,70),(62,92),(113,110),(178,134),(227,159),(281,186),(333,216),(389,240),(445,270),(500,299),(555,331),(609,364)]
PG1=[(919,330),(865,355),(804,397),(731,447),(674,489),(596,530)]; PG2=[(823,326),(767,359),(705,404),(653,447),(596,438),(541,480),(487,353),(432,313),(477,440),(384,401),(369,359),(316,362)]
if __name__=="__main__":
    vu_("KT rangee de la couture",R_("zkt_pb",1.97368,0,620,KT1,12,0)); vu_("KT seconde rangee",R_("zkt_pb",1.97368,0,620,KT2,12,0),False)
    vu_("980 couture",R_("a980_pb",2.88462,380,330,N91,0,0)); vu_("960 couture",R_("a960_pb",2.58621,380,360,N61,0,-3))
    vu_("PG couture",R_("zpg_pb",1.25,0,300,PG1,8,0)); vu_("PG seconde",R_("zpg_pb",1.25,0,300,PG2,8,0),False)
    VI=np.array(json.load(open(V+"vis_h.json")))[:154]; a=[(abs_(r),r) for r in VI]; m=[r for (s,e),r in a if e<1.25 and r[2]>-107.2 and r[1]<27]; vu_("modele couture",m)
