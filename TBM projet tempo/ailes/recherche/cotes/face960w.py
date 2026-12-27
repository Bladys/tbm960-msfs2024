import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from face960b import *
from PIL import Image, ImageDraw
W={}
W['Gout']=affine('face',[(5195,2202),(5184,2250),(5177,2275),(5171,2300),(5165,2318),(5157,2333),(5146,2347),(5130,2358),(5112,2365.5),(5100,2368)],pas=4,h=4)
W['Gin']=affine('face',[(5185,2202),(5172,2250),(5159,2290),(5150,2308),(5138,2317),(5120,2319),(5100,2319.5)],pas=4,h=4)
W['Dout']=affine('face',[(1469,2152),(1479,2200),(1488.5,2250),(1494,2268),(1501,2284),(1512,2298),(1525,2308),(1540,2314),(1555,2318.5)],pas=4,h=4)
W['Din']=affine('face',[(1479,2152),(1492,2200),(1503,2243),(1512,2258),(1524,2269),(1540,2270),(1560,2270.5)],pas=4,h=4)
if __name__=='__main__':
    im=Image.open(OUT+'aopa_24_TBM_960_02_face.jpg').convert('RGB')
    for nm,(x0,y0,x1,y1),ks in (('v_face_w_bordsG.jpg',(5060,2170,5230,2400),('Gout','Gin')),('v_face_w_bordsD.jpg',(1440,2120,1610,2350),('Dout','Din'))):
        s=5; c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*s,(y1-y0)*s),Image.LANCZOS); d=ImageDraw.Draw(c)
        for k in ks:
            for x,y,_,_ in W[k]: X=(x-x0+.5)*s; Y=(y-y0+.5)*s; d.ellipse([X-2,Y-2,X+2,Y+2],outline=(255,0,0) if 'out' in k else (0,0,255))
        c.save(OUT+nm,quality=90)
    for k,v in W.items():
        A=av(v[:,:2]); print(k); print('  ',' '.join('(%.3f,%.3f)'%(abs(a),b) for a,b in A))
        q=A[:,1]>-.36; p=np.polyfit(A[q,1],abs(A[q,0]),1); print('   haut droit : dx/dy %.4f -> %.2f deg de la verticale, x au sommet (Y=0) %.4f'%(p[0],np.degrees(np.arctan(p[0])),p[1]))
