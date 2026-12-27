def boitiers_divers():
    """Boitier electronique dore derriere la poulie du compresseur, petit miroir de lecture du niveau d'huile."""
    M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); p = bloc(rect(3.3, 3.0, .10), 0, 2.2, .05, "or_verin").T(M) + aux(chc(.13), [(-1.4, -1.25), (1.4, -1.25), (-1.4, 1.25), (1.4, 1.25)], 2.2).T(M)
    E = repere((M @ np.array([-1.05, -1.5, 1.62, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.92, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.42, .42), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    p = p + somme([boite((x - .22, x + .22), (10.78, 10.95), (A_S - 70.95, A_S - 62.2), "primaire_vert", .04) for x in (.1, 1.8)]) + aux(connecteur(.42, 1.0, "acier_usine", "gaine_noire", 18, .7), [(-.05, -.75), (-.05, .75)], 0).T(repere(ps(.9, 12.0, 62.38), (0, 0, -1), (0, 1, 0)))
    # miroir [F] (vues 865 et 872) : languette vert pale a bout rond, glace, deux vis en haut, une en bas ; marquage illisible sur la photo, laisse illisible
    # sa place se lit sur les photos ; l'ame de la poutre descendant ici plus bas que sur l'avion, il est tenu devant elle par deux entretoises [E], la pointe devant le boitier
    k = .93; M = repere(np.array([2.66, 13.90, A_S - 61.14]), (1, 0, 0), norme(np.array([0, -.955, -.297]))); c = adouci([(k * a, k * b) for a, b in ((-1.18, -.68), (-1.18, .68), (.62, .68), (1.18, .40), (1.18, -.40), (.62, -.68))], [.22, .22, .55, .46, .46, .55])
    p = p + bloc(c, -.055, .055, .022, "vert_pale").T(M) + bloc(rect(1.25, .86, .04, -.12, 0), .054, .066, .004, "interieur_noir").T(M) + bloc(rect(1.20, .81, .03, -.12, 0), .06, .074, .004, "acier_poli").T(M) + aux(bombee(.08, "visserie", 9), [(-.91, -.41), (-.91, .41), (.82, 0)], .055).T(M)
    p = p + somme([boite((x - .020, x + .020), (y, y + l), (.050, .058), "interieur_noir").T(M) for x, L in ((-.96, ((-.24, .12), (-.08, .15), (.10, .13))), (-.875, ((-.19, .09), (-.06, .08), (.05, .14)))) for y, l in L])
    return p + aux(revolution([(-.43, .12), (-.05, .12)], 10, "visserie"), [(-.91, -.41), (-.91, .41)], 0).T(M)
