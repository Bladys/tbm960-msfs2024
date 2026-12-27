# -*- coding: utf-8 -*-
"""Raccorde les ecrans du poste aux systemes : temperature de turbine, Ng, huile, messages du FADEC, couple disponible (bout de l'arc vert). Une seule fois ; s'arrete si c'est deja fait."""
import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/Copys/rays-aircraft-tbm960-nez/Ecran/TBM960_Ecran.js"
s = open(p, encoding="utf-8", newline="").read(); assert "SYS_T1" not in s, "deja fait"; nl = "\r\n" if "\r\n" in s else "\n"
def r(a, b):
    global s
    a, b = a.replace("\n", nl), b.replace("\n", nl); assert s.count(a) == 1, (s.count(a), a[:120]); s = s.replace(a, b)
r('''		l.ajouter("ias", "AIRSPEED INDICATED", "knots", 1);
		l.ajouter("couple",''', '''		l.ajouter("ias", "AIRSPEED INDICATED", "knots", 1);
		/* valeurs et messages calcules par les systemes de l'avion (modele TBM960_HELICE.xml, morceaux SYS_) ; sysT reste a 0 s'ils ne tournent pas */
		l.ajouter("sysT", "L:1:TBM960_SYS_T1", "number", 10);
		l.ajouter("sItt", "L:1:TBM960_ITT_C", "number", 2);
		l.ajouter("sNg", "L:1:TBM960_NG_PCT", "number", 3);
		l.ajouter("sHuileP", "L:1:TBM960_HUILE_PSI", "number", 10);
		l.ajouter("sHuileT", "L:1:TBM960_HUILE_C", "number", 10);
		l.ajouter("dispo", "L:1:TBM960_TRQ_DISPO", "number", 10);
		l.ajouter("fadec", "L:1:TBM960_FADEC_ETAT", "number", 5);
		l.ajouter("casProt", "L:1:TBM960_CAS_ENGPROT", "number", 10);
		l.ajouter("casDrapeau", "L:1:TBM960_CAS_FEATHER_MISM", "number", 10);
		l.ajouter("casDrapeauOk", "L:1:TBM960_CAS_FEATHER_SEC", "number", 10);
		l.ajouter("casLimaille", "L:1:TBM960_CAS_CHIP", "number", 10);
		l.ajouter("casDepasse", "L:1:TBM960_CAS_EXCEED", "number", 10);
		l.ajouter("couple",''')
r('''			this.V.itt = this.temperature.maj(this.V, dt);
''', '''			const V = this.V, secours = this.temperature.maj(V, dt);
			if (V.sysT > 0) { V.itt = V.sItt; V.ng = V.sNg; V.huileP = V.sHuileP; V.huileT = V.sHuileT; } else { V.itt = secours; V.dispo = 100; }
''')
r('''		{ n: 2, texte: "NIVEAU BAS GAUCHE",''', '''		{ n: 2, texte: "PROTECTION MOTEUR", delai: 0, test: V => V.casProt > 1.5 },
		{ n: 2, texte: "LIMAILLE HUILE", delai: 0.5, test: V => V.casLimaille > 1.5 },
		{ n: 2, texte: "DRAPEAU ANORMAL", delai: 0, test: V => V.casDrapeau > 1.5 },
		{ n: 2, texte: "NIVEAU BAS GAUCHE",''')
r('''		{ n: 2, texte: "ALLUMAGE", delai: 0,''', '''		{ n: 2, texte: "D\\u00c9PASSEMENT", delai: 0.5, test: V => V.casDepasse > 1.5 },
		{ n: 2, texte: "ALLUMAGE", delai: 0,''')
r('''		{ n: 1, texte: "D\\u00c9MARREUR", delai: 0, test: V => V.demarreur > 0.5 }
''', '''		{ n: 1, texte: "D\\u00c9PART INTERROMPU", delai: 0, test: V => Math.round(V.fadec) === 5 },
		{ n: 1, texte: "VENTILATION", delai: 0, test: V => Math.round(V.fadec) === 7 },
		{ n: 1, texte: "H\\u00c9LICE EN DRAPEAU", delai: 0.5, test: V => V.casDrapeauOk > 0.5 },
		{ n: 1, texte: "D\\u00c9MARREUR", delai: 0, test: V => V.demarreur > 0.5 && Math.round(V.fadec) !== 5 && Math.round(V.fadec) !== 7 }
''')
r("[90, 104, \"vert\"], [104, 104.6, \"ambre\"], [104.6, 110, \"rouge\"]", "[90, 104, \"vert\"], [104, 104.3, \"ambre\"], [104.3, 110, \"rouge\"]")
r("[[5136, 75], [5844, 80],", "[[5136, 75], [5512, 77], [5844, 80],")
# arc vert du couple : il s'arrete au couple disponible annonce par le FADEC [O]
r('''	function arc(parent, cx, cy, r, a0, a1, classe, epaisseur) {
		const p = polaire(cx, cy, r, a0), q = polaire(cx, cy, r, a1);
		return forme(parent, "path", classe, {
			d: "M" + p[0].toFixed(2) + " " + p[1].toFixed(2) + "A" + r + " " + r + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + q[0].toFixed(2) + " " + q[1].toFixed(2),
			fill: "none", "stroke-width": epaisseur
		});
	}''', '''	function cheminArc(cx, cy, r, a0, a1) {
		const p = polaire(cx, cy, r, a0), q = polaire(cx, cy, r, a1);
		return "M" + p[0].toFixed(2) + " " + p[1].toFixed(2) + "A" + r + " " + r + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + q[0].toFixed(2) + " " + q[1].toFixed(2);
	}

	function arc(parent, cx, cy, r, a0, a1, classe, epaisseur) {
		return forme(parent, "path", classe, { d: cheminArc(cx, cy, r, a0, a1), fill: "none", "stroke-width": epaisseur });
	}''')
r('''					const z = j.zones[k];
					arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-" + z[2], o.epaisseur);
				}''', '''					const z = j.zones[k];
					if (o.limite && k === 0) { arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-gris", o.epaisseur); }
					const e = arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-" + z[2], o.epaisseur);
					if (o.limite && k === 0) { this.vert = { e: e, cx: cx, cy: cy, r: r, j: j, a: z[0], b: z[1], fin: z[1] }; }
				}''')
r('''		maj(v, couleur, choix) {
			if (choix !== undefined''', '''		/* fin de l'arc vert, en unites de la jauge ; tout l'arc des 99,5 */
		limiter(v) {
			const g = this.vert;
			if (!g) { return; }
			const fin = v >= 99.5 || v <= 0 ? g.b : Math.round(v);
			if (fin === g.fin) { return; }
			g.fin = fin;
			g.e.setAttribute("d", cheminArc(g.cx, g.cy, g.r, this.angle(g.j, g.a), this.angle(g.j, fin)));
		}
		maj(v, couleur, choix) {
			if (choix !== undefined''')
r('''index: 26, police: "t44", bas: 34, titre: "COUPLE %" });''', '''index: 26, police: "t44", bas: 34, titre: "COUPLE %", limite: true });''')
r('''			this.debit.maj(V.debit, "blanc");
			this.huileP.maj(V.huileP, M.huileP);
			this.huileT.maj(V.huileT, M.huileT);
			this.total.mettre''', '''			this.couple.limiter(V.dispo);
			this.debit.maj(V.debit, "blanc");
			this.huileP.maj(V.huileP, M.huileP);
			this.huileT.maj(V.huileT, M.huileT);
			this.total.mettre''')
r('''				jauge: jauge, autre: autre, r: 82,''', '''				jauge: jauge, autre: autre, limite: jauge === JAUGES.couple, r: 82,''')
r('''				this.couple.maj(V.couple, M.couple);
				this.ng.maj(V.ng, M.ng);
			} else {''', '''				this.couple.limiter(V.dispo);
				this.couple.maj(V.couple, M.couple);
				this.ng.maj(V.ng, M.ng);
			} else {''')
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("ecrans raccordes :", len(s), "caracteres")
