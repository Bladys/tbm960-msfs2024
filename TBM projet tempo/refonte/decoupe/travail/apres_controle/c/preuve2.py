# preuve 2 : issue de secours ouverte, flanc droit sous le hublot, vu de la cabine
import json
from zoom import *
A = json.load(open("joueur_ouvert.json"))
L = [max((o for o in A if o["lab"] == "cabine"), key=lambda o: o["ciel"]), max((o for o in A if o["lab"] == "tete_pil" and o["eye"][0] > .45), key=lambda o: o["ciel"])]
zoome([("ouvert", o["eye"], o["look"], o["tan"]) for o in L], "preuve_issue.png")
