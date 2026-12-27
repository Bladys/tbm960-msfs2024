S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
r("VO_P, VO_G = (.180, .200, .055), (.250, .272, .060)","VO_P, VO_G = (.180, .226, .055), (.250, .296, .060)")
r('"couture_lisere", leve=.006), "couture_lisere", "Double surpiqûre claire','"couture_claire", leve=.006), "couture_claire", "Surpiqûre claire')
r("((-.30, -.012), (-.12, .004), (-.02, .012), (.025, .008), (.045, -.02), (.045, -.07))","((-.115, -.05), (-.080, .007), (-.02, .014), (.025, .009), (.045, -.02), (.045, -.07))")
i=t.index("def reperes_(L):"); j=t.index("def voyant_(M, V, f, grand=False):")
t=t[:i]+'''def reperes_(L):
    """disques des reperes de verrouillage. L : [(repere de la fenetre, cotes)] ; rend les disques rouges rayes de blanc en biais, fixes au fond des puits, et les disques verts, juste devant eux : un seul groupe, qui recule derriere les rouges des que le levier tourne"""
    ro, ve = Piece(), Piece()

    def pose(p, M, Q, z, fin): p.ajoute(np.array([(M @ [*v, z, 1])[:3] for v in Q]), [tuple(range(len(Q)))], [[(v[0], v[1]) for v in Q]], fin)
    for M, (r, R_, z) in L:
        c = r + .020; s = math.sqrt(.5); a = [(c * math.cos(v * RAD), c * math.sin(v * RAD)) for v in range(0, 360, 20)]; pose(ve, M, a, -z, "vert_vif"); l = .50 * c
        for k in range(-2, 2):                                                        # quatre bandes a 45 degres
            q = coupe_(coupe_(a, (s, s), (k + 1) * l), (-s, -s), -k * l)
            if len(q) > 2: pose(ro, M, q, -z - .014, "rouge_vif" if k % 2 else "plastique_blanc")
    return ro, dict(p=ve, nom="PP_REPERES", os_="PP_REPERES", atlas="P", densite=1.6, ouvert=1, eclate=(-12, 0, 0), ref="[E] principe du 930 ; places [O] figure du manuel", libelle="Repères verts des verrous : ils s'effacent derrière un disque rouge rayé de blanc dès que le levier tourne")


'''+t[j:]
r('    L.append(reperes_([(m, VO_P) for m in R["voyants"]] + [(R["voyant_levier"], VO_G)]))\n','')
r('vo = somme([w[0] for w in W]); ve = somme([w[1] for w in W])','vo = somme([w[0] for w in W]); ve = somme([w[1] for w in W]); ro, re_ = reperes_([(m, VO_P) for m in R["voyants"]] + [(R["voyant_levier"], VO_G)]); vo = vo + ro; L.append(re_)')
r("(0, 0, -1.0)" if False else "(X_ALCOVE, -1.50, -122.12)","(X_ALCOVE, -1.50, -122.38)")
i=t.index("    p = X.bloc(X.rect(5.30, 3.30"); j=t.index("\n",i); t=t[:i]+'    p = X.bloc(X.rect(4.86, 3.24, .32, pas=22), -.03, .062, .022, "alu_poli_ext") + tetes(np.eye(4), [(x, y, .058) for x in (-2.12, 2.12) for y in (-1.30, 1.30)], .115, "visserie", 10)'+t[j:]
r('if o["nom"] in ("PP_BAGUE_BOUTON",','if o["nom"] in ("PP_PLAQUE_PIED", "PP_BAGUE_BOUTON",')
open(f,"w",encoding="utf-8",newline="\n").write(t)
f=S+"mouv_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
r("# reperes de verrouillage : les quatre disques glissent ensemble derriere leurs fenetres, du vert au rouge raye de blanc, des que le levier interieur commence a tourner [E]","# reperes de verrouillage : les quatre disques verts reculent ensemble de 3 mm derriere les disques rouges rayes de blanc, fixes, des que le levier interieur commence a tourner [E]")
r("(.019, -.019, -.600)","(.110, .035, .004)")
open(f,"w",encoding="utf-8",newline="\n").write(t)
