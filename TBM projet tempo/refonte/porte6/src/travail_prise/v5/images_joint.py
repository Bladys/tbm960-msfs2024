# bl run.py images_joint.py <blend> <sortie> <0|1 : support de tablette> <vues> [largeur] : memes vues que images_v5, joint bas de la glace
import sys; a=sys.argv[sys.argv.index("--")+1:]; W0="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; s_=open(W0+"src/travail_prise/v5/images_v5.py",encoding="utf-8").read()
def r_(x,y):
    global s_; assert x in s_,x; s_=s_.replace(x,y)
r_('W+"src/travail_prise/v5/ctl/gele_pieces6_porte.blend"',repr(a[0])); r_('W+"src/travail_prise/v5/i_%s.png"%k',repr(a[1]+"_")+'+k+".png"')
if a[2]=="1":
    r_('def mat(n,c,r','''exec(open(W+"img/prise/controle_3/gl.py",encoding="utf-8").read(),globals())
import numpy as np
for n_,m_,t_ in Doc("TBM960_TABLETTE_LOD0.gltf").mailles({"TAB_PORTE":0,"TAB_CORPS":1.0,"TAB_GRIFFES":1.0}):
    if n_ not in ("TAB_SUPPORT","TAB_GRIFFES"): continue
    P=np.asarray(t_).reshape(-1,3); me=bpy.data.meshes.new(n_); me.from_pydata([tuple(B(p*.0254)) for p in P],[],np.arange(len(P)).reshape(-1,3).tolist()); me.update(); o=bpy.data.objects.new(n_,me); s.collection.objects.link(o); o["prise"]="mobile"; o["tab"]=1
def mat(n,c,r''')
    r_('def est_mobile(o)','''_g=mat("alu",(.35,.36,.38),.4,met=.6)
for o in bpy.data.objects:
    if "tab" in o: o.data.materials.append(_g)
def est_mobile(o)''')
r_('Z=None\nfor k in vues','''VUES['j']=(.55,(13.5,26.5,-139.5),(40.,11.4,-119.7),(0,1,0),3.4,(1500,700),(-.3,.8,.6),False)
VUES['p']=(0.0,(14.,20.,-125.),(25.4,12.6,-128.7),(0,1,0),1.5,(1500,700),(-.3,.8,.6),False)
Z=None\nfor k in vues''')
sys.argv=sys.argv[:sys.argv.index("--")+1]+a[3:]; exec(compile(s_,"images_v5","exec"),globals())
