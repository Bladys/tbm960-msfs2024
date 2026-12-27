import numpy as np, subprocess, sys; from PIL import Image
m=np.load("maille.npz"); z=np.load("essai.npz"); F=m["G_F"]; no=m["G_noir"]; A=m["G_A"]; n=len(F); t=A[F][:,:,0].mean(1); V=m["G_V"]
v=np.unique(F[no]); 
def rend(garde,nom):
    g=np.ones(len(z["T"]),bool); g[:n]=garde; np.savez("reprise/tr.npz",**{k:z[k][g] for k in z.files})
    subprocess.run([sys.executable,"-X","utf8","-B","vues.py","reprise/tr_","neuf=reprise/tr.npz","taille=800x640","expo=2.4",nom+"=0.44,0.60,-3.14:0.525,0.46,-2.99:.12"],stdout=subprocess.DEVNULL); im=Image.open("reprise/tr_%s.jpg"%nom); return im.crop((170,310,230,370)).resize((420,420),0)
S=[rend(~(no&(t>=a)&(t<b)),"a") for a,b in ((0,0),(33,37),(37,41),(41,45),(45,47),(47,48),(48,49),(49,52))]
o=Image.new("RGB",(1680,840)); [o.paste(s,(420*(i%4),420*(i//4))) for i,s in enumerate(S)]; o.save("reprise/tr.png")
