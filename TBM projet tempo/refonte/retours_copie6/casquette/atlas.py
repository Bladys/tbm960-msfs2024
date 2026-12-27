import json, numpy as np; from PIL import Image, ImageDraw; from scipy import ndimage as nd
T="H:/TBM 980/TBM 960/TBM projet tempo/"; N=4096
def garde(sauf=("COQ_CASQUETTE",)):
    d=np.load(T+"refonte/porte6/src/poste/coque/final_neuf.npz"); I=json.loads(str(d["info"])); im=Image.new("L",(N,N)); D=ImageDraw.Draw(im)
    for k,o in enumerate(I):
        if o["type"]!="MESH" or o["nom"] in sauf: continue
        q=d["%d_uv"%k]*[N,-N]+[0,N]
        for a,b,m in zip(d["%d_ls"%k],d["%d_lt"%k],d["%d_mi"%k]):
            if o["mats"][m].startswith("CKP_COQUE"): D.polygon([tuple(p) for p in q[a:a+b]],fill=1,outline=1)
    return np.asarray(im)>0
if __name__=="__main__":
    g=garde(); np.save("garde.npy",np.packbits(g)); o=nd.binary_dilation(g,iterations=8); Image.fromarray((~o*255).astype(np.uint8)).resize((900,900)).save("libre.png")
    dt=nd.distance_transform_cdt(np.pad(~o,1),metric="chessboard"); y,x=np.unravel_index(dt.argmax(),dt.shape); print("plus grand carre libre",2*dt.max(),"centre",x,y,"libre %",100*(~o).mean())
