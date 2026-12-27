import sys; from PIL import Image
A="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; O=A+"img/prise/controle_2/t/"; N=A+"src/travail_prise/v5/c2/"; k=sys.argv[2:]; W=630
s=None
for j,f in enumerate(k):
    for r,d in enumerate((O,N)):
        i=Image.open(d+f+".png").convert("RGB"); h=int(W*i.size[1]/i.size[0]); i=i.resize((W,h),Image.LANCZOS)
        if s is None: s=Image.new("RGB",(len(k)*(W+4),2*(h+4)))
        s.paste(i,(j*(W+4),r*(h+4)))
s.save(A+"src/travail_prise/v5/"+sys.argv[1],quality=90)
