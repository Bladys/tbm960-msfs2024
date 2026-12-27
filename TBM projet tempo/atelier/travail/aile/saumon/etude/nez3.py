import sys; exec(open(sys.argv[2]+"/nez2.py",encoding="utf-8").read().split('if __name__=="__main__":')[0].replace("__file__","''"))
T=dict(a=[(234,.12),(236,.85),(237.5,2.1),(239,3.92),(240,4.95),(241,5.85),(242,6.48),(243,6.85),(244,6.95),(245,6.6),(246,5.6),(247.5,3.5),(249,2.0),(251,.8),(253,.15)],b=[(234,.12),(236,.85),(237.5,2.1),(239,3.92),(240,4.95),(241,5.85),(242,6.48),(243,6.85),(244,6.95),(245,6.5),(246,5.3),(247.5,3.0),(249,1.7),(251,.7),(253,.12)])
for k,t in T.items():
    t=np.array(t); a,b,c,f=ec(mk(t[:,0],t[:,1],0*t[:,1])); print(k,"\n droite",np.round(np.c_[YD[:,0],a],1)[::3].tolist(),"\n haut",np.round(b,1)[::2],"\n gauche",np.round(np.c_[YG[:,0],c],1)[::3].tolist(),"\n air",np.round(f,1)); print(" rms dessus %.2f px  air %.2f px"%(np.sqrt(np.mean(np.r_[a,b[:8],c[5:]]**2)),np.sqrt(np.mean(f[:-2]**2))))
    q=np.arange(233,256,1.); g=S.pchip(np.r_[232.5,t[:,0],256],np.r_[0,t[:,1],0]); print(" BA",np.round(B0(q)+g(q),2))
