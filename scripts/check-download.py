"""Exercise browser downloads locally. Requires playwright, Chromium, fonttools and brotli."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright

dist = Path(__file__).resolve().parents[1] / 'dist'
source = TTFont(dist / 'WaltzWorks-Display.ttf')
all_chars = set(source.getBestCmap())
axes = [axis.axisTag for axis in source['fvar'].axes]


class Site(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=dist)

    def log_message(self, *args):
        pass


def download(page, selector):
    with page.expect_download() as event:
        page.click(selector)
    file = event.value
    path = Path(folder) / file.suggested_filename
    file.save_as(path)
    return path


def check(page, expected, variable, ext='woff2'):
    page.wait_for_selector('#get[href^="blob:"]')
    path = download(page, '#get')
    font = TTFont(path)
    assert path.name.startswith('SteelCut-') and path.suffix == '.' + ext
    assert font.flavor == ('woff2' if ext == 'woff2' else None)
    assert page.inner_text('#size').lower() == page.evaluate('n=>WaltzFont.size(n)', path.stat().st_size).lower()
    assert set(font.getBestCmap()) == expected
    assert ('gvar' in font) == ('fvar' in font) == bool(variable)
    if variable:
        assert [a.axisTag for a in font['fvar'].axes] == variable
        assert any(font['gvar'].variations.values())
    for key in (0, 13, 14):
        assert font['name'].getDebugName(key) == source['name'].getDebugName(key)
    assert font['OS/2'].fsType == 0
    for record in font['name'].names:
        if record.nameID in (1, 3, 4, 6, 16):
            assert 'Waltz' not in record.toUnicode()
    family = font['name'].getDebugName(1)
    assert family == 'Steel Cut Display'
    if ext == 'woff2':
        css = page.text_content('#css')
        assert f'font-family: "{family}"' in css and f'./{path.name}"' in css
    else:
        assert page.is_hidden('#css-block')
    assert page.evaluate("""async () => {
        const face = new FontFace('Check', 'url(' + document.querySelector('#get').href + ')');
        return (await face.load()).status;
    }""") == 'loaded'
    if {75, 88} <= expected:
        features = {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}
        assert {'ss14', 'ss15'} <= features
    print(path.name, len(expected), variable, path.stat().st_size)
    return font


with ThreadingHTTPServer(('127.0.0.1', 0), Site) as server, TemporaryDirectory() as folder, sync_playwright() as pw:
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    browser = pw.chromium.launch()
    page = browser.new_page(java_script_enabled=False)
    page.goto(url)
    page.click('.site-head .action')
    assert page.url == url + '/download.html'
    for selector in ['.originals [data-current]', '.originals .outline']:
        path = download(page, selector)
        assert path.read_bytes() == (dist / path.name).read_bytes()
    page.close()
    page = browser.new_page(viewport={'width': 1440, 'height': 940})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(url + '/playground.html?sample=kiln')
    page.click('[data-base=beam]')
    page.click('[data-letter=K] [data-option="1"]')
    page.click('[data-letter=X] [data-option="1"]')
    page.click('[data-letter=K] [data-option="0"]')
    for name, value in dict(wght=620, wdth=95, drift=40, bowl=20, xbar=-50, lean=3, tracking=4).items():
        page.locator('#' + name).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}", value)
    page.click('#this-style')
    font = check(page, all_chars, [])
    css = page.text_content('#css')
    assert '"ss14"' not in css and all(s in css for s in ['"ss15" 1', '"ss11" 1', '"HSET" 1', '0.04em', '620;', '95%;'])
    assert page.locator('.axis input').evaluate_all('els=>els.map(e=>+e.value)') == [620, 95, 20, 40, -50, 3]
    page.click('[data-format=ttf]')
    check(page, all_chars, [], 'ttf')
    page.click('#reset')
    assert 'Waltz Works Display' in page.text_content('#css')
    page.click('[data-scope=basic]')
    check(page, set(TTFont(dist / 'WaltzWorks-Display-Latin.woff2').getBestCmap()), axes)
    page.click('[data-scope=typed]')
    page.fill('#words', '🚂')
    page.wait_for_selector('.problem', state='attached')
    assert not page.get_attribute('#get', 'href')
    page.fill('#words', 'KxÉ7')
    wanted = set(map(ord, ' KkXxÉé7'))
    # One style ticks all six axes. Untick five to leave Width alone fixed.
    page.click('[data-styles=fixed]')
    for tag in axes:
        if tag != 'wdth':
            page.click(f'[data-axis={tag}] .toggle')
    check(page, wanted, [a for a in axes if a != 'wdth'])
    page.click('[data-format=ttf]')
    check(page, wanted, [a for a in axes if a != 'wdth'], 'ttf')
    page.set_viewport_size({'width': 375, 'height': 812})
    page.goto(url + '/playground.html')
    page.click('.site-head .action')
    page.wait_for_selector('#choices')
    assert page.url == url + '/download.html'
    for width in [320, 375, 768, 1024, 1440]:
        page.set_viewport_size({'width': width, 'height': 812})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
    page.set_viewport_size({'width': 375, 'height': 812})
    page.click('[data-scope=western]')
    page.click('[data-styles=fixed]')
    page.wait_for_selector('#get[href^="blob:"]')
    western = TTFont(download(page, '#get'))
    assert 'fvar' not in western and {75, 88, 233, 8364} <= set(western.getBestCmap()) < all_chars
    assert not errors, errors
    browser.close()
    server.shutdown()
    print('Originals, Playground handoff, desktop and mobile downloads passed.')
