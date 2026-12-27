src=open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/lance.py").read(); exec(src[:src.index("a,b=vue(E,")])
L=[]
for h,c in ((.22,.08),(.24,.12)):
    P.PM_H,P.PM_C=h,c; q=[np.hstack(vue(E,(20.37,21.32,-127.42),.26,300,240,f_haut)),np.hstack(vue((11.4,25.2,-135),(20.37,21.32,-127.42),.45,300,240,f_haut))]; L.append(np.hstack(q))
Image.fromarray(np.vstack(L).astype(np.uint8)).save(SORT)
