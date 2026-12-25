"""Assemble static pages and reject drift before publishing. Run with --check for CI."""
import re,sys,json,html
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
site='https://waltz-work.w-oudshoorn.workers.dev'
# Pages outside the shared shell that carry their own link preview.
previews=('motion/film/index.html','motion/storyboard/index.html','motion/storyboard/first.html')
pages={'kerning.html':'workbench','index.html':'showcase','in-use.html':'showcase','origins.html':'editorial','playground.html':'workbench','studio.html':'workbench','specimen/index.html':'workbench'}
sizes=('text-xs','text','text-lg','title-sm','title','glyph-size')
errors=[]
def require(test,msg):
    if not test:errors.append(msg)
def addressed(s,file):
    """Write the page's own address and point its preview image at the same host."""
    url=site+'/'+re.sub(r'(?:index)?\.html$','',file)
    s=re.sub(r'<link rel="canonical" [^>]*>\s*<meta property="og:url" [^>]*>\s*','',s)
    s=re.sub(r'(<meta property="og:image" content=")https?://[^/"]+',lambda m:m.group(1)+site,s)
    return s.replace('<title>',f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<title>',1)
def standalone():
    source=(root/'index.html').read_text()
    name='Playground'
    description='Edit a headline, try both cuts of Waltz Work and choose your letterforms. Take the settings with you as CSS.'
    section=source.split('<section class="pad machine" id="playground">',1)[1].split('</section>',1)[0]
    section=section.replace('<h2>', '<h1>').replace('</h2>', '</h1>')
    code=source.split('<dialog id="code">',1)[1].split('</dialog>',1)[0]
    caret='<link rel="stylesheet" href="caret.css">\n<script defer src="caret.js"></script>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#141513">
<meta name="description" content="{description}">
<title>{name} · Waltz Work</title>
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
    web_kb=round((root/'WaltzWork-Display.woff2').stat().st_size/1000)
    ttf_mb=(root/'WaltzWork-Display.ttf').stat().st_size/1000000
    shell=f'''<header data-shell class="site-head pad" id="top">
 <a class="brand" href="{home}" aria-label="Waltz Work home"><i aria-hidden="true"></i>Waltz Work</a>
 <nav id="site-nav" aria-label="Main navigation">
  {nav}
 </nav>
 <a class="action hot" href="{base}{archive}.zip" download title="Waltz Work Display · v{version} · ZIP · {zip_kb} KB">Download font</a>
 <button class="menu" aria-label="Menu" aria-controls="site-nav" aria-expanded="false"><i></i><i></i></button>
</header>'''
    foot=f'''<footer data-shell class="site-foot pad chapter">
 <h2>Go deeper</h2>
 <nav class="directory" aria-label="Explore Waltz Work">{rows}</nav>
 <a class="sign" href="#top"><img src="{base}signature.svg" alt="Waltz Work · Back to top" width="750" height="102" loading="lazy"></a>
 <div class="foot"><span>Waltz Work Display · v{version}</span><a class="text-link" href="{base}WaltzWork-Display.woff2?v={stamp}" download>Webfont · {web_kb} KB</a><a class="text-link" href="{base}WaltzWork-Display.ttf?v={stamp}" download="{archive}.ttf">Variable TTF · {ttf_mb:.2f} MB</a></div>
</footer>'''
    for tag,template in [('header',shell),('footer',foot)]:
        if file=='studio.html' and tag=='footer':continue
        s,n=re.subn(r'<'+tag+r' data-shell[^>]*>.*?</'+tag+'>',lambda _:template,s,flags=re.S)
        require(n==1,file+' needs a '+tag+' placeholder')
    assets=f'''<link rel="icon" href="{base}mill.svg" type="image/svg+xml">
<link rel="preload" href="{base}WaltzWork-UI.woff2?v={stamp}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}system.css">
<script defer src="{base}system.js"></script>'''
    s=re.sub(r'(?:<link rel="icon" [^>]*>\s*<link rel="preload" [^>]*>\s*)?<link rel="stylesheet" href="(?:\.\./)?system.css">(?:\s*<script defer src="(?:\.\./)?system.js"></script>)?',lambda _:assets,s)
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
    s=re.sub(r'<main(?: data-layout="[^"]+")?(?=[ >])',f'<main data-layout="{pages[file]}"',s,count=1)
    s=addressed(s,file)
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
            require(sel.strip() not in {'.segments','.segment','.action','.text-link','.site-head','.site-foot','.bench','.slider','.pad','.spread','.chapter','.picker','body','button','h1','h2','h3','p','input[type=range]'},path.name+' redefines shared '+sel)
    require('slider-thumb' not in css and 'range-thumb' not in css,path.name+' uses private range styling')
    require(not re.search(r'#[a-fA-F\d]{6}\b',css.replace('#11cdff','')),path.name+' defines a new colour')
def run():
    global file
    if not (root/(archive+'.zip')).is_file():sys.exit(f'The font is {version} but dist has no {archive}.zip yet. Run web-release.py first.')
    if '--check' not in sys.argv:release.retag()
    inventory={};styles=set()
    for file in pages:
        path=(root/file).resolve()
        s=shared(file)
        require('WaltzWork-Display.woff"' not in s,file+' does not use the current webfont')
        require(archive+'.zip' in s,file+' lacks the installable download')
        page=Page();page.feed(s);inventory[path]=page
        require(page.css and page.css[0].endswith('system.css'),file+' is missing system.css')
        require(f'<main data-layout="{pages[file]}"' in s,file+' needs the common layout')
        require(s.count('system.js"')==1,file+' must include system.js once')
        require(set(page.refs)<=page.ids,file+' missing label target '+str(set(page.refs)-page.ids))
        for f in page.css[1:]: styles.add((path.parent/f).resolve())
    for css in styles:check_css(css)
    for file in previews:
        path=root/file;original=path.read_text();s=addressed(original,file)
        if '--check' in sys.argv:require(s==original,file+' has an address that differs from the template. Run shell.py first.')
        elif s!=original:path.write_text(s)
    for path,page in inventory.items():
        for link in page.links:
            u=urlparse(link);dest=(path.parent/u.path).resolve() if u.path else path
            if dest.is_dir():dest/='index.html'
            require(dest.is_file(),path.name+' bad target '+link)
            if u.fragment and dest in inventory:
                require(u.fragment in inventory[dest].ids,path.name+' bad fragment '+link)
    from zipfile import ZipFile
    with ZipFile(root/(archive+'.zip')) as z:
        require(z.namelist()==[archive+'.ttf','OFL.txt'] and z.read(z.namelist()[0])==(root/'WaltzWork-Display.ttf').read_bytes() and z.read('OFL.txt')==(root.parent/'OFL.txt').read_bytes(),'Download out of sync with the release')
    if errors:sys.exit('\n'.join(errors))
    print('Verified',len(pages),'shared page shells,',len(styles),'stylesheets and',sum(len(p.links) for p in inventory.values()),'references.')
if __name__=='__main__':run()
