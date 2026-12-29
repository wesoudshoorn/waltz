"""Write the two posters the film builds up in layers without their lettering: room-plate.svg and mark-plate.svg.

    python plates.py <dist/specimen/posters> <folder to write into>

room loses its five orange lines and the small line under them; mark loses its four guides, the site mark
and the note in the corner. The photograph, the grain and the dust stay, so each plate registers with its
poster pixel for pixel, and editions.py can uncover the lettering piece by piece.
"""
import re,sys
from pathlib import Path
src,out=Path(sys.argv[1]),Path(sys.argv[2])
room=(src/'room.svg').read_text()
plate,n=re.subn(r'<path fill="#ff531b"[^>]*/>','',room);assert n==6,n
(out/'room-plate.svg').write_text(plate)
mark=(src/'mark.svg').read_text()
plate,a=re.subn(r'<path d="M[^"]*" stroke="#fff7df"[^>]*/>','',mark)
plate,b=re.subn(r'<g transform="[^"]*"><path fill="#fff7df"[^>]*/><rect[^>]*/></g>','',plate)
plate,c=re.subn(r'<path fill="#fff7df"[^>]*/>','',plate);assert (a,b,c)==(4,1,5),(a,b,c)
(out/'mark-plate.svg').write_text(plate)
