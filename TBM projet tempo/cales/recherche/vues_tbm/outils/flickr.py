import sys
from PIL import Image,ImageDraw
T=sys.argv[1]; V=sys.argv[2]
L=[("46921783122","z462p4"),("55576029672","ab6att"),("45256157671","31ccaq"),("55371983211_D-FOXX","4pqtrn"),("52747921907_HB-KJT","fa86qr"),("52694295819_N960SA","ed79ql"),("55282327677_N27RJ","d94gv7"),("50669315992_N930DH","mzsmdm"),("55452574883_C-GNKW","52uanz"),("50215480003_N940PK","pvq1ua"),("55446019109_N940DD","3hk97n"),("55394428582_D-FEAG","yhu4e1"),("22422253269_TBM700XP","29mwqw"),("55667118409_N960JB","vb1548")]
import glob
ims=[]
for n,k in L:
    f=glob.glob(T+"/webfetch-*-"+k+".jpg")[0]; im=Image.open(f).convert("RGB"); im.save(V+f"/flickr/{n}.jpg",quality=95) if False else open(V+f"/flickr/{n}.jpg","wb").write(open(f,"rb").read()); ims.append((n,im)); print(n,im.size)
for s in range(0,len(ims),4):
    G=ims[s:s+4]; W=Image.new("RGB",(1024*2,4*0+sum(0 for _ in G)+ 2*720)); 
    for i,(n,im) in enumerate(G):
        t=im.resize((1024,int(im.height*1024/im.width))); ImageDraw.Draw(t).text((8,8),n,fill=(255,255,0)); W.paste(t,((i%2)*1024,(i//2)*720))
    W.save(V+f"/crops/planche_flickr_{s//4}.jpg",quality=88)
