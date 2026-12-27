import sys
try:
    import fitz
    d = fitz.open(sys.argv[1]); print(len(d), "pages")
    for i, p in enumerate(d): print("=== page", i + 1, p.rect); print(p.get_text()[:3500]); p.get_pixmap(dpi=220).save(sys.argv[2] + "/fiche_p%d.png" % (i + 1)); print([(k[0], k[2], k[3]) for k in p.get_images(full=True)])
except ImportError:
    import pypdf; d = pypdf.PdfReader(sys.argv[1]); print(len(d.pages)); print("\n".join(p.extract_text() for p in d.pages)[:5000])
