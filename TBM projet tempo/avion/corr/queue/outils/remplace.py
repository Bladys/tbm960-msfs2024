# remplace.py <fichier> <ancien.txt> <nouveau.txt> : remplace un texte present exactement une fois, sans toucher aux fins de ligne
import sys
f, a, n = sys.argv[1:4]; s = open(f, "rb").read(); a = open(a, "rb").read().rstrip(b"\n"); n = open(n, "rb").read().rstrip(b"\n"); crlf = b"\r\n" in s
if crlf: a, n = a.replace(b"\n", b"\r\n"), n.replace(b"\n", b"\r\n")
c = s.count(a); assert c == 1, "ancien texte present %d fois dans %s" % (c, f); open(f, "wb").write(s.replace(a, n)); print("remplace dans", f, len(a), "->", len(n), "octets")
