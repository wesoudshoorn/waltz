#!/usr/bin/env python3
"""Draw the link previews: the picture a chat or a feed shows beside a link to the site.

    python development-display/share.py           draws every card into dist/share/
    python development-display/share.py home      draws only the cards named

Each card is 1200 by 630 pixels, the size shell.py writes into the pages. share/cards.html
holds the drawings: it uses the site's own stylesheet, so the faces, the colours and the mark
are the ones the site shows. The card for Hot steel is the page itself. A browser sets the
type, as it does for a visitor, and this script saves what it shows.

shell.py names the card of each page (cards) and checks that every picture is there and has
the right size. release.py notes which font the cards were made from, so the site check asks
for new ones after the font changes. Two runs do not give the same bytes: the browser's
drawing of type differs between versions, and the steel on the Hot steel page moves.

Needs Chrome or Chromium (set CHROME to its path if it is not found) and Pillow
(development-display/requirements-art.txt).
"""
import functools,http.server,io,os,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from PIL import Image
import release,shell

root=Path(__file__).resolve().parents[1]
out=root/'dist'/'share'
# A photograph keeps its tones as a JPEG. Flat colour and type stay sharp as a PNG.
QUALITY=82
# Milliseconds the page gets to load its fonts and pictures; the steel needs longer to heat up.
WAIT={'heat':9000}


def browser():
    names=[os.environ.get('CHROME'),'google-chrome','chromium','chromium-browser','chrome',
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    for name in names:
        found=name and shutil.which(name)
        if found:return found
    sys.exit('No Chrome or Chromium found. Set CHROME to the path of one.')


def serve():
    """Serve the checkout on a free local port, so the cards load fonts as the site does."""
    quiet=type('Quiet',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None})
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server


def main():
    wanted=sys.argv[1:]
    known={Path(picture).stem:picture for picture,_ in shell.cards.values()}
    for card in wanted:
        if card not in known:sys.exit(f'No card named {card}. There are: {", ".join(known)}.')
    chrome=browser();server=serve();port=server.server_address[1]
    facts=f'characters={len(shell.characters(release.font.read_bytes()))}'
    out.mkdir(exist_ok=True);made=[]
    with tempfile.TemporaryDirectory() as scratch:
        for card,picture in known.items():
            if wanted and card not in wanted:continue
            page='dist/heat.html' if card=='heat' else f'development-display/share/cards.html?card={card}&{facts}'
            shot=Path(scratch)/(card+'.png')
            width,height=shell.card_size
            subprocess.run([chrome,'--headless=new','--no-sandbox','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1',
                f'--user-data-dir={scratch}/profile',f'--window-size={width},{height}',f'--virtual-time-budget={WAIT.get(card,5000)}',
                f'--screenshot={shot}',f'http://127.0.0.1:{port}/{page}'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            image=Image.open(shot).convert('RGB')
            if image.size!=shell.card_size:sys.exit(f'{card} came out as {image.size[0]} by {image.size[1]}.')
            target=out/picture;data=io.BytesIO()
            if target.suffix=='.jpg':image.save(data,'JPEG',quality=QUALITY,optimize=True,subsampling=0)
            else:image.quantize(256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(data,'PNG',optimize=True)
            target.write_bytes(data.getvalue());made.append(target)
            print(f'{target.relative_to(root)}  {len(data.getvalue())/1000:.0f} KB')
    server.shutdown()
    release.record(*made)


if __name__=='__main__':
    main()
