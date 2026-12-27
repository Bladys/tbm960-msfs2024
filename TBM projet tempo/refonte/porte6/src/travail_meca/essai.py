"""bl essai.py : construit pieces6_mecanisme et range sortie/mecanisme_essai.blend"""
import sys,os,time,traceback; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
t=time.time(); import pieces6_mecanisme as Z; from geo import objet; from finitions import F as FI; print("import",round(time.time()-t,1),"charnieres",Z.L_CH,"tige",Z.Q_TIGE,"cordon",Z.Q_CORDON,"cadre",Z.Q_CC[:2],Z.Q_TC[:2])
for k,p in Z.PR().items(): print(k,"jeu %.1f  prise %.1f"%(p["jeu"],p["tip"]),"clair" if p["N"] is Z.CL else "noir",[round(v,1) for v in p["q"]],"w",round(float(Z.CL.w(p["q"][0])),1),round(float(Z.BN.w(p["q"][0])),1),"tranche",round(float(Z.TR_.w(p["q"][0])),1))
n=0
for d in Z.pieces():
    p=d["p"]; o=p if hasattr(p,"data") else objet(p,d["nom"],angle=getattr(p,"angle",35.)); o.name=d["nom"]; o["os"]=d["os_"]; o["module"]="mecanisme"; o.data.calc_loop_triangles(); k=len(o.data.loop_triangles); n+=k; print("  %-22s %-14s %6d"%(d["nom"],d["os_"],k)); assert all(m.name in FI for m in o.data.materials),[m.name for m in o.data.materials]
    for m in o.data.materials:
        m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); c,r,me=FI[m.name][:3]; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=me
print("triangles",n,"temps",round(time.time()-t,1)); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend",compress=True)
