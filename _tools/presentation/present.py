"""Build and publish one listing's presentation from its saved data. One copy per listing.

Usage:
  python3 _tools/presentation/present.py SPEC_DIR            build into /tmp/present-<name>/ (then publish that folder to
                                                              the listing's one private artifact, same link every time)
  python3 _tools/presentation/present.py SPEC_DIR --site     also put it on Frank's public site (only when he says to share it)

Listing data is private: it lives in Lucido HQ (dashboard database, doc presentations/<listing>), not in this repo.
A run writes that doc to SPEC_DIR/spec.json, puts the photo and map next to it, then runs this script.
SPEC_DIR holds:
  spec.json   everything build_presentation.py reads (see its docstring), plus:
              site       folder name on the site, e.g. "198-lakeview-presentation-7c2e91" (made once, never changed)
              card_photo optional photo for the text-message card (defaults to "photo")
  photo/map   image files named in spec.json, relative to that folder

Refreshing = update the numbers in spec.json (comps, actives, market, date) and run this again.
Page switches = "hide" (list of page ids) and "show_price" (true/false) in spec.json.
The link never changes, so the seller's saved link and home-screen icon always show the latest copy.
"""
import sys, os, json, shutil, subprocess, datetime, html, tempfile

T = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(T))
sys.path.insert(0, T)
import build_presentation as bp

def card(out, kicker, addr, forwho, photo):
    """Branded 1200x630 text-message card, same look as make_link.py."""
    E = html.escape
    head = 'file://' + os.path.join(R, 'img', 'frank-centered.jpg')
    left = (f'<div class="ph" style="background-image:url(file://{os.path.abspath(photo)})"><div class="hd" style="background-image:url({head})"></div></div>'
            if photo else f'<div class="ph" style="background:url(file://{R}/next/og.jpg) -80px -105px/1200px 630px"></div>')
    doc = f'''<html><head><style>
body{{margin:0;width:1200px;height:630px;background:#0f2d5c;font-family:Poppins,Montserrat,Arial,sans-serif;color:#fff;display:flex;align-items:center;gap:56px;padding:0 70px;box-sizing:border-box}}
.ph{{width:440px;height:440px;background-size:cover;background-position:center;flex:0 0 auto;border-radius:22px;position:relative;border:4px solid #fff}}
.hd{{position:absolute;right:-26px;bottom:-26px;width:150px;height:150px;border-radius:50%;border:6px solid #0f2d5c;background-size:cover;background-position:center 20%}}
.k{{font-size:30px;font-weight:600;color:#9fc3f0;letter-spacing:.02em}}h1{{font-size:58px;line-height:1.08;margin:6px 0 0}}
.f{{font-size:32px;font-weight:600;margin-top:22px}}.n{{white-space:nowrap;font-size:26px;color:#c8d6ee;margin-top:26px}}
</style></head><body>{left}<div><div class="k">{E(kicker)}</div><h1>{E(addr)}</h1><div class="f">{E(forwho)}</div><div class="n">Frank Lucido, REALTOR® · Top 5% All-Star</div></div></body></html>'''
    f = os.path.join(tempfile.mkdtemp(), 'card.html'); open(f, 'w').write(doc)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1200, 'height': 630})
        pg.goto('file://' + f); pg.wait_for_timeout(800); pg.screenshot(path=out, type='jpeg', quality=88); b.close()

def main():
    d = os.path.abspath(sys.argv[1]); lid = os.path.basename(d.rstrip('/')); local = '--site' not in sys.argv
    S = json.load(open(os.path.join(d, 'spec.json')))
    S.setdefault('date', datetime.date.today().strftime('%B %-d, %Y'))
    for k in ('photo', 'map', 'card_photo'):
        if S.get(k): S[k] = os.path.join(d, S[k])
    od = os.path.join('/tmp', 'present-' + lid); shutil.rmtree(od, ignore_errors=True)
    base = ''.join(c if c.isalnum() else '-' for c in S['address']).strip('-')
    while '--' in base: base = base.replace('--', '-')
    pdf = f'{base}-Listing-Presentation.pdf'
    n = bp.write(json.loads(json.dumps(S)), od, pdf)
    print(n, 'pages built ->', od)
    if local or not S.get('site'): return
    site = S['site']
    subprocess.run([sys.executable, os.path.join(R, '_tools', 'publish_page.py'), site, os.path.join(od, 'index.html'), od,
                    S['address'].split(',')[0] + ' CMA', S['address'] + ' · Listing Presentation',
                    f"Prepared for {S['prepared_for']} · Frank Lucido, REALTOR® · Top 5% All-Star"], check=True)
    sd = os.path.join(R, site)
    for f in os.listdir(sd):   # one PDF only: drop any older-named PDF
        if f.endswith('.pdf') and f != pdf: os.remove(os.path.join(sd, f))
    shutil.copy(os.path.join(od, pdf), os.path.join(sd, pdf))
    card(os.path.join(sd, 'og.jpg'), 'Listing Presentation', S['address'], 'Prepared for ' + S['prepared_for'],
         S.get('card_photo') or S.get('photo'))
    print('https://franklucidohomes.github.io/trades/' + site + '/')

if __name__ == '__main__':
    main()
