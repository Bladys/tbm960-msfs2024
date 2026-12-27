p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
# embout du cable : aretes franches, sinon le seuil de 62 degres du fil arrondit tout le cylindre
r("(.44, .065), (.44, .15), (.48, .19), (.98, .19), (1.02, .16), (1.02, 0)], 12, \"acier_nu\", seuil=40)","(.44, .065), (.44, .19), (1.02, .19), (1.02, 0)], 14, \"acier_nu\", seuil=40)")
r('"[V] sur le panneau ; ailleurs [E]", (0, -9, -8), densite=1.2, niv=1),','"[V] sur le panneau ; ailleurs [E]", (0, -9, -8), 40, densite=1.2, niv=1),')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
