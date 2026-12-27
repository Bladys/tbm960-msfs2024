# -*- coding: utf-8 -*-
"""Extrait les traits vectoriels du catalogue Parker (deja present sur la machine, lu par la recherche) et les redresse dans le repere (u, v) en pouces.
u : perpendiculaire a l'axe, v : le long de l'axe dessine, etire pour que les cercles normaux a l'axe soient ronds. Un point avance de z vers l'observateur descend de 1,4142 z."""
import sys, numpy as np, json, math
import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont
T='C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797924992318-5a0vvu.pdf'
PX=612/1445.
DOC=None
def segments(p,box):
    global DOC
    DOC=DOC or fitz.open(T); b=np.array(box)*PX; S=[]
    for g in DOC[p-1].get_drawings():
        r=g['rect']
        if r.x1<b[0] or r.x0>b[2] or r.y1<b[1] or r.y0>b[3]: continue
        for it in g['items']:
            if it[0]=='l': S.append(np.array([it[1],it[2]]))
            elif it[0]=='c':
                a,b1,b2,c=[np.array(v) for v in it[1:5]]; t=np.linspace(0,1,8)[:,None]
                S.append((1-t)**3*a+3*(1-t)**2*t*b1+3*(1-t)*t*t*b2+t**3*c)
            elif it[0]=='re':
                r_=it[1]; S.append(np.array([(r_.x0,r_.y0),(r_.x1,r_.y0),(r_.x1,r_.y1),(r_.x0,r_.y1),(r_.x0,r_.y0)]))
            elif it[0]=='qu':
                q=it[1]; S.append(np.array([q.ul,q.ur,q.lr,q.ll,q.ul]))
    return S
def redresse(P,ang=30.,k=math.tan(math.radians(30))):
    a=math.radians(ang); ax=np.array([math.cos(a),-math.sin(a)]); n=np.array([math.sin(a),math.cos(a)]); return P@n,(P@ax)/k
VUES=dict(
  frein_disque=(166,(828,462,1045,735),417.07,368.4,12.6),
  roue_frein=(264,(350,832,560,1070),443.62,-62.5,10.174),
  roue_fus=(264,(695,620,912,860),443.62,212.3,10.174),
  frein_corps=(166,(318,764,540,1022),417.09,-66.2,12.6),
  frein_couple=(166,(994,376,1200,634),417.09,None,12.6),
  frein_plateau=(166,(668,562,872,822),417.09,None,12.6),
  ancien_corps=(166,(310,425,530,680),None,None,12.6),
  ancien_couple=(166,(765,160,975,418),None,None,12.6),
)
def traits(nom,u0=None,v0=None):
    p,box,U,V,E=VUES[nom]; U=U if u0 is None else u0; V=V if v0 is None else v0; out=[]
    for s in segments(p,box):
        u,v=redresse(s); out.append(np.stack([(u-U)/E,(v-V)/E],1))
    return out
def image(L,fen,ppi,f,grille=.5,rayons=0,cercles=True,num=True):
    """fen = (u0, u1, v0, v1) en pouces"""
    W,H=int((fen[1]-fen[0])*ppi),int((fen[3]-fen[2])*ppi); im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im); X=lambda u:(u-fen[0])*ppi; Y=lambda v:(fen[3]-v)*ppi
    if grille:
        for k in np.arange(math.ceil(fen[0]/grille),math.floor(fen[1]/grille)+1): d.line([X(k*grille),0,X(k*grille),H],fill=(205,225,255) if k*grille%1 else (150,185,250)); num and d.text((X(k*grille)+2,2),'%g'%(k*grille),fill=(30,70,200))
        for k in np.arange(math.ceil(fen[2]/grille),math.floor(fen[3]/grille)+1): d.line([0,Y(k*grille),W,Y(k*grille)],fill=(205,225,255) if k*grille%1 else (150,185,250)); num and d.text((2,Y(k*grille)+1),'%g'%(k*grille),fill=(30,70,200))
    for q in L:
        if q[:,0].max()<fen[0] or q[:,0].min()>fen[1] or q[:,1].max()<fen[2] or q[:,1].min()>fen[3]: continue
        d.line([(X(a),Y(b)) for a,b in q],fill=(0,0,0),width=2)
    im.save(f); print(f,im.size)
if __name__=='__main__':
    S=sys.argv[1]+'/'
    image(traits('roue_frein'),(-5.3,5.3,-5.7,5.9),150,S+'v_roue_frein.png')
    image(traits('roue_fus'),(-5.3,5.3,-5.2,5.6),150,S+'v_roue_fus.png')
    image(traits('frein_corps'),(-5,5,-5,6.5),150,S+'v_frein_corps.png')
    image(traits('frein_disque'),(-5.3,5.3,-5.3,5.6),150,S+'v_disque.png')
    for n in ('frein_couple','frein_plateau'):
        L=traits(n,v0=0); P=np.concatenate(L); print(n,P.min(0),P.max(0))
