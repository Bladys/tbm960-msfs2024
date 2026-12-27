# Mots communs aux tables de l'inventaire : genres, mouvements, planches, et la table elle-meme

# ---- genres (forme de l'element)
LEV2 = "interrupteur à levier, 2 positions"
LEV3 = "interrupteur à levier, 3 positions"
LEVR = "interrupteur à levier à rappel"
PLAT2 = "interrupteur plat à bascule, 2 positions"
PLAT3 = "interrupteur plat à bascule, 3 positions"
CURS = "bascule ou curseur à rappel"
GLIS = "curseur, 2 positions"
POUS = "bouton-poussoir"
POUSL = "bouton-poussoir lumineux"
GACH = "bouton-gâchette"
TOUCHE = "touche"
ROTA = "rotacteur à crans"
ROTC = "bouton rotatif continu"
ROTP = "bouton rotatif et poussoir"
ROTD = "bouton rotatif double"
MOL = "molette"
VOLA = "volant ou roue"
LEVIER = "manette ou levier"
TIRE = "poignée ou tirette"
GARDE = "volet de protection"
DISJ = "disjoncteur"
TROU = "emplacement de disjoncteur vide"
VOY = "voyant"
ECRAN = "écran ou afficheur"
ECRANT = "écran ou commande tactile"
LAMPE = "lampe"
PRISE = "prise"
BOUCHE = "bouche d'air"
HP = "haut-parleur ou micro"
FENTE = "logement de carte"
PLAQ = "plaquette"
MOB = "pièce mobile"
EQUIP = "équipement fixe"

# ---- mouvements a animer
ENF = "enfoncement"
BAS = "bascule"
ROT = "rotation"
TRA = "translation"
PIV = "pivot"
TOU = "toucher (rien ne bouge)"
FIX = "aucun"

# ---- planches de bord
DEUX = "les deux"
APRES = "après MOD70-0800-00"
AVANT = "avant MOD70-0800-00"

# ---- classes de comptage
COMMANDES = {LEV2, LEV3, LEVR, PLAT2, PLAT3, CURS, GLIS, POUS, POUSL, GACH, TOUCHE, ROTA, ROTC, ROTP, ROTD, MOL,
             VOLA, LEVIER, TIRE, GARDE, DISJ, ECRANT}
TEMOINS = {VOY, ECRAN}
AUTRES = {TROU, LAMPE, PRISE, BOUCHE, HP, FENTE, PLAQ, MOB, EQUIP}


class Table:
    def __init__(self):
        self.zone = ""
        self.lignes = []

    def ajoute(self, panneau, repere, figure, gravure, genre, positions, repos, mouvement, sens, fonction,
               lumiere, pages, source, pos=None, taille="", note="", nb=1, planche=DEUX, seul="", option=""):
        self.lignes.append(dict(
            zone=self.zone, panneau=panneau, repere=repere, figure=figure, gravure=gravure, genre=genre,
            nombre=nb, positions=positions, repos=repos, mouvement=mouvement, sens=sens, fonction=fonction,
            lumiere=lumiere, bouge_seul=seul, planche=planche, option=option,
            position_relative=None if pos is None else {"x_pct": pos[0], "y_pct": pos[1]},
            taille=taille, page=sorted(set(pages)), source=source, note=note))
