from PIL import Image, ImageDraw
import numpy as np
A=np.array(Image.open("dessins/g900_30_0.png").convert("L")).astype(int)>130
B=np.array(Image.open("dessins/g900_31_0.png").convert("L")).astype(int)>130
M=np.zeros((1005,2319),bool); M[:,:1602]|=A; M[:,1598:]|=B
Image.fromarray((~M).astype("uint8")*255).save("dessins/tbm900_factory_joined.png")
np.save("v/mosa.npy",M)
def z(box,s,out,step):
    a=Image.fromarray((~M).astype("uint8")*255)
    c=a.crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.NEAREST).convert("RGB")
    d=ImageDraw.Draw(c)
    for x in range((box[0]//step+1)*step,box[2],step):
        X=(x-box[0])*s; d.line((X,0,X,c.size[1]),fill=(255,170,170)); d.text((X+2,2),str(x),fill=(200,0,0))
    for y in range((box[1]//step+1)*step,box[3],step):
        Y=(y-box[1])*s; d.line((0,Y,c.size[0],Y),fill=(170,170,255)); d.text((2,Y+2),str(y),fill=(0,0,200))
    c.save(out); print(out,c.size)
if __name__=="__main__":
    z((1220,150,1520,430),6,"v/m_nose.png",10)
    z((1480,150,1780,430),6,"v/m_wing.png",10)
    z((310,680,710,960),5,"v/m_toptail.png",10)
    z((430,330,590,600),7,"v/m_toproot.png",10)
