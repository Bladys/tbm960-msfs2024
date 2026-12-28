# cote copilote monte, sous plusieurs angles, a cote des photos du vrai N1253C ; SRC=monte NOM=x
import os, sys; N_=os.environ.get("NOM","cop"); k_=int(sys.argv[1]); sys.argv=["x","coind"]; src=open("refonte/retours_copie8/porte/apercu_n.py",encoding="utf8").read().split('if v=="photo"')[0].replace('v not in ("dr","coind","prises")','False'); exec(src)
S_=(.6,.65,-.45); V=[((12.6,22.3,-142.5),(-22.0,18.0,-128),2.6,1300,950,S_),((12.6,23,-142.5),(-22,20.8,-127.4),6.0,1300,950,S_),((-12.6,22.3,-142.5),(-22.3,20.0,-126.5),2.2,1300,950,S_),((-6,18,-139),(-23,12.5,-120),3.4,1300,950,S_),((8,20,-146),(-23,10,-128),2.4,1300,950,S_)]
libre(*V[k_]).save("refonte/retours_copie8/porte/%s_%d.jpg"%(N_,k_),quality=92)
