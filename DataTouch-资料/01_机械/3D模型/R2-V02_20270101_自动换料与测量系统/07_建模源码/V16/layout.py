from pathlib import Path
src7=Path('../V7/layout.py').read_text(encoding='utf8').rsplit('if __name__',1)[0]
src7=src7.replace("s=c.Shape.importBrep(str(i)+'.brep')","s=c.Shape.importBrep('../V7/'+str(i)+'.brep')").replace("Path('components.txt')","Path('../V7/components.txt')")
exec(src7)
