import sys; sys.path.insert(0,"."); exec(open("red/ellip.py").read().split('if __name__=="__main__"')[0])
Image.MAX_IMAGE_PIXELS=None; B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/"
lin=lambda v: np.where(np.asarray(v,float)/255<=.04045,np.asarray(v,float)/255/12.92,((np.asarray(v,float)/255+.055)/1.055)**2.4)
for nom,f,b,c0,ax,an,noir in (("F-HAHF 960","antennes/img/z_960_dessus.jpg",(1054,976,1086,999),(1069,987),(5.5,3.),-.2,(1140,985,1200,1000)),("N694PB 900","antennes/img/z_900_dessus.jpg",(1205,1822,1255,1862),(1232,1842),(12,3.5),-.35,(1500,1760,1560,1800)),("F-HGDA 940","antennes/img/z_940_009.jpg",(2234,1418,2274,1452),(2254,1435.5),(7.,3.),-.1,(2140,1380,2180,1400)),("a960","structure/img/aopa_960_01.jpg",(2062,1779,2106,1800),(2084.3,1789),(14,3.5),.2,(2196,1764,2206,1772)),("a980","structure/img/aopa_980_3.jpg",(2508,1094,2546,1120),(2527.6,1106.9),(11.5,5),-.2,(2512,1062,2519,1069)),("850","trappes/ph/850_top.jpg",(675,575,775,618),(727,598),(37,5.5),-.12,(800,560,860,575))):
    im=np.asarray(Image.open(B+f).convert("RGB")).astype(float).mean(2); n=np.percentile(im[noir[1]:noir[3],noir[0]:noir[2]],3)
    try: p,q,e=ellipse(im,b,c0,ax,an)
    except Exception as ex: print(nom,ex); continue
    fd,ds=q[0],q[0]+q[6]; print("%-11s centre %.1f %.1f axes %.2f %.2f angle %.1f flou %.2f | fond %.0f disque %.0f noir %.0f -> clair %.2f (lineaire %.2f) reste %.1f"%(nom,p[0],p[1],p[2],p[3],np.degrees(p[4]),p[5],fd,ds,n,(ds-n)/(fd-n),(lin(ds)-lin(n))/(lin(fd)-lin(n)),e))
