s = open("ecrire_faits.py", encoding="utf-8").read()
a = '"Poste d\'après modification, vidéo de 2025 : https://www.youtube.com/watch?v=V0XP2xJzegQ (image à 2616 s)"]'
assert s.count(a) == 1
s = s.replace(a, '"Avion d\'après modification avec option ANCILL, vidéo de 2025 : https://www.youtube.com/watch?v=V0XP2xJzegQ (image à 2616 s)", "Avion d\'après modification sans ANCILL, N960JB : https://www.youtube.com/watch?v=rSfyakosm7A (images du bandeau haut et du tableau droit)"]')
open("ecrire_faits.py", "w", encoding="utf-8").write(s)
