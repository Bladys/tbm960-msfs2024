# accoudoir : coussin separe par une rainure d'ombre, bout rapporte, surpiqure plus lisible ; dessus de l'habillage gris arriere ferme
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# boite ouverte : la joue arriere se referme en montant contre le montant
r("            V.append(v)\n        fo = fo + coque(np.stack(V, 1), FIN_MOULE)","""            V.append(v)
        if a <= 60:                                                                      # le haut de la joue arriere se couche sur le montant, sur les 2,2 derniers pouces : c'etait une boite ouverte, noire dedans, vue du siege
            z = lisse_(P[:, 1], yh - 2.2, yh)[:, None]; k0 = [V[0], V[0], V[0], V[5], V[5], V[5]]; V = [v * (1 - z) + (o * (1 - .04) + v * .04) * z for v, o in zip(V, k0)]
        fo = fo + coque(np.stack(V, 1), FIN_MOULE)""")
open(f,"w",encoding="utf-8",newline="\n").write(t)
