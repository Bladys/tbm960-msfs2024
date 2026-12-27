# vz.py : voir_fus.py (cameras de cams.json) avec la peinture exterieure en bleu brillant et un ciel a bandes : juge les reflets
import sys, os
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; s=open(S_,encoding="utf8").read(); a='os.path.join(ICI, "photos_fus.json")'; assert s.count(a)==1
s=s.replace(a,'"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/empennage/cams.json"'); b="\npose(ETAT)\n"; assert s.count(b)==1
s=s.replace(b,'''
for m in bpy.data.materials:
    if m.use_nodes and any(k in m.name.lower() for k in ("fuselage_ext","ventre_ext")):
        n=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
        if n:
            for k,v in (("Base Color",(.004,.07,.16,1)),("Roughness",.03),("Metallic",0.0)):
                i=n.inputs[k]
                for l in list(i.links): m.node_tree.links.remove(l)
                i.default_value=v
            for l in list(n.inputs["Normal"].links): m.node_tree.links.remove(l)
            if "Coat Weight" in n.inputs: n.inputs["Coat Weight"].default_value=1.0; n.inputs["Coat Roughness"].default_value=.02
print("line materiaux", [m.name for m in bpy.data.materials][:60])
nt=w.node_tree; nt.nodes.clear(); tc=nt.nodes.new("ShaderNodeTexCoord"); sx=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"],sx.inputs[0]); mm=nt.nodes.new("ShaderNodeMath"); mm.operation="ARCSINE"; nt.links.new(sx.outputs[2],mm.inputs[0]); mu=nt.nodes.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=float(Q.get("bandes","18")); nt.links.new(mm.outputs[0],mu.inputs[0]); si=nt.nodes.new("ShaderNodeMath"); si.operation="SINE"; nt.links.new(mu.outputs[0],si.inputs[0]); rp=nt.nodes.new("ShaderNodeValToRGB"); e=rp.color_ramp.elements; e[0].position,e[0].color=.45,(.03,.03,.035,1); e[1].position,e[1].color=.55,(1.3,1.3,1.3,1); ad=nt.nodes.new("ShaderNodeMath"); ad.operation="MULTIPLY_ADD"; ad.inputs[1].default_value=.5; ad.inputs[2].default_value=.5; nt.links.new(si.outputs[0],ad.inputs[0]); nt.links.new(ad.outputs[0],rp.inputs[0]); bg=nt.nodes.new("ShaderNodeBackground"); nt.links.new(rp.outputs[0],bg.inputs[0]); ou=nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0],ou.inputs[0])
def lumiere(*a):
    for l in LU: l.data.energy=0

pose(ETAT)
'''); g={"__name__":"__main__","__file__":S_}; exec(compile(s,S_,"exec"),g)
