s=open("t1.py",encoding="utf-8").read()
s=s.replace("L=[1335,1345,1355,1365,1375,1426,1436,1446,1456,1466]","L=[1335,1345,1355,1365,1375,1420,1433,1446,1459,1466]")
s=s.replace("for k,l0 in enumerate(L):\n","BIG=im\nfor k,l0 in enumerate(L):\n    im=Image.new('RGB',(w,h),'white'); D=ImageDraw.Draw(im)\n").replace("ox,oy=(k%5)*w+20*E,(k//5)*h+40*E","ox,oy=30*E,20*E").replace("D.rectangle([(k%5)*w,(k//5)*h,(k%5+1)*w,(k//5+1)*h],outline=(180,180,180))","D.rectangle([0,0,w-1,h-1],outline=(180,180,180)); BIG.paste(im,((k%5)*w,(k//5)*h))").replace("(ox-19*E,oy-39*E)","(5,5)").replace("im.save(","BIG.save(").replace("E=9;","E=12;").replace("w=60*E","w=44*E").replace("h=46*E","h=40*E").replace("ox,oy=30*E,20*E","ox,oy=26*E,6*E")
open("t1.py","w",encoding="utf-8").write(s)
