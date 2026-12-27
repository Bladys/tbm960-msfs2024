import fitz,re,warnings
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797937428221-go7cm9.pdf')
for n in '12 13 80 81 82 83 84 85 86 87 88 89 90 278 324 325 326 329 331 332 333 334 335 336 337 338 339 613 616 629 631 640 641 642 643 644 645 646 647 648 649 650 651 652 660 668 672 718 722 724 730 735 736 738 739 742 744 754 764 766 772 773 774 775 777 778 780 838 858 890 893 898 899 908 925'.split():
    t=d[int(n)-1].get_text(); m=re.findall(r'Page\s+(\d+[A-Z]?\.\d+\.\d+)',t); print(f'{n}={m[-1] if m else "?"}',end='  ')
