exec(open("ras.py").read())
S=scene(); c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
im=Image.new("RGB",(1830,760),"red")
a=rend(S,OEIL,c,f=2.4,taille=(900,760),soleil=(-.3,.75,.55),etiq=ETIQ); im.paste(a,(0,0))
b=rend(S,OEIL,c,f=2.4,taille=(900,760),soleil=(.5,.35,.8),etiq=ETIQ); im.paste(b,(915,0))
im.save("v_pilote.jpg",quality=92)
