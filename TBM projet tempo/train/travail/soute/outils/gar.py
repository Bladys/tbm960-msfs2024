import json, sys, numpy as np
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.dont_write_bytecode=True
np.set_printoptions(precision=2,suppress=True)
C=json.load(open(SP+"/train/cameras.json")); c=C["garantie"]; R=np.array(c["R"]); t=np.array(c["t"]); pos=-R.T@t
def px(X): Y=R@np.asarray(X,float)+t; return np.array(c["c"])+c["f"]*Y[:2]/Y[2]
def pl(u,v,ax,val): d=R.T@np.r_[(np.array([u,v],float)-np.array(c["c"]))/c["f"],1]; s=(val-pos[ax])/d[ax]; return pos+s*d
if __name__=="__main__":
    sys.path.insert(0,SP+"/train/src"); import cotes_train as K
    print("trou",px((-4.40,-23.0,-92)),"bord ar ouverture",[px((x,K.y_ventre(-91.8),-91.8)) for x in (-6.7,0,6.7)],"charniere G",[px((K.x_charniere(a),K.y_ventre(a),a)) for a in (-45.05,-60,-75,-87.3)])
    for n,(u,v) in dict(joint_haut_d=(258,163),joint_haut_g=(242,162),joint_bas_g=(241,205),joint_bas_d=(275,206),tache1=(247,205),tache2=(262,208),tache3=(272,206),anneau=(247,222),boulon_g=(240,225),boulon_d=(253,225),bord_g=(240,230),bord_d=(276,230.5),plaque_haut=(239,170),plaque_bas=(239,230),arete_noire_h=(237,150),arete_noire_b=(238,195)).items(): print("%-16s"%n,"a=-92:",pl(u,v,2,-92.),"a=-87:",pl(u,v,2,-87.),"a=-75.5:",pl(u,v,2,-75.5))
