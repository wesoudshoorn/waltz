"""Assemble static pages and reject drift before publishing. Run with --check for CI."""
import re,sys,json,html,struct,zlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
here=Path(__file__).resolve().parent
root=here.parent/'dist'
# The version comes from the font itself (release.py); nothing below spells it out.
import release
version,stamp,archive=release.version(),release.tag(),release.archive()
# The public address lives here and nowhere else. To move the site to another domain,
# change this line and run shell.py: every canonical link, og:url and link-preview
# image address is rewritten from it.
site='https://waltz.works'
# Pages outside the shared shell that carry their own link preview.
previews=('heat.html','motion/film/index.html','motion/storyboard/index.html','motion/storyboard/first.html')
# The link preview of each page: the picture a chat or a feed shows beside the link, and
# what it shows in words. share.py draws the pictures into dist/share/, all 1200 by 630.
name='Waltz Works'
cards={
 'index.html':('home.png','A typeface found on a beam, set in black capitals on an orange band.'),
 'in-use.html':('in-use.jpg','Three posters set in Waltz Works: We rolled steel all night and called it a waltz, Night shift and Heavy metal.'),
 'origins.html':('origins.jpg','Found on an I-beam. Below it the raised letters Huta Król. NP 28 on a painted steel beam.'),
 'playground.html':('playground.png','Three lines in three settings of Waltz Works: Heavy industry, Precisely sliced and Loose screws.'),
 'specimen/index.html':('glyphs.png','A grid of Waltz Works capitals, Polish letters and figures, with the A picked out in orange.'),
 'download.html':('download.png','Waltz Works set five times, from the thinnest weight to the heaviest.'),
 'studio.html':('studio.png','The letters R, Ø, 8 and K drawn as outlines.'),
 'kerning.html':('kerning.png','The letter pairs AV, TO and LY in heavy capitals.'),
 'heat.html':('heat.jpg','Waltz Works in glowing yellow letters on red-hot steel.'),
}
card_size=(1200,630)
# Where a preview says more than the page's own description.
said={'index.html':'A variable display typeface that began with a steel beam in my living room. Watch the film, try the letters and download the font.'}
author='Wes Oudshoorn'
pages={'kerning.html':'workbench','index.html':'showcase','in-use.html':'showcase','origins.html':'editorial','playground.html':'workbench','studio.html':'workbench','specimen/index.html':'workbench','download.html':'editorial'}
sizes=('text-xs','text','text-lg','title-sm','title','glyph-size')
# The rest of the scale in dist/system.css. A stylesheet may use these and nothing beside them.
widths={380,540,700,900,1180};heights={540,710}
weights=('light','regular','medium','bold','heavy','glyph-weight')
leads=('lead-title','lead-tight','lead','lead-text')
tracks=('track-title','track-control','track','track-text')
errors=[]
def require(test,msg):
    if not test:errors.append(msg)
def address(file):
    return site+'/'+re.sub(r'(?:index)?\.html$','',file)
def addressed(s,file):
    """Write the page's own address and its link preview: title, description and picture.

    The title and the description are the page's own, read from its head. A page listed in
    cards shows its card; any other page keeps the picture it names, moved to this host.
    """
    url=address(file)
    own=re.search(r'<meta property="og:image" content="https?://[^/"]+([^"]*)"',s)
    s=re.sub(r'[ \t]*(?:<link rel="canonical" [^>]*>|<meta (?:property="og:|name="twitter:)[^>]*>)\n?','',s)
    title=re.search(r'<title>(.*?)</title>',s);description=re.search(r'<meta name="description" content="([^"]*)"',s)
    require(title and description,file+' needs a title and a description for its link preview')
    if not (title and description):return s
    lines=[f'<link rel="canonical" href="{url}">',f'<meta property="og:url" content="{url}">',
        '<meta property="og:type" content="website">',f'<meta property="og:site_name" content="{name}">',
        f'<meta property="og:title" content="{title.group(1)}">',
        f'<meta property="og:description" content="{html.escape(said[file]) if file in said else description.group(1)}">']
    if file in cards:
        picture,shows=cards[file]
        lines+=[f'<meta property="og:image" content="{site}/share/{picture}">',
            f'<meta property="og:image:width" content="{card_size[0]}">',f'<meta property="og:image:height" content="{card_size[1]}">',
            f'<meta property="og:image:alt" content="{html.escape(shows)}">']
    elif own:lines.append(f'<meta property="og:image" content="{site}{own.group(1)}">')
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    indent=re.search(r'^[ \t]*(?=<title>)',s,re.M).group()
    return s.replace('<title>',''.join(line+'\n'+indent for line in lines)+'<title>',1)
def size(path):
    """Width and height of a PNG or a JPEG, read from its header."""
    data=path.read_bytes()
    if data[:8]==b'\x89PNG\r\n\x1a\n':return struct.unpack('>II',data[16:24])
    at=2
    while at<len(data) and data[at]==0xff:
        kind,length=data[at+1],struct.unpack('>H',data[at+2:at+4])[0]
        if 0xc0<=kind<=0xcf and kind not in (0xc4,0xc8,0xcc):return struct.unpack('>HH',data[at+5:at+9])[::-1]
        at+=2+length
def indexed(file):
    return '<meta name="robots" content="noindex">' not in (root/file).read_text()
def found():
    """What a search engine is told: the pages to list, and where that list is."""
    listed=[address(file) for file in cards if indexed(file)]
    sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{url}</loc></url>\n' for url in listed)+'</urlset>\n'
    robots=f'User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n'
    return {'sitemap.xml':sitemap,'robots.txt':robots}
def described(s):
    """Tell a search engine in its own format what the site is: a typeface, its maker, its licence."""
    licence=re.search(r'https://\S*openfontlicense\S*|https://\S*scripts\.sil\.org/OFL\S*',(root.parent/'OFL.txt').read_text())
    summary=html.unescape(re.search(r'<meta name="description" content="([^"]*)"',s).group(1))
    home=site+'/'
    graph=[
        {'@type':'WebSite','@id':home+'#site','url':home,'name':name,'alternateName':['Waltz Works',urlparse(site).netloc],'description':summary,'inLanguage':'en','publisher':{'@id':home+'#author'}},
        {'@type':'Person','@id':home+'#author','name':author},
        {'@type':'CreativeWork','@id':home+'#typeface','name':name+' Display','version':version,'genre':'Typeface','description':summary,'url':home,
         'image':f'{site}/share/{cards["index.html"][0]}','creator':{'@id':home+'#author'},'isAccessibleForFree':True,
         **({'license':licence.group().rstrip('.,')} if licence else {})},
    ]
    block='<script type="application/ld+json" data-shell>'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
    s=re.sub(r'<script type="application/ld\+json" data-shell>.*?</script>\n?','',s,flags=re.S)
    return s.replace('</head>',block+'\n</head>',1)
def table(data,want):
    for i in range(struct.unpack('>H',data[4:6])[0]):
        tag,_,offset,length=struct.unpack('>4sIII',data[12+16*i:28+16*i])
        if tag==want:return data[offset:offset+length]
def characters(data):
    """Every character the font's own map draws. Standard library only, like release.py."""
    cmap=table(data,b'cmap');found=set()
    for i in range(struct.unpack('>H',cmap[2:4])[0]):
        at=struct.unpack('>I',cmap[8+8*i:12+8*i])[0];kind=struct.unpack('>H',cmap[at:at+2])[0]
        if kind==4:
            count=struct.unpack('>H',cmap[at+6:at+8])[0]//2
            word=lambda offset,signed=False:struct.unpack('>h' if signed else '>H',cmap[offset:offset+2])[0]
            for n in range(count):
                end,start,delta,spot=word(at+14+2*n),word(at+16+2*count+2*n),word(at+16+4*count+2*n,True),at+16+6*count+2*n
                for c in range(start,min(end,0xfffe)+1):
                    if (word(spot+word(spot)+2*(c-start)) if word(spot) else (c+delta)&0xffff):found.add(c)
        elif kind==12:
            for n in range(struct.unpack('>I',cmap[at+12:at+16])[0]):
                first,last=struct.unpack('>II',cmap[at+16+12*n:at+24+12*n]);found.update(range(first,last+1))
    return found
def measured(n):
    """986 KB, 1.62 MB. font-export.js writes sizes the same way."""
    return f'{max(1,round(n/1000))} KB' if n<999500 else f'{n/1e6:.2f} MB'
def first_cut():
    """Approximate payload with gzip compression, excluding HTTP overhead."""
    worker=(root/'font-worker.js').read_text()
    fetched=['font-worker.js','font-cut.js']+re.findall(r"'\./(vendor/[^']+)'",worker)
    require(len(fetched)==4 and 'WaltzWorks-Display.woff2' in worker,'font-worker.js no longer names its two tools and the release webfont.')
    return sum(len(zlib.compress((root/p).read_bytes(),9)) for p in fetched)+(root/'WaltzWorks-Display.woff2').stat().st_size
def download(s):
    """Fill the Download page from the files: nothing on it is typed in."""
    font=(root/'WaltzWorks-Display.ttf').read_bytes();drawn=characters(font)
    facts={'tools':measured(first_cut()),'version':version,'characters':str(len(drawn)),'axes':str(struct.unpack('>H',table(font,b'fvar')[8:10])[0]),'zip':measured((root/(archive+'.zip')).stat().st_size)}
    def value(m):
        key=m.group(1)
        return f'<data value="{key}">{facts[key] if key in facts else measured((root/key).stat().st_size)}</data>'
    s=re.sub(r'<data value="([^"]+)">[^<]*</data>',value,s)
    s=re.sub(r'(<a [^>]*data-current href=")[^"]*"',lambda m:m.group(1)+archive+'.zip"',s)
    files={
        'woff2':{'href':f'release/{version}/WaltzWorks-Display.woff2','name':'WaltzWorks-Display.woff2','bytes':(root/'WaltzWorks-Display.woff2').stat().st_size,'characters':len(drawn)},
        'ttf':{'href':f'WaltzWorks-Display.ttf?v={stamp}','name':archive+'.ttf','bytes':len(font),'characters':len(drawn)},
    }
    s=re.sub(r"data-release='[^']*'",lambda _:"data-release='"+json.dumps(files,separators=(',',':'))+"'",s)
    # The characters the font draws, as runs of code points in hex: the page shows which ones a choice keeps.
    runs=[]
    for c in sorted(drawn):
        if runs and runs[-1][1]==c-1:runs[-1][1]=c
        else:runs.append([c,c])
    s=re.sub(r'data-drawn="[^"]*"',lambda _:'data-drawn="'+','.join(f'{a:x}' if a==b else f'{a:x}-{b:x}' for a,b in runs)+'"',s)
    # Releases up to 0.90 keep the file name they were published under, WaltzWork-Display.
    older=sorted(((m.group(1),p.name) for m,p in ((re.fullmatch(r'WaltzWorks?-Display-(\d\.\d\d)\.zip',p.name),p) for p in root.glob('WaltzWork*-Display-*.zip')) if m and m.group(1)<version),reverse=True)
    s=re.sub(r'<p class="older">.*?</p>',lambda _:'<p class="older">Earlier releases'+''.join(f'<a href="{name}" download>{v}</a>' for v,name in older)+'<!-- older --></p>',s,flags=re.S)
    # The licence the page links is the repository's own file.
    licence=root/'OFL.txt';text=(root.parent/'OFL.txt').read_text()
    if '--check' in sys.argv:require(licence.exists() and licence.read_text()==text,'dist/OFL.txt differs from OFL.txt. Run shell.py first.')
    elif not licence.exists() or licence.read_text()!=text:licence.write_text(text)
    return s
def standalone():
    source=(root/'index.html').read_text()
    name='Playground'
    description='Edit a headline, try both cuts of Waltz Works and choose your letterforms. Take the settings with you as CSS.'
    section=source.split('<section class="pad machine" id="playground">',1)[1].split('</section>',1)[0]
    section=section.replace('<h2 class="title-sm">', '<h1 class="title-sm">').replace('</h2>', '</h1>')
    code=source.split('<dialog id="code">',1)[1].split('</dialog>',1)[0]
    caret='<link rel="stylesheet" href="caret.css">\n<script defer src="caret.js"></script>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#141513">
<meta name="description" content="{description}">
<title>{name} · Waltz Works</title>
<link rel="stylesheet" href="system.css">
<link rel="stylesheet" href="site.css">
{caret}
<script defer src="site.js"></script>
<script defer src="svg-export.js"></script>
</head>
<body>
<header data-shell></header>
<main data-layout="workbench" class="standalone">
 <section class="pad machine" id="playground">{section}</section>
</main>
<footer data-shell></footer>
<dialog id="code">{code}</dialog>
</body>
</html>
'''
def shared(file):
    path=root/file
    original=path.read_text() if path.exists() else ''
    s=standalone() if file=='playground.html' else original
    base='../' if file.startswith('specimen/') else ''
    home=base or './'
    links=[('in-use.html','In use'),('origins.html','Origins'),('playground.html','Playground'),('specimen/','Glyphs')]
    def navlink(destination,label):
        current=' aria-current="page"' if file==destination or file==destination+'index.html' else ''
        return f'<a href="{base+destination}"{current}>{label}</a>'
    nav=''.join(navlink(*link) for link in links)
    directory=[
        ('origins.html','Origins','Story &amp; photographs'),
        ('specimen/','Glyphs','Characters &amp; weights'),
        ('playground.html','Playground','Try the font &amp; copy CSS'),
        ('in-use.html','In use','Poster collection')]
    directory=[d for d in directory if file not in (d[0],d[0]+'index.html')][:4]
    rows=''.join(f'<a href="{base+route}"><span>{label} <small>{detail}</small></span><i aria-hidden="true"></i></a>' for route,label,detail in directory)

    zip_kb=round((root/(archive+'.zip')).stat().st_size/1000)
    web_kb=round((root/'WaltzWorks-Display.woff2').stat().st_size/1000)
    ttf_mb=(root/'WaltzWorks-Display.ttf').stat().st_size/1000000
    shell=f'''<header data-shell class="site-head pad" id="top">
 <a class="brand" href="{home}" aria-label="Waltz Works home">Waltz <i aria-hidden="true"></i>Works</a>
 <nav id="site-nav" aria-label="Main navigation">
  {nav}
 </nav>
 <a class="action hot" href="{base}download.html">Download font</a>
 <button class="menu" aria-label="Menu" aria-controls="site-nav" aria-expanded="false"><i></i><i></i></button>
</header>'''
    foot=f'''<footer data-shell class="site-foot pad chapter">
 <h2>Go deeper<i class="fullstop"></i></h2>
 <nav class="directory" aria-label="Explore Waltz Works">{rows}</nav>
 <a class="sign" href="#top"><img src="{base}signature.svg" alt="Waltz Works · Back to top" width="819" height="102" loading="lazy"></a>
 <div class="foot"><span>Display · v{version}</span><a class="text-link" href="{base}release/{version}/WaltzWorks-Display.woff2" download>Webfont · {web_kb} KB</a><a class="text-link" href="{base}WaltzWorks-Display.ttf?v={stamp}" download="{archive}.ttf">Variable TTF · {ttf_mb:.2f} MB</a><a class="text-link" href="{base}{archive}.zip" download>Full ZIP · {zip_kb} KB</a></div>
</footer>'''
    for tag,template in [('header',shell),('footer',foot)]:
        if file=='studio.html' and tag=='footer':continue
        s,n=re.subn(r'<'+tag+r' data-shell[^>]*>.*?</'+tag+'>',lambda _:template,s,flags=re.S)
        require(n==1,file+' needs a '+tag+' placeholder')
    assets=f'''<link rel="icon" href="{base}icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{base}apple-touch-icon.png">
<link rel="manifest" href="{base}site.webmanifest">
<link rel="preload" href="{base}WaltzWorks-UI.woff2?v={stamp}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}system.css">
<script defer src="{base}system.js"></script>'''
    s=re.sub(r'(?:<link rel="icon" [^>]*>\s*(?:<link rel="apple-touch-icon" [^>]*>\s*<link rel="manifest" [^>]*>\s*)?<link rel="preload" [^>]*>\s*)?<link rel="stylesheet" href="(?:\.\./)?system.css">(?:\s*<script defer src="(?:\.\./)?system.js"></script>)?',lambda _:assets,s)
    if file in ('index.html','origins.html'):
        items=json.loads((root/'specimen/layers/index.json').read_text())
        pictures=[]
        home_gallery=file=='index.html'
        if home_gallery:items=[next(item for item in items if item['id']==key) for key in ('np28','rail36','ref09')]
        for i,m in enumerate(items):
            x,y,w,h=m['viewBox']
            t=html.escape(m['title'])
            minwidth=round(min(1200,w*62/h)) if not home_gallery else round(w*44/h)
            if not home_gallery or i>0:
                height=min(m['h'],max(h,round(w*.19)))
                y=max(0,min(m['h']-height,y-(height-h)//2));h=height
            vx,vy,vw,vh=m['viewBox']
            attr=f'--view:{w}/{h};--min-strip:{minwidth}px'
            def region(l,t,W,H):
                return f'width:{100*W/w:.7f}%;height:{100*H/h:.7f}%;left:{(l-x)*100/w:.7f}%;top:{(t-y)*100/h:.7f}%'
            pos=region(0,0,m['w'],m['h'])+';filter:'+m['filter']
            line=region(vx,vy,vw,vh)
            note='' if home_gallery else '<p>'+html.escape(m['note'])+'</p>'
            key='photo-'+m['id']
            link='origins.html#'+key if home_gallery else m['src']
            label=f'<a href="{link}">{t}</a>' if home_gallery else f'<span>{t}</span>'
            pictures.append(f'''<figure id="{key}"><div class="strip-window" role="region" aria-label="{t}"><a class="strip-photo" href="{link}" title="{t}" style="{attr}"><img loading="lazy" decoding="async" src="{m['src']}" style="{pos}" alt="{t}"><img class="overlay" style="{line}" src="{m['overlay']}" loading="lazy" alt=""></a></div><figcaption>{label}{note}</figcaption></figure>''')
        s=re.sub(r'<div class="photo-grid" id="photos">.*?<!-- photos --></div>',lambda _: '<div class="photo-grid" id="photos">\n'+'\n'.join(pictures)+'\n  <!-- photos --></div>',s,flags=re.S)
    if file=='download.html':s=download(s)
    s=re.sub(r'<main(?: data-layout="[^"]+")?(?=[ >])',f'<main data-layout="{pages[file]}"',s,count=1)
    s=addressed(s,file)
    if file=='index.html':s=described(s)
    if '--check' in sys.argv:
        require(s==original,file+' has drifted from the template. Run shell.py first.')
    elif s!=original:path.write_text(s)
    return s
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.css=[];self.refs=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            require(a['id'] not in self.ids, file+' duplicate id '+a['id']);self.ids.add(a['id'])
        if tag=='style' or re.search(r'(?:font(?:-size|-family)?|line-height|letter-spacing)\s*:',a.get('style','')):errors.append(file+' embeds UI rules')
        if tag=='link' and a.get('rel')=='stylesheet':self.css.append(a['href'])
        if tag=='label' and 'for' in a:self.refs.append(a['for'])
        self.links.extend(a[k] for k in ['href','src'] if k in a and not urlparse(a[k]).scheme)
def check_css(path):
    css=re.sub(r'/\*.*?\*/','',path.read_text(),flags=re.S)
    require('@font-face' not in css, path.name+' declares its own font')
    for key,val in re.findall(r'(?:^|[;{])\s*(font-size|font-family|font)\s*:\s*([^;}]+)',css,re.M):
        value=val.strip().replace('!important','').strip()
        allowed={'inherit','initial'}
        if key=='font-size': allowed.update('var(--'+n+')' for n in sizes)
        if key=='font-family':allowed.update(['var(--face)','var(--display-face)','var(--code-face)'])
        require(value in allowed,path.name+' outside type scale: '+key+' '+val)
    for selector in re.findall(r'(?:^|[{}])\s*([^{}]+)\{',css):
        for sel in re.sub(r'\([^()]*\)', '(...)', selector).strip().split(','):
            require(sel.strip() not in {'.segments','.segment','.action','.text-link','.site-head','.site-foot','.bench','.slider','.pad','.spread','.chapter','.picker','.options','.toggle','.key','.field','.code','.fullstop','.page-head','dialog','body','button','h1','h2','h3','p','input[type=range]'},path.name+' redefines shared '+sel)
    require('slider-thumb' not in css and 'range-thumb' not in css,path.name+' uses private range styling')
    # Five widths and two heights. A min- query starts one pixel after a max- query ends.
    for edge,side,n in re.findall(r'\((max|min)-(width|height):\s*([\d.]+)px\)',css):
        allowed=widths if side=='width' else heights
        require(float(n)-(edge=='min') in allowed,f'{path.name} has its own breakpoint: {edge}-{side} {n}px. Use one of {sorted(allowed)}.')
    for key,names,plain in (('font-weight',weights,{'inherit'}),('line-height',leads,{'inherit','1'}),('letter-spacing',tracks,{'inherit','0'})):
        for val in re.findall(r'(?:^|[;{\s])'+key+r'\s*:\s*([^;}]+)',css):
            value=val.strip()
            require(value in plain or value in {'var(--'+n+')' for n in names},f'{path.name} outside the scale: {key} {value}')
    # One rule colour, one backdrop, and no layout written as loose fractions.
    require(not re.search(r'::backdrop',css),path.name+' styles its own dialog backdrop')
    for cols in re.findall(r'grid-template-columns\s*:\s*([^;}]+)',css):
        require(not re.search(r'(?<![\w.(,])\d*\.?\d+fr(?![\w)])',re.sub(r'minmax\([^()]*\)|repeat\([^()]*(?:\([^()]*\))?[^()]*\)','',cols)),f'{path.name} divides a layout by loose fractions: {cols.strip()}. Use minmax(0,1fr), repeat() or a --split of the twelve columns.')
    require(not re.search(r'#[a-fA-F\d]{6}\b',css.replace('#11cdff','')),path.name+' defines a new colour')
def run():
    global file
    if not (root/(archive+'.zip')).is_file():sys.exit(f'The font is {version} but dist has no {archive}.zip yet. Run web-release.py first.')
    if '--check' not in sys.argv:release.retag()
    inventory={};styles=set()
    for file in pages:
        path=(root/file).resolve()
        s=shared(file)
        require('WaltzWorks-Display.woff"' not in s,file+' does not use the current webfont')
        require(archive+'.zip' in s,file+' lacks the installable download')
        page=Page();page.feed(s);inventory[path]=page
        require(page.css and page.css[0].endswith('system.css'),file+' is missing system.css')
        require(f'<main data-layout="{pages[file]}"' in s,file+' needs the common layout')
        require(s.count('system.js"')==1,file+' must include system.js once')
        require(set(page.refs)<=page.ids,file+' missing label target '+str(set(page.refs)-page.ids))
        for f in page.css[1:]: styles.add((path.parent/f).resolve())
    # Pages outside the shared shell keep to the same scale.
    for f in ('heat/heat.css','motion/film/watch.css'):styles.add((root/f).resolve())
    for css in sorted(styles):check_css(css)
    for file in previews:
        path=root/file;original=path.read_text();s=addressed(original,file)
        if '--check' in sys.argv:require(s==original,file+' has an address that differs from the template. Run shell.py first.')
        elif s!=original:path.write_text(s)
    # Every page with a card is either a shared page or a preview, and its picture is the size the tags say.
    require(set(cards)==set(pages)|(set(cards)&set(previews)),'cards names a page that shell.py does not write')
    for file,(picture,_) in cards.items():
        drawn=root/'share'/picture
        require(drawn.is_file() and tuple(size(drawn) or ())==card_size,f'share/{picture} is missing or not {card_size[0]} by {card_size[1]}. Run share.py.')
        require(not drawn.is_file() or drawn.stat().st_size<400_000,f'share/{picture} is heavier than 400 KB; some services drop a preview that large.')
    for file,text in found().items():
        path=root/file
        if '--check' in sys.argv:require(path.is_file() and path.read_text()==text,file+' is not what shell.py writes. Run shell.py first.')
        elif not path.is_file() or path.read_text()!=text:path.write_text(text)
    for path,page in inventory.items():
        for link in page.links:
            u=urlparse(link);dest=(path.parent/u.path).resolve() if u.path else path
            if dest.is_dir():dest/='index.html'
            require(dest.is_file(),path.name+' bad target '+link)
            if u.fragment and dest in inventory:
                require(u.fragment in inventory[dest].ids,path.name+' bad fragment '+link)
    from zipfile import ZipFile
    with ZipFile(root/(archive+'.zip')) as z:
        require(z.namelist()==[archive+'.ttf','OFL.txt'] and z.read(z.namelist()[0])==(root/'WaltzWorks-Display.ttf').read_bytes() and z.read('OFL.txt')==(root.parent/'OFL.txt').read_bytes(),'Download out of sync with the release')
    if errors:sys.exit('\n'.join(errors))
    print('Verified',len(pages),'shared page shells,',len(styles),'stylesheets and',sum(len(p.links) for p in inventory.values()),'references.')
if __name__=='__main__':run()
