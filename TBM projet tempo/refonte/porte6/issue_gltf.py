# reecrit l'animation ISSUE_SECOURS (noeud ISSUE) d'apres mouv_fus_vitrage : issue_gltf.py essai <dossier modele> <dossier sortie> | ecrit <fichiers .gltf...>
import sys,os,json,glob,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/avion/src",T+"refonte/avion/src/fuselage"]; import gltf_np as G, mouv_fus_vitrage as Z; from scipy.spatial.transform import Rotation as Ro
def refait(f,s=None):
    m=G.Modele(f); an=[a for a in m.j["animations"] if a["name"]=="ISSUE_SECOURS"][0]; b=bytearray(m.b); W0=None; ec=0
    for c in an["channels"]:
        n=m.N[c["target"]["node"]]
        if n["name"]!="ISSUE": continue
        S=an["samplers"][c["sampler"]]; X=m.lit(S["input"]).astype(float); V=m.lit(S["output"]).astype(np.float32).copy(); p=c["target"]["path"]; assert len(X)==121; A=m.j["accessors"][S["output"]]; bv=m.j["bufferViews"][A["bufferView"]]; o=bv.get("byteOffset",0)+A.get("byteOffset",0)
        for i,t in enumerate(X/X[-1]):
            P=Z.pose({},{"issue":float(t)})["ISSUE"]; sv=Z.repose; Z.repose=lambda P,t:P; Pv=Z.pose({},{"issue":float(t)})["ISSUE"]; Z.repose=sv; o0=np.r_[Z.PIVOT,1]
            if p=="translation": v,w=(Pv@o0)[:3]*.0254,(P@o0)[:3]*.0254; ec=max(ec,np.abs(V[i]-v).max()) if t<=.68 or True else ec; V[i]=w if t>.299 else V[i]
            else:
                q=Ro.from_matrix(Pv[:3,:3]).as_quat(); q*=np.sign(q@V[i]); ec=max(ec,np.abs(V[i]-q).max()); z=Ro.from_matrix(P[:3,:3]).as_quat(); z*=np.sign(z@(V[i-1] if i else V[0])); V[i]=z if t>.299 else V[i]
        assert m.j["accessors"][S["output"]]["componentType"]==5126 and sum(x.get("output")==S["output"] for a in m.j["animations"] for x in a["samplers"])==1; b[o:o+V.nbytes]=V.astype(np.float32).tobytes()
    print(os.path.basename(f),"ecart ancien calcul / fichier %.6f"%ec)
    g=(s or os.path.dirname(f))+"/"+m.j["buffers"][0]["uri"]; st=os.stat(os.path.dirname(f)+"/"+m.j["buffers"][0]["uri"]); open(g+".neuf","wb").write(b); os.utime(g+".neuf",(st.st_atime,st.st_mtime)); os.replace(g+".neuf",g); return ec
if __name__=="__main__":
    if sys.argv[1]=="essai":
        os.makedirs(sys.argv[3],exist_ok=True)
        for f in glob.glob(sys.argv[2]+"/TBM960_PORTES_LOD[0-3].gltf"): refait(f,sys.argv[3])
