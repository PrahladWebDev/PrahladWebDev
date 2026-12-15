#!/usr/bin/env python3
"""
Draws every picture in the profile README, each in a light and a dark version.

  assets/generated/city-*.svg    a city made from the last 12 months on GitHub: one building a week, one lit window a contribution
  assets/generated/stats-*.svg   totals and languages
  assets/stack-*.svg, assets/btn-*.svg   tech list and link buttons (change the lists below)

GitHub Actions runs this every day. It uses only GitHub's own API, so no outside image service can break the page.
  GITHUB_TOKEN=... GH_USER=... python3 .github/scripts/build_profile.py
  python3 .github/scripts/build_profile.py --first     # no data yet: a plain city with no numbers in it
"""
import datetime, json, math, os, random, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FONT = json.load(open(os.path.join(HERE, 'font.json'), encoding='utf-8')); ICONS = json.load(open(os.path.join(HERE, 'icons.json'), encoding='utf-8'))

NAME = 'Prahlad Singh'
LINES = ['Full-stack developer. I build web, mobile and desktop', 'apps, and run them on my own server.']
STACK = [
    ('Frontend', [('react', 'React'), ('vuedotjs', 'Vue.js'), ('nextdotjs', 'Next.js'), ('typescript', 'TypeScript'), ('tailwindcss', 'Tailwind CSS'), ('electron', 'Electron')]),
    ('Backend', [('nodedotjs', 'Node.js'), ('express', 'Express'), ('nestjs', 'NestJS'), ('springboot', 'Spring Boot'), ('socketdotio', 'Socket.IO'), ('webrtc', 'WebRTC')]),
    ('Data', [('mongodb', 'MongoDB'), ('mongoose', 'Mongoose'), ('mysql', 'MySQL'), ('redis', 'Redis'), ('cloudinary', 'Cloudinary'), ('googlegemini', 'Gemini API')]),
    ('Shipping', [('linux', 'Linux'), ('nginx', 'Nginx'), ('pm2', 'PM2'), ('githubactions', 'GitHub Actions'), ('googleplay', 'Google Play'), ('react', 'Expo builds')]),
]
BUTTONS = [('portfolio', 'See my portfolio', True), ('email', 'Email me', False), ('linkedin', 'LinkedIn', False), ('whatsapp', 'WhatsApp', False)]
THEMES = {
    'light': dict(text='#1c2340', soft='#56607f', line='#d5dbe8', accent='#d9442b', sky=('#8fd0f5', '#d8effb', '#fff0cf'), far='#a9d3e6', road='#4b5674', dash='#ffffff', ground='#7fb069',
                  walls=['#f2785c', '#2f8f8a', '#f4b63f', '#e8e1cf', '#c9563c', '#5b7fb8', '#f5d9a8'], lit='#173a5e', dim='#ffffff66', tree='#3f8f4f', name='#14203f', sub='#1d3357'),
    'dark': dict(text='#eef1fb', soft='#a3acc9', line='#333c57', accent='#ff8a6b', sky=('#0a1030', '#1c1f55', '#4a2f6b'), far='#191c47', road='#0c1024', dash='#f4b63f', ground='#16213a',
                 walls=['#26305c', '#1f3a52', '#3a2f5e', '#2a2f4a', '#402a4c', '#22406a', '#333a63'], lit='#ffd97a', dim='#ffffff14', tree='#1d4a45', name='#ffffff', sub='#d5dbf5'),
}

# ── drawing helpers ────────────────────────────────────────────
def width(t, size, w=500): return sum(FONT[str(w)].get(c, FONT[str(w)]['?'])[0] for c in t) * size / FONT['upm']
def text(t, x, y, size, fill, w=500, anchor='start'):
    """Text as outlines, because GitHub does not load fonts inside pictures."""
    if anchor == 'middle': x -= width(t, size, w) / 2
    elif anchor == 'end': x -= width(t, size, w)
    s = size / FONT['upm']; cx = 0; out = ''
    for c in t:
        adv, d = FONT[str(w)].get(c, FONT[str(w)]['?'])
        if d: out += f'<path transform="translate({cx})" d="{d}"/>'
        cx += adv
    return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({s:.5f} {-s:.5f})">{out}</g>'
def svg(w, h, body, label, extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">{extra}{body}</svg>'
def save(name, data):
    p = os.path.join(ROOT, 'assets', name); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(data)

# ── the city ───────────────────────────────────────────────────
W, H, BASE, STEP, ROWS = 900, 500, 428, 16, 25
def city(mode, weeks):
    c = THEMES[mode]; night = mode == 'dark'; r = random.Random(7); real = weeks is not None
    if not real: weeks = [round(6 + 17 * abs(math.sin(i * .7) * math.cos(i * .23)) + r.random() * 9) for i in range(53)]
    weeks = weeks[-53:]; per = max(1, math.ceil(max(weeks + [1]) / (ROWS * 2)))      # windows each stand for `per` contributions in a very busy year
    b = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    if night:
        for sx, sy in [(r.random() * W, r.random() * 290) for _ in range(95)]:
            if sx < 650 and sy < 200: continue                                              # keep the words clear
            b += f'<circle class="s" style="animation-delay:-{r.random()*4:.1f}s" cx="{sx:.0f}" cy="{sy:.0f}" r="{r.choice([.8,1,1.3,1.8])}" fill="#fff"/>'
        b += '<path d="M804 48a38 38 0 1 0 24 54 33 33 0 1 1-24-54z" fill="#fff3cf"/>'
    else:
        b += '<circle cx="790" cy="86" r="62" fill="#fff" opacity=".35"/><circle cx="790" cy="86" r="40" fill="#ffd25e"/>'
        for x, y, s, t in ((556, 228, .75, 46), (330, 240, .5, 60), (772, 200, .8, 52)):
            b += f'<g class="c" style="animation-duration:{t}s"><path transform="translate({x} {y}) scale({s})" d="M0 30a17 17 0 0 1 8-32 25 25 0 0 1 47-7 20 20 0 0 1 30 14 13 13 0 0 1 0 25z" fill="#fff" opacity=".9"/></g>'
    b += text(NAME, 44, 112, 82, c['name'], 800)
    for i, l in enumerate(LINES): b += text(l, 47, 154 + i * 31, 23.5, c['sub'])
    x = -6
    while x < W:                                                                            # far skyline, only for depth
        w = r.randint(26, 60); h = r.randint(50, 150); b += f'<rect x="{x}" y="{BASE-h}" width="{w}" height="{h}" fill="{c["far"]}"/>'; x += w
    x0 = (W - len(weeks) * STEP) / 2; top = max(weeks)
    for i, n in enumerate(weeks):
        x = x0 + i * STEP; on = math.ceil(n / per)
        if n == 0:                                                                          # a quiet week is a small park
            b += f'<rect x="{x+6.7:.1f}" y="{BASE-9}" width="2" height="9" fill="{c["road"]}"/><circle cx="{x+7.7:.1f}" cy="{BASE-13}" r="5.6" fill="{c["tree"]}"/>'; continue
        rows = max(3, math.ceil(on / 2) + 1); h = rows * 8 + 5; y = BASE - h; wall = c['walls'][(i * 3 + i // 5) % 7]
        b += f'<rect x="{x+.6:.1f}" y="{y}" width="{STEP-1.2}" height="{h}" fill="{wall}"/>'
        if n == top: b += f'<path d="M{x+8:.1f} {y}v-22" stroke="{c["text"]}" stroke-width="1.6"/><path d="M{x+8.6:.1f} {y-22}h13l-4 4.5 4 4.5h-13z" fill="{c["accent"]}"/>'
        elif i % 4 == 1: b += f'<rect x="{x+3:.1f}" y="{y-6}" width="7" height="6" rx="1" fill="{"#39446e" if night else "#2b3658"}"/>'          # water tank
        elif i % 4 == 3: b += f'<path d="M{x+8:.1f} {y}v-10" stroke="{c["soft"]}" stroke-width="1.3"/><circle cx="{x+8:.1f}" cy="{y-11}" r="1.7" fill="{c["accent"]}"/>'               # antenna
        spots = [(k % 2, k // 2) for k in range(rows * 2)]; lit = set(r.sample(spots, min(on, len(spots))))
        for col, row in spots:
            k = (col, row) in lit; tw = ' class="w" style="animation-delay:-%.1fs"' % (r.random() * 9) if k and night and r.random() < .12 else ''
            b += f'<rect{tw} x="{x+3.1+col*5.4:.1f}" y="{y+4.5+row*8}" width="3.4" height="4.6" fill="{c["lit"] if k else c["dim"]}"/>'
    b += f'<rect y="{BASE}" width="{W}" height="{H-BASE}" fill="{c["road"]}"/><rect y="{BASE}" width="{W}" height="5" fill="{c["ground"]}"/>'
    b += f'<path d="M0 {BASE+30}H{W}" stroke="{c["dash"]}" stroke-width="2.5" stroke-dasharray="22 18" opacity=".8"/>'
    if real:
        note = 'Each building is one week of my GitHub year. ' + ('Each lit window is a contribution.' if per == 1 else f'Each lit window is {per} contributions.')
    else: note = 'This city is drawn from my GitHub activity and changes every day.'
    b += text(note, W / 2, H - 14, 17.5, '#ffffff', 500, 'middle')
    beam = '<path d="M60 20l62-9v30z" fill="#ffe9a6" opacity=".35"/>' if night else ''
    auto = (f'<g class="auto"><g transform="translate(0 {BASE-9})">{beam}<path d="M4 34V15Q5 3 18 2h20q8 0 12 8l7 13 4 2v9z" fill="#1f9a55"/><path d="M4 16Q5 3 18 2h20q8 0 12 9v5z" fill="#ffc914"/>'
            '<path d="M27 14h16l6 11H27z" fill="#cfeefb"/><path d="M8 14h14v11H8z" fill="#10202e" opacity=".55"/><circle cx="15" cy="35" r="5.5" fill="#10131f"/><circle cx="15" cy="35" r="2" fill="#c8cede"/><circle cx="51" cy="35" r="5.5" fill="#10131f"/><circle cx="51" cy="35" r="2" fill="#c8cede"/></g></g>')
    b += auto
    s = c['sky']; extra = (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{s[0]}"/><stop offset=".5" stop-color="{s[1]}"/><stop offset=".86" stop-color="{s[2]}"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>'
        '<style>@keyframes go{from{transform:translateX(-140px)}to{transform:translateX(960px)}}@keyframes tw{50%{opacity:.25}}@keyframes of{0%,80%{opacity:1}84%,96%{opacity:.15}}@keyframes dr{50%{transform:translateX(46px)}}'
        '.auto{animation:go 24s linear infinite}.s{animation:tw 4s ease-in-out infinite}.w{animation:of 9s infinite}.c{animation:dr 50s ease-in-out infinite}'
        '@media(prefers-reduced-motion:reduce){*{animation:none!important}.auto{transform:translateX(640px)}}</style>')
    return svg(W, H, f'<g clip-path="url(#r)">{b}</g>', f'{NAME}. {" ".join(LINES)} {note}', extra)

# ── totals and languages ───────────────────────────────────────
COLORS = ['#e8674a', '#2f9c95', '#f0ae36', '#5d83c4', '#9a6fc0', '#8a94ad']
def stats(mode, d):
    c = THEMES[mode]; cells = d['cells']; b = ''; col = W / len(cells)
    for i, (v, l) in enumerate(cells):
        b += text(f'{v:,}', i * col + 4, 60, 58, c['text'], 800) + text(l, i * col + 5, 92, 21, c['soft'])
    h = 104
    if d['langs']:
        tot = sum(n for _, n in d['langs']); x = 4; b += text('Languages in my repositories', 5, 148, 21, c['text'], 800); w = W - 8; b += f'<clipPath id="b"><rect x="4" y="164" width="{w}" height="20" rx="10"/></clipPath><g clip-path="url(#b)">'
        for i, (_, n) in enumerate(d['langs']): k = w * n / tot; b += f'<rect x="{x:.1f}" y="164" width="{k+.5:.1f}" height="20" fill="{COLORS[i]}"/>'; x += k
        b += '</g>'; x, y = 5, 216
        for i, (l, n) in enumerate(d['langs']):
            t = f'{l} {100*n/tot:.0f}%'; k = width(t, 20) + 46
            if x + k > W: x = 5; y += 32
            b += f'<circle cx="{x+7}" cy="{y-7}" r="7" fill="{COLORS[i]}"/>' + text(t, x + 22, y, 20, c['text']); x += k
        h = y + 14
    return svg(W, h, b, '. '.join(f'{v} {l}' for v, l in cells) + '.' + (' Languages: ' + ', '.join(l for l, _ in d['langs']) + '.' if d['langs'] else ''))

# ── tech list and buttons ──────────────────────────────────────
def stack(mode):
    c = THEMES[mode]; w, b = 800, ''
    for i, (title, items) in enumerate(STACK):
        x = i * 203 + 2; b += text(title, x, 28, 26, c['text'], 800) + f'<rect x="{x}" y="42" width="180" height="3" fill="{c["accent"]}"/>'
        for k, (icon, label) in enumerate(items):
            y = 62 + k * 46; b += f'<rect x="{x}" y="{y}" width="36" height="36" rx="9" fill="#fff" stroke="{c["line"]}"/><svg x="{x+6}" y="{y+6}" width="24" height="24" viewBox="0 0 24 24">{ICONS[icon]}</svg>' + text(label, x + 47, y + 25, 19.5, c['text'])
    return svg(w, 342, b, '; '.join(f'{t}: ' + ', '.join(l for _, l in it) for t, it in STACK))
GLYPH = {
    'portfolio': '<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3.5 12h17M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18"/>', 'email': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/>',
    'linkedin': '<path d="M5 10v9M5 5.2v.1M10 19v-9M10 14c0-5 8-5.5 8 0v5"/>', 'whatsapp': '<path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 18.8zM9 9c0 3 3 6 6 6"/>'}
def btn(mode, key, label, main):
    c = THEMES[mode]; w = round(width(label, 20, 800) + 70); fg = ('#fff' if mode == 'light' else '#1c1024') if main else c['text']
    return svg(w, 48, f'<rect x="1.5" y="1.5" width="{w-3}" height="45" rx="10" fill="{c["accent"] if main else "none"}" stroke="{c["accent"] if main else c["soft"]}" stroke-width="2"/>'
        f'<g transform="translate(16 12)" fill="none" stroke="{fg}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{GLYPH[key]}</g>' + text(label, 50, 31, 20, fg, 800), label)

# ── GitHub data ────────────────────────────────────────────────
QUERY = '''query($login:String!,$after:String){user(login:$login){
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100,after:$after){totalCount pageInfo{hasNextPage endCursor}
    nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'''
def ask(login, token, after=None):
    q = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': QUERY, 'variables': {'login': login, 'after': after}}).encode(), {'Authorization': f'bearer {token}', 'Content-Type': 'application/json', 'User-Agent': 'profile-readme'})
    with urllib.request.urlopen(q, timeout=30) as r: d = json.load(r)
    if d.get('errors'): raise SystemExit(f'GitHub API error: {d["errors"]}')
    return d['data']['user']
def shape(pages):
    """Turns the API answer into what the pictures need."""
    cal = pages[0]['contributionsCollection']['contributionCalendar']; nodes = [n for p in pages for n in p['repositories']['nodes']]; size = {}
    for n in nodes:
        total = sum(e['size'] for e in n['languages']['edges']) or 1
        for e in n['languages']['edges']: size[e['node']['name']] = size.get(e['node']['name'], 0) + e['size'] / total      # every repository counts the same
    top = sorted(size.items(), key=lambda x: -x[1]); langs = top[:5] + ([('Other', sum(n for _, n in top[5:]))] if len(top) > 5 else [])
    weeks = [sum(d['contributionCount'] for d in w['contributionDays']) for w in cal['weeks']]; run = best = 0
    for d in (x for w in cal['weeks'] for x in w['contributionDays']): run = run + 1 if d['contributionCount'] else 0; best = max(best, run)
    return weeks, {'cells': [(cal['totalContributions'], 'contributions in 12 months'), (pages[0]['repositories']['totalCount'], 'public repositories'), (sum(n['stargazerCount'] for n in nodes), 'stars')], 'langs': langs}
def main():
    if '--first' in sys.argv: weeks, d = None, {'cells': [(673, 'commits this year'), (22, 'repositories'), (61, 'stars')], 'langs': []}
    else:
        login, token = os.environ.get('GH_USER'), os.environ.get('GITHUB_TOKEN')
        if not login or not token: sys.exit('GH_USER and GITHUB_TOKEN are needed')
        pages = [ask(login, token)]
        while pages[-1]['repositories']['pageInfo']['hasNextPage']: pages.append(ask(login, token, pages[-1]['repositories']['pageInfo']['endCursor']))
        weeks, d = shape(pages)
    for m in THEMES:
        save(f'generated/city-{m}.svg', city(m, weeks)); save(f'generated/stats-{m}.svg', stats(m, d)); save(f'stack-{m}.svg', stack(m))
        for b in BUTTONS: save(f'btn-{b[0]}-{m}.svg', btn(m, *b))
if __name__ == '__main__': main()
