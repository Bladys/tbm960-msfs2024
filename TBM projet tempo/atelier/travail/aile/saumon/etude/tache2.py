import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for nom in A[1].split(","):
    o=bpy.data.objects[nom]; me=o.data; n=len(me.loops); cn=np.zeros(3*n); me.corner_normals.foreach_get("vector",cn); cn=cn.reshape(-1,3); M=np.array(o.matrix_world); V=np.zeros(3*len(me.vertices)); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; H=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254; R=[]
    for p in me.polygons:
        g=np.array(p.normal); a=max(np.degrees(np.arccos(np.clip(g@cn[l],-1,1))) for l in p.loop_indices); R.append((a,p.area/.0254**2,*H[list(p.vertices)].mean(0),*np.round(g,2),*np.round(cn[p.loop_indices[0]],2)))
    R=np.array(R); print("RES",nom,"ecart par tranche",np.histogram(R[:,0],[0,10,20,30,40,50,60,90,180])[0].tolist())
    if nom=="SAUMON_SOMMET":
        for i in range(0,len(R),8): print("RES",i,np.round(R[i:i+8,0]).astype(int).tolist(),"centre",R[i+3,2:5].round(2).tolist(),"geo",R[i+3,5:8].tolist(),"coin",R[i+3,8:11].tolist())
    else:
        m=(R[:,0]>50)&(R[:,1]>.004)
        for r in R[m][:60]: print("RES %.0f aire %.3f"%(r[0],r[1]),r[2:5].round(2).tolist(),"geo",r[5:8].tolist(),"coin",r[8:11].tolist())
