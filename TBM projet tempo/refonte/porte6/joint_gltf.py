# retire le bout de jonc noir qui passait devant la garniture de la porte de cabine (coin avant haut) : joint_gltf.py <dossier modele> <dossier sortie>
# Les triangles sont rendus plats (indices repetes) : ni taille, ni tables, ni images ne changent.
import sys,os,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/avion/src"); import gltf_np as G
c=np.array([.362,.745,-5.017])/.0254; R=np.array([[.064,.071,.995],[-.74,.672,0],[-.669,-.737,.096]])
def refait(f,s):
    m=G.Modele(f); b=bytearray(m.b); n=0
    for nom,k,mat,X,I in m.morceaux():
        if mat["name"]!="TBM960_CABINE_PAROIS": continue
        w=(X[I]/.0254-c)@R.T; g=(np.abs(w[...,2]).max(1)<.5)&(w[...,1].max(1)<1.6)&(w[...,1].min(1)>.75)&(w[...,0].min(1)>-1.1)&(w[...,0].max(1)<-.6)
        if not g.any(): continue
        i,q=k; p=m.j["meshes"][m.N[i]["mesh"]]["primitives"][q]; A=m.j["accessors"][p["indices"]]; bv=m.j["bufferViews"][A["bufferView"]]; o=bv.get("byteOffset",0)+A.get("byteOffset",0); d={5123:np.uint16,5125:np.uint32}[A["componentType"]]
        J=np.frombuffer(bytes(b[o:o+A["count"]*np.dtype(d).itemsize]),d).reshape(-1,3).copy(); assert len(J)==len(I) and (J==I).all(); J[g]=J[g][:,:1]; b[o:o+J.nbytes]=J.tobytes(); n+=int(g.sum())
    print(os.path.basename(f),"triangles retires",n)
    if n:
        u=m.j["buffers"][0]["uri"]; st=os.stat(os.path.dirname(f)+"/"+u); open(s+"/"+u+".neuf","wb").write(b); os.utime(s+"/"+u+".neuf",(st.st_atime,st.st_mtime)); os.replace(s+"/"+u+".neuf",s+"/"+u)
def reste(d):
    """triangles encore visibles du bout de jonc dans un dossier de modele (0 attendu) ; appele par cockpit_d/integration/controle.py"""
    m=G.Modele(d+"/TBM960_CABINE_LOD0.gltf"); k=0
    for nom,q,mat,X,I in m.morceaux():
        if mat["name"]!="TBM960_CABINE_PAROIS": continue
        I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])]; w=(X[I]/.0254-c)@R.T; k+=int(((np.abs(w[...,2]).max(1)<.5)&(w[...,1].max(1)<1.6)&(w[...,1].min(1)>.75)&(w[...,0].min(1)>-1.1)&(w[...,0].max(1)<-.6)).sum())
    return k
if __name__=="__main__":
    for l in range(5): refait(sys.argv[1]+"/TBM960_CABINE_LOD%d.gltf"%l,sys.argv[2])
