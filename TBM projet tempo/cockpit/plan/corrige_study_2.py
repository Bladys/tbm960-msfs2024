import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faire_plan_study.py"); s = open(p, encoding="utf-8", newline="").read()
R = [("<li>Suivre le manuel du vrai avion, du premier geste au dernier, sans rien adapter.</li>", "<li>Suivre les procédures du vrai manuel, de la mise en route à l'arrêt, pannes comprises.</li>"),
     ("<li>Préparer un vol avec ses tableaux : la vitesse sera juste à 2 % près, la consommation à 3 %, les longueurs de piste à 10 %.</li>", "<li>Préparer un vol avec ses tableaux. Je vise 2 % d'écart au plus sur la vitesse, 3 % sur la consommation, 10 % sur les longueurs de piste.</li>"),
     ("<p>Une barre nourrit un groupe d'équipements. Chaque disjoncteur en coupe un seul.</p>", "<p>Une barre nourrit un groupe d'équipements, et chaque disjoncteur en protège un.</p>")]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print(len(R), "remplacements")
