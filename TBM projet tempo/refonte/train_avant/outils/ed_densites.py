import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_soute.py", [
('"forme commune ; bord replié [V] [E]", (0, -6, -8), densite=.6),', '"forme commune ; bord replié [V] [E]", (0, -6, -8), densite=.25),      # ces trois pieces ne servent que sans le fuselage : elles ne prennent pas la place des autres dans la planche'),
('"[V]", (4, -8, -8), densite=.8, niv=3),', '"[V]", (4, -8, -8), densite=.35, niv=3),'),
('"[V] sur le panneau ; ailleurs [E]", (0, -9, -8), 40, densite=1.2, niv=1),', '"[V] sur le panneau ; ailleurs [E]", (0, -9, -8), 40, densite=.5, niv=1),'),
])
edite("pieces_train_roue.py", [
('"[C] [D] [V] ; cotes 5.00-5 [O]", "JANTE_G")\n', '"[C] [D] [V] ; cotes 5.00-5 [O]", "JANTE_G", densite=1.25)      # lettres coulees : 2,7 mm de haut\n'),
('"[C] [D] [P] ; cotes 5.00-5 [O]", "JANTE_D")\n', '"[C] [D] [P] ; cotes 5.00-5 [O]", "JANTE_D", densite=1.25)\n'),
])
