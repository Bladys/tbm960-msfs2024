from k58 import zoom, Image
A=zoom("n2pd_4210_3840.jpg",(3340,1295,3440,1335),18,.75,5); B=zoom("bl7c0508_orig.jpg",(3735,1670,3800,1735),18,.8,5); o=Image.new("RGB",(1800,A.height+B.height+4)); o.paste(A,(0,0)); o.paste(B,(0,A.height+4)); o.save("ref/q4.jpg",quality=92); print(o.size)
