s = open("Essais_ressenti.cs", encoding="utf-8-sig", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
a = '        Evt("GEAR_SET", 1); Evt("FLAPS_SET", 0); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; });\n'
b = '''        // 12. gaz coupes d'un coup, manette laissee un peu sous zero comme un axe mal cale, puis remise de gaz
        foreach (double v12 in Partie(12) ? new double[] { 125, 170 } : new double[0])
        {
            double vv = v12, bas = -Opt("sous_zero", .04), g12 = Opt("gaz12", vv < 140 ? .9 : .8); string n = " " + (int)vv;
            if (!Lance(H, vv, 0, 0, .5) || !EnVol("plein gaz" + n, 9, delegate { gaz = g12; Assiette(thC0 + (vv < 140 ? 7 : 4)); Ailes(0); }, null)) return false; double th = Theta();
            if (!EnVol("gaz coupes" + n, 9, delegate { gaz = bas; Assiette(th); Ailes(0); }, null) || !EnVol("remise de gaz" + n, 6, delegate { gaz = .6; Assiette(th); Ailes(0); }, null)) return false;
        }
'''
assert s.count(a) == 1; s = s.replace(a, b + a); open("Essais_coupure.cs", "w", encoding="utf-8-sig", newline="").write(s.replace("\n", "\r\n") if crlf else s)
