#!/usr/bin/env python3
"""build.py — step 5: storyboard.json + brand.json + media/words.json → public/index.html (HyperFrames composition).

usage:
  build.py <project_dir> [--cutout] [--out public] [--lexicon lexicon.json] [--no-shapes]

reads:
  <project>/brand.json        tokens, fonts, logo, CTA defaults, labels, audio levels, captions (see examples/brand.example.json)
  <project>/storyboard.json   beats: mode (split|solo|fullhim|full) + one card per sentence (see references/storyboard-schema.md)
  <project>/media/            band.mp4 (or band-cut.webm with --cutout), vert.mp4 (vert-cut.webm), voice.mp3, words.json, metadata.json
  <project>/assets/           fonts/ vendor/gsap.min.js sfx/*.mp3 music/bed.mp3 site/*.png broll/*.mp4
  <skill>/scripts/theme.css   the visual system (tokens injected from brand.json)
  lexicon: <project>/lexicon.json, else <skill>/examples/lexicon.<lang>.json  — regexes for money words (red = costs, green = wins, blue = CTA/brand)

time refs in the storyboard: "w:12" = start of word 12, "we:12" = end of word 12, a number = seconds, "end" = composition end.
Then: cd <project> && npx hyperframes check public && npx hyperframes snapshot public --frames 8 && npx hyperframes render public -o out.mp4 --fps 30
"""
import json, sys, pathlib, re, shutil, html, subprocess
SK = pathlib.Path(__file__).resolve().parent
def arg(name, default=None, flag=False):
    if flag: return name in sys.argv
    if name in sys.argv: return sys.argv[sys.argv.index(name) + 1]
    return default
PROJ = pathlib.Path(sys.argv[1]).resolve(); CUTOUT = arg('--cutout', flag=True); SHAPES = not arg('--no-shapes', flag=True)
M = PROJ / 'media'; A = PROJ / 'assets'
brand = json.load(open(PROJ / 'brand.json')); SB = json.load(open(PROJ / 'storyboard.json'))
meta = json.load(open(M / 'metadata.json')); D = round(meta['duration'], 3); W = json.load(open(M / 'words.json'))
OUT = PROJ / arg('--out', 'public' + ('-cutout' if CUTOUT else '')); OUT.mkdir(parents=True, exist_ok=True)
LANG = brand.get('lang', 'en')
lex_path = pathlib.Path(arg('--lexicon')) if arg('--lexicon') else (PROJ / 'lexicon.json' if (PROJ / 'lexicon.json').exists() else SK.parent / 'examples' / f'lexicon.{LANG}.json')
LEX = json.load(open(lex_path)) if lex_path.exists() else {'red': [], 'green': [], 'blue': []}
TOK = {'accent': '#1a56c4', 'navy': '#0e2f6e', 'paper': '#f6f8fc', 'ink': '#14203a', 'muted': '#5c6b87', 'line': '#dde4f0', 'panel': '#ffffff', 'green': '#1f9d55', 'red': '#d64545', 'gold': '#e0a82e'}
TOK.update(brand.get('tokens', {}))
FONTS = brand.get('fonts', {}); SERIF = FONTS.get('serif', 'Tinos'); SANS = FONTS.get('sans', 'Libre Franklin'); UI = FONTS.get('ui', SANS)
AUD = {'bed_volume': 0.07, 'sfx_scale': 1.0}; AUD.update(brand.get('audio', {})); AUD.update({k: v for k, v in SB.items() if k in ('bed_volume', 'sfx_scale')})
CAP = {'max_words': 3, 'gap': 0.45, 'size': 68}; CAP.update(brand.get('captions', {}))
LAB = {'before': 'BEFORE', 'after': 'AFTER', 'note': '4.8 / 5'}; LAB.update(brand.get('labels', {}))
CTA = {'title': brand.get('name', 'Brand'), 'offer': '', 'button': 'Learn more'}; CTA.update(brand.get('cta', {}))
DOMAIN = brand.get('domain', brand.get('name', ''))
FPS = 30000 / 1001
def grid(t): return round(round(max(0.0, min(t, D)) * FPS) / FPS, 4)
def T(ref):
    if isinstance(ref, (int, float)): return float(ref)
    if ref == 'end': return D
    kind, i = ref.split(':'); i = int(i)
    return W[i]['start'] if kind == 'w' else W[i]['end']
esc = html.escape
def rich(s):  # *blue* _red_ +green+
    s = esc(s)
    s = re.sub(r'\*(.+?)\*', r'<span class="hl-blue">\1</span>', s)
    s = re.sub(r'_(.+?)_', r'<span class="hl-red">\1</span>', s)
    s = re.sub(r'\+(.+?)\+', r'<span class="hl-green">\1</span>', s)
    return s
# ── local assets (never a CDN) ─────────────────────────────────────────────
for sub in ['fonts', 'vendor', 'sfx', 'music', 'site', 'broll']:
    src = A / sub; dst = OUT / 'assets' / sub; dst.mkdir(parents=True, exist_ok=True)
    if src.exists():
        for f in src.iterdir():
            if f.is_file() and not f.name.endswith('.css') and f.name != 'page-1080.png': shutil.copy2(f, dst / f.name)
(OUT / 'media').mkdir(exist_ok=True)
VID_B, VID_V = ('band-cut.webm', 'vert-cut.webm') if CUTOUT else ('band.mp4', 'vert.mp4')
for f in [VID_B, VID_V, 'voice.mp3']:
    if (M / f).exists(): shutil.copy2(M / f, OUT / 'media' / f)
    else: sys.exit(f'missing media/{f} — run prep.py' + (' and remove_background.sh' if CUTOUT else ''))
HAS_BED = (A / 'music' / 'bed.mp3').exists()
# ── geometry (derived from the band size) ──────────────────────────────────
BW, BH = meta['band']['w'], meta['band']['h']; BX = (1080 - BW) // 2; MARGIN = 20 if BW < 1080 else 0
SPLIT_Y = 1920 - BH - MARGIN; SOLO_Y = (1920 - BH) // 2
CAPH = 180; CAP_SPLIT = SPLIT_Y - CAPH + 15; ZONE_H = CAP_SPLIT - 40 - 10; SOLO_ZONE_H = SOLO_Y - 40 - 20
BAND_Y = {'split': SPLIT_Y, 'solo': SOLO_Y}; CAP_Y = {'split': CAP_SPLIT, 'solo': min(1740, SOLO_Y + BH + 30), 'fullhim': 1480, 'full': 1600}
SFX_BASE = {'pop': .32, 'whoosh': .30, 'whip': .30, 'stamp': .5, 'impact': .5, 'ticks': .42, 'chaching': .40, 'shimmer': .34, 'ding': .36, 'scratch': .38, 'fire': .38, 'riser': .34}
SFX_VOL = {k: round(v * AUD['sfx_scale'], 3) for k, v in SFX_BASE.items()}
cards_html, behind_html, js, sfx_html, ids, missing_sfx = [], [], [], [], [0], set()
def nid(p): ids[0] += 1; return f"{p}{ids[0]}"
SFX_DUR = {}
def sfx(t, name, vol=None):
    f = A / 'sfx' / f'{name}.mp3'
    if not f.exists(): missing_sfx.add(name); return
    if name not in SFX_DUR: SFX_DUR[name] = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]).decode())
    k = len(sfx_html); v = (vol or SFX_BASE[name]) * (AUD['sfx_scale'] if vol is None else 1)
    sfx_html.append(f'<audio id="{nid("sfx")}" src="assets/sfx/{name}.mp3" data-start="{grid(t)}" data-duration="{min(SFX_DUR[name], D - grid(t)):.3f}" data-volume="{v:.2f}" data-track-index="{12 + k}"></audio>')
def fmt_num(v, dec=0):
    s = f"{v:,.{dec}f}"
    return s.replace(',', ' ').replace('.', ',') if LANG == 'fr' else s
def clip(cid, z, s, e, extra=''): return f'<div id="{cid}" class="clip card {z}{extra}" data-start="{grid(s)}" data-duration="{grid(e)-grid(s):.3f}" data-track-index="2">'
def enter(sel, s, y=50, dur=.45): js.append(f'tl.fromTo("{sel}",{{y:{y},opacity:0}},{{y:0,opacity:1,duration:{dur},ease:"power3.out",immediateRender:false}},{s:.3f});')
def reveal(sel, at, y=20): js.append(f'tl.fromTo("{sel}",{{y:{y},opacity:0}},{{y:0,opacity:1,duration:.45,ease:"power3.out",immediateRender:false}},{at:.3f});')
# ── card archetypes ────────────────────────────────────────────────────────
def card_title(b, z, s, e):
    cid = nid('card'); c = b['card']; h = clip(cid, z, s, e) + '<div class="panel">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    h += f'<div class="title">{rich(c["title"])}</div>'
    if c.get('detail'): h += f'<div id="{cid}-d" class="detail" style="opacity:0">{rich(c["detail"])}</div>'
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s, 60, .55)
    if c.get('detail'): reveal(f'#{cid}-d', T(c['detail_at']) if c.get('detail_at') else s + .35, 24)
    sfx(s, 'whoosh')
def card_countup(b, z, s, e):
    cid = nid('card'); c = b['card']; tone = c.get('tone', 'blue'); at = T(c.get('at', s)); dur = c.get('dur', 1.1); hide = at - s > 0.6
    h = clip(cid, z, s, e) + '<div class="panel center">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    h += f'<div class="num tone-{tone}"{" style=opacity:0" if hide else ""}><span id="{cid}-n">{fmt_num(c.get("from", 0), c.get("dec", 0))}</span><span class="suffix">{esc(c.get("suffix", ""))}</span></div>'
    if c.get('label'): h += f'<div class="label">{rich(c["label"])}</div>'
    if c.get('sub'): h += f'<div id="{cid}-s" class="sub" style="opacity:0">{rich(c["sub"])}</div>'
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    js.append(f'{{const o={{v:{c.get("from", 0)}}};const el=document.getElementById("{cid}-n");tl.to(o,{{v:{c["to"]},duration:{dur},ease:"power2.out",onUpdate:()=>{{el.textContent=fmt(o.v,{c.get("dec", 0)});}}}},{at:.3f});}}')
    js.append(f'tl.fromTo("#{cid} .num",{{scale:.7,opacity:{0 if hide else 1}}},{{scale:1,opacity:1,duration:{dur},ease:"back.out(1.4)",immediateRender:false}},{at:.3f});')
    if c.get('sub'): reveal(f'#{cid}-s', T(c['sub_at']) if c.get('sub_at') else at + dur)
    sfx(at, 'ticks'); sfx(at + dur, 'ding', .3)
def card_stamp(b, z, s, e):
    cid = nid('card'); c = b['card']; at = T(c.get('at', s)); h = clip(cid, z, s, e) + '<div class="panel shot">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    h += f'<div class="shotwrap"><img src="assets/site/{c["img"]}.png" alt=""><div id="{cid}-st" class="stamp tone-{c.get("tone", "red")}" style="opacity:0">{esc(c["stamp"])}</div></div>'
    if c.get('caption'): h += f'<div class="detail">{rich(c["caption"])}</div>'
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    js.append(f'tl.fromTo("#{cid}-st",{{scale:2.4,opacity:0,rotation:-12}},{{scale:1,opacity:.96,rotation:-12,duration:.32,ease:"power4.in",immediateRender:false}},{at:.3f});')
    js.append(f'tl.fromTo("#{cid} .shotwrap",{{x:0}},{{x:6,duration:.05,yoyo:true,repeat:3,immediateRender:false}},{at + .3:.3f});')
    sfx(s, 'whoosh'); sfx(at + .28, 'stamp')
def card_list(b, z, s, e):
    cid = nid('card'); c = b['card']; h = clip(cid, z, s, e) + '<div class="panel">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    h += '<div class="rows">'
    for i, r in enumerate(c['rows']):
        h += f'<div id="{cid}-r{i}" class="row tone-{r.get("tone", "blue")}" style="opacity:0"><span class="dot"></span><span class="rowtext">{rich(r["text"])}<span id="{cid}-x{i}" class="strike"></span></span></div>'
    h += '</div></div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    for i, r in enumerate(c['rows']):
        at = T(r['at']); js.append(f'tl.fromTo("#{cid}-r{i}",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:.4,ease:"back.out(1.6)",immediateRender:false}},{at:.3f});'); sfx(at, 'pop')
        if r.get('strike_at'):
            st = T(r['strike_at']); js.append(f'tl.fromTo("#{cid}-x{i}",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"power2.inOut",immediateRender:false}},{st:.3f});tl.to("#{cid}-r{i}",{{opacity:.45,duration:.3}},{st:.3f});'); sfx(st, 'scratch')
        if r.get('glow_at'):
            g = T(r['glow_at']); js.append(f'tl.fromTo("#{cid}-r{i}",{{boxShadow:"0 0 0 0 rgba(0,0,0,0)"}},{{boxShadow:"0 0 0 6px {TOK["accent"]}59",duration:.35,immediateRender:false}},{g:.3f});tl.fromTo("#{cid}-r{i}",{{scale:1}},{{scale:1.04,duration:.25,yoyo:true,repeat:1,immediateRender:false}},{g:.3f});'); sfx(g, 'shimmer', .35)
def card_takeover(b, z, s, e):
    cid = nid('card'); c = b['card']; at = T(c.get('at', s)); tone = c.get('tone', 'green')
    fs = min(210, int(980 / (0.70 * max(4, len(re.sub(r'[*_+]', '', c['word']))))))
    h = clip(cid, 'z-full', s, e) + f'<div class="take{" behind" if CUTOUT else ""}">'
    if c.get('kicker'): h += f'<div id="{cid}-k" class="tkicker" style="opacity:0">{esc(c["kicker"])}</div>'
    h += f'<div id="{cid}-w" class="giant tone-{tone}" style="font-size:{fs}px;opacity:0">{rich(c["word"])}</div>'
    if c.get('after'): h += f'<div id="{cid}-a" class="tafter" style="opacity:0">{rich(c["after"])}</div>'
    h += '</div></div>'; (behind_html if CUTOUT else cards_html).append(h)
    if c.get('kicker'): reveal(f'#{cid}-k', s)
    js.append(f'tl.fromTo("#{cid}-w",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.38,ease:"back.out(2)",immediateRender:false}},{at:.3f});')
    if c.get('after'): reveal(f'#{cid}-a', T(c['after_at']) if c.get('after_at') else at + .6)
    sfx(at, 'impact')
    if at - s > 0.8: sfx(s, 'riser', .3)
def card_broll(b, z, s, e):
    cid = nid('card'); c = b['card']
    h = f'<div id="{cid}" class="card {z} browser" style="opacity:0;visibility:hidden"><div class="bwin"><div class="bbar"><span class="d r"></span><span class="d y"></span><span class="d g"></span><span class="url">{esc(DOMAIN)}</span></div>'
    h += f'<video id="{cid}-v" src="assets/broll/{c["clip"]}.mp4" data-start="{grid(s)}" data-duration="{grid(e)-grid(s):.3f}" data-track-index="1" muted playsinline></video></div>'
    if c.get('caption'): h += f'<div id="{cid}-c" class="bcap" style="opacity:0">{rich(c["caption"])}</div>'
    h += '</div>'; cards_html.append(h)
    js.append(f'tl.fromTo("#{cid}",{{y:60,autoAlpha:0}},{{y:0,autoAlpha:1,duration:.5,ease:"power3.out",immediateRender:false}},{s:.3f});tl.set("#{cid}",{{autoAlpha:0}},{e - .02:.3f});')
    if c.get('caption'): reveal(f'#{cid}-c', T(c['caption_at']) if c.get('caption_at') else s + .5)
    sfx(s, 'whoosh')
def card_chips(b, z, s, e):
    cid = nid('card'); c = b['card']; h = clip(cid, 'z-fullhim', s, e) + '<div class="chips">'; offs = [0, 80, 30, 120, 60, 100]
    for i, ch in enumerate(c['chips']):
        h += f'<div id="{cid}-c{i}" class="chip tone-{ch.get("tone", "blue")}" style="margin-left:{offs[i % len(offs)]}px;opacity:0"><span class="cdot"></span>{rich(ch["text"])}</div>'
    h += '</div></div>'; cards_html.append(h)
    for i, ch in enumerate(c['chips']):
        at = T(ch['at']); js.append(f'tl.fromTo("#{cid}-c{i}",{{scale:.5,opacity:0,y:20}},{{scale:1,opacity:1,y:0,duration:.38,ease:"back.out(1.8)",immediateRender:false}},{at:.3f});'); sfx(at, 'pop')
def card_cta(b, z, s, e):
    cid = nid('card'); c = b['card']; at = T(c.get('at', s))
    logo = brand.get('logo_svg') or (f'<img src="assets/site/{brand["logo"]}" alt="" style="height:72px">' if brand.get('logo') else '')
    arrow = f'<svg viewBox="0 0 48 48" width="72" height="72"><path d="M24 6v30M10 24l14 14 14-14" fill="none" stroke="{TOK["accent"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    h = clip(cid, z, s, e) + '<div class="panel center cta">'
    h += f'<div class="brand">{logo}<span>{esc(brand.get("name", ""))}</span></div>'
    h += f'<div class="title">{rich(c.get("title", CTA["title"]))}</div>'
    if c.get('offer', CTA['offer']): h += f'<div class="detail">{rich(c.get("offer", CTA["offer"]))}</div>'
    h += f'<div id="{cid}-b" class="btn" style="opacity:0">{esc(c.get("button", CTA["button"]))}</div><div id="{cid}-a" class="arrow" style="opacity:0">{arrow}</div>'
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    js.append(f'tl.fromTo("#{cid}-b",{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.4,ease:"back.out(2)",immediateRender:false}},{at:.3f});tl.fromTo("#{cid}-a",{{opacity:0}},{{opacity:1,duration:.3,immediateRender:false}},{at + .3:.3f});')
    n = max(0, int((e - at - .5) / 1.0) - 1)
    js.append(f'tl.fromTo("#{cid}-b",{{scale:1}},{{scale:1.06,duration:.5,yoyo:true,repeat:{2 * n + 1},ease:"sine.inOut",immediateRender:false}},{at + .45:.3f});')
    js.append(f'tl.fromTo("#{cid}-a",{{y:-10}},{{y:14,duration:.45,yoyo:true,repeat:{2 * n + 1},ease:"sine.inOut",immediateRender:false}},{at + .45:.3f});')
    sfx(s, 'whoosh'); sfx(at, 'chaching')
def card_quote(b, z, s, e):
    cid = nid('card'); c = b['card']; h = clip(cid, z, s, e) + f'<div class="panel quote"><div class="qbar"></div><div><div class="qtext">{rich(c["text"])}</div>'
    if c.get('who'): h += f'<div class="qwho">{esc(c["who"])}</div>'
    h += '</div></div></div>'; cards_html.append(h)
    js.append(f'tl.fromTo("#{cid} .panel",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:.5,ease:"power3.out",immediateRender:false}},{s:.3f});'); sfx(s, 'whip')
def card_proof(b, z, s, e):
    cid = nid('card'); c = b['card']; at = T(c.get('at', s)); dur = c.get('dur', 1.2)
    star = f'<svg viewBox="0 0 24 24" width="52" height="52"><path d="M12 2l3 6.6 7 .8-5.2 4.8 1.4 7L12 17.7 5.8 21.2l1.4-7L2 9.4l7-.8z" fill="{TOK["gold"]}"/></svg>'
    h = clip(cid, z, s, e) + '<div class="panel center">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    hide = ' style="opacity:0"' if at - s > 0.6 else ''
    h += f'<div class="num tone-blue"{hide}><span id="{cid}-n">0</span><span class="suffix">{esc(c.get("suffix", ""))}</span></div><div class="label">{rich(c["label"])}</div>'
    h += '<div class="stars">' + ''.join(f'<span id="{cid}-s{i}" class="star" style="opacity:0">{star}</span>' for i in range(5)) + f'<span class="note">{esc(c.get("note", LAB["note"]))}</span></div>'
    if c.get('img'): h += f'<div class="shotwrap small"><img src="assets/site/{c["img"]}.png" alt=""></div>'
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    js.append(f'{{const o={{v:0}};const el=document.getElementById("{cid}-n");tl.to(o,{{v:{c["to"]},duration:{dur},ease:"power2.out",onUpdate:()=>{{el.textContent=fmt(o.v,0);}}}},{at:.3f});}}')
    if hide: js.append(f'tl.fromTo("#{cid} .num",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.4)",immediateRender:false}},{at:.3f});')
    st = T(c['stars_at']) if c.get('stars_at') else at + dur
    for i in range(5): js.append(f'tl.fromTo("#{cid}-s{i}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"back.out(2)",immediateRender:false}},{st + i * .09:.3f});')
    sfx(at, 'ticks'); sfx(st, 'ding')
def card_beforeafter(b, z, s, e):
    cid = nid('card'); c = b['card']; a1 = T(c['before']['at']); a2 = T(c['after']['at'])
    def side(k, d, tag, tone):
        inner = f'<img src="assets/site/{d["img"]}.png" alt="">' if d.get('img') else f'<div class="batext">{rich(d["text"])}</div>'
        return f'<div id="{cid}-{k}" class="ba tone-{tone}" style="opacity:0"><span class="batag">{esc(tag)}</span>{inner}</div>'
    h = clip(cid, z, s, e) + '<div class="panel">'
    if c.get('kicker'): h += f'<div class="kicker">{esc(c["kicker"])}</div>'
    h += side('b', c['before'], c.get('before_tag', LAB['before']), 'red') + f'<div id="{cid}-ar" class="baarrow" style="opacity:0"><svg viewBox="0 0 48 48" width="56" height="56"><path d="M24 6v30M10 24l14 14 14-14" fill="none" stroke="{TOK["accent"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>' + side('a', c['after'], c.get('after_tag', LAB['after']), 'green')
    h += '</div></div>'; cards_html.append(h); enter(f'#{cid} .panel', s)
    js.append(f'tl.fromTo("#{cid}-b",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:.45,ease:"power3.out",immediateRender:false}},{a1:.3f});tl.fromTo("#{cid}-ar",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:.3,ease:"back.out(2)",immediateRender:false}},{a2 - .2:.3f});tl.fromTo("#{cid}-a",{{x:80,opacity:0}},{{x:0,opacity:1,duration:.45,ease:"power3.out",immediateRender:false}},{a2:.3f});')
    sfx(a1, 'whip'); sfx(a2, 'shimmer')
ARCH = {'title': card_title, 'countup': card_countup, 'stamp': card_stamp, 'list': card_list, 'takeover': card_takeover, 'broll': card_broll, 'chips': card_chips, 'cta': card_cta, 'quote': card_quote, 'proof': card_proof, 'beforeafter': card_beforeafter}
# ── beats: framing modes, shapes, cards, punches ───────────────────────────
beats = SB['beats']
for i, b in enumerate(beats):
    b['_s'] = T(b['start']); b['_e'] = T(beats[i + 1]['start']) if i + 1 < len(beats) else D
    if b.get('end'): b['_e'] = min(b['_e'], T(b['end']))
first_mode = beats[0]['mode']; band0 = BAND_Y.get(first_mode, SPLIT_Y); cap0 = CAP_Y[first_mode]
R = min(BW, BH) // 2
CLIP = {'round': f'inset(0px round {int(BW*0.048)}px)', 'pill': f'inset(0px round {int(BW*0.2)}px)', 'circle': f'circle({R - 4}px at {BW//2}px {BH//2}px)'}
def shape_for(mode, k): return 'circle' if mode == 'solo' else ('round' if k % 2 == 0 else 'pill')
shape0 = shape_for(first_mode, 0) if first_mode in ('split', 'solo') else 'round'; curshape = shape0; splitk = 0; prev = first_mode
def vis_for(mode): return {'band': 1 if mode in ('split', 'solo') else 0, 'vert': 1 if mode == 'fullhim' or (mode == 'full' and CUTOUT) else 0, 'navy': 1 if mode == 'full' and not CUTOUT else 0, 'vig': 1 if mode == 'fullhim' and not CUTOUT else 0}
curvis = vis_for(first_mode); vis0 = dict(curvis)
for b in beats:
    mode = b['mode']; s = b['_s']; e = b['_e']
    if mode != prev:
        hard = mode in ('fullhim', 'full') or prev in ('fullhim', 'full')
        by = BAND_Y.get(mode, BAND_Y.get(prev, SPLIT_Y)) - band0; cy = CAP_Y[mode] - cap0
        if hard: js.append(f'tl.set("#band-wrap",{{y:{by}}},{s:.3f});tl.set("#captions",{{y:{cy}}},{s:.3f});')
        else: js.append(f'tl.to("#band-wrap",{{y:{by},duration:.5,ease:"power3.inOut"}},{s:.3f});tl.to("#captions",{{y:{cy},duration:.5,ease:"power3.inOut"}},{s:.3f});')
        for k, v in vis_for(mode).items():
            if v != curvis[k]: js.append(f'tl.set("#{k}-wrap",{{autoAlpha:{v}}},{s:.3f});'); curvis[k] = v
        sfx(s, 'whip' if hard else 'whoosh', .3); prev = mode
    if mode in ('split', 'solo') and SHAPES and not CUTOUT:
        if mode == 'split': splitk += 1
        shp = shape_for(mode, splitk)
        if shp != curshape:
            js.append(f'tl.set("#band-clip",{{clipPath:"{CLIP[shp]}"}},{s:.3f});tl.set("#frame-{curshape}",{{autoAlpha:0}},{s:.3f});tl.set("#frame-{shp}",{{autoAlpha:1}},{s:.3f});'); curshape = shp
    if b.get('card'):
        z = {'split': 'z-split', 'solo': 'z-solo', 'fullhim': 'z-fullhim', 'full': 'z-full'}[mode]; ARCH[b['card']['type']](b, z, s, e)
    for p in b.get('punch', []):
        t = T(p); tgt = '#vert-vid' if mode in ('fullhim', 'full') else '#band-vid'
        js.append(f'tl.fromTo("{tgt}",{{scale:1}},{{scale:1.07,duration:.16,ease:"power2.out",immediateRender:false}},{t:.3f});tl.to("{tgt}",{{scale:1,duration:.55,ease:"power2.inOut"}},{t + .16:.3f});')
    for x in b.get('sfx', []): sfx(T(x['at']), x['name'], x.get('vol'))
js = [re.sub(r'opacity:0\},\{', 'opacity:1},{', l, count=1) if ('.panel' in l and l.rstrip().endswith(',0.000);')) else l for l in js]   # frame 0: no entrance fade on the first card
# ── karaoke captions ───────────────────────────────────────────────────────
LEXR = {k: [re.compile(p, re.I) for p in LEX.get(k, [])] for k in ('red', 'green', 'blue')}
def cls(w):
    core = re.sub(r'[.,!?;:…]+$', '', w)
    for k, cl in (('red', 'hl-red'), ('green', 'hl-green'), ('blue', 'hl-blue')):
        if any(r.fullmatch(core) for r in LEXR[k]): return cl
    return ''
chunks, cur = [], []
for w in W:
    if cur and (w['start'] - cur[-1]['end'] >= CAP['gap'] or len(cur) >= CAP['max_words'] or re.search(r'[.!?…,;:]$', cur[-1]['text'])): chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
caps = []
for i, ch in enumerate(chunks):
    s = max(0.0, ch[0]['start'] - 0.04); e = (chunks[i + 1][0]['start'] - 0.04) if i + 1 < len(chunks) else min(D, ch[-1]['end'] + 0.5)
    if e - s < 0.1: e = s + 0.1
    txt = ' '.join(f'<span class="{cls(x["text"])}">{esc(x["text"])}</span>' if cls(x['text']) else esc(x['text']) for x in ch)
    caps.append(f'<div id="cap{i}" class="clip cap" data-start="{grid(s)}" data-duration="{max(0.05, grid(e)-grid(s)):.3f}" data-track-index="{3 + i % 3}"><span class="pill">{txt}</span></div>')
# ── audio, blobs, progress ─────────────────────────────────────────────────
bv = AUD['bed_volume']
audio = [f'<audio id="voice" src="media/voice.mp3" data-start="0" data-duration="{D}" data-volume="1" data-track-index="10"></audio>']
if HAS_BED:
    audio.append(f'<audio id="bed" src="assets/music/bed.mp3" data-start="0" data-duration="{D}" data-volume="{bv}" data-track-index="11"></audio>')
    js.append(f'tl.fromTo("#bed",{{volume:{bv}}},{{volume:0,duration:1.6,immediateRender:false}},{D - 1.7:.3f});')
if CUTOUT:
    reps = max(0, int(D / 3.2) - 1)
    js.append(f'tl.fromTo("#bblob",{{scale:.96,rotation:-3}},{{scale:1.06,rotation:3,duration:1.6,yoyo:true,repeat:{2 * reps + 1},ease:"sine.inOut",immediateRender:false}},0);tl.fromTo("#vblob",{{scale:.96,rotation:2}},{{scale:1.08,rotation:-3,duration:1.6,yoyo:true,repeat:{2 * reps + 1},ease:"sine.inOut",immediateRender:false}},0);')
js.append(f'tl.fromTo("#progress",{{scaleX:0}},{{scaleX:1,duration:{D},ease:"none",immediateRender:false}},0);')
# ── HTML ───────────────────────────────────────────────────────────────────
def st(v): return '' if v else 'opacity:0;visibility:hidden;'
faces = ''.join(f'@font-face{{font-family:"{f["family"]}";src:url(assets/fonts/{f["file"]}) format("{"truetype" if f["file"].endswith(".ttf") else "woff2"}");font-weight:{f.get("weight", 400)};font-style:{f.get("style", "normal")}}}\n' for f in FONTS.get('files', []))
root = ':root{' + ''.join(f'--{k}:{v};' for k, v in TOK.items()) + f'--serif:"{SERIF}",Georgia,serif;--sans:"{SANS}",Inter,system-ui,sans-serif;--ui:"{UI}",system-ui,sans-serif;--cap-size:{CAP["size"]}px;--band-w:{BW}px;--band-h:{BH}px;--band-x:{BX}px;--zone-h:{ZONE_H}px;--solo-zone-h:{SOLO_ZONE_H}px}}\n'
CSS = faces + root + open(SK / 'theme.css').read()
if not brand.get('grid', True): CSS += '#paper{background-image:none}\n'
r, ry = R, BH // 2
frames = f'''<svg id="band-frame" viewBox="-12 -12 {BW + 24} {BH + 24}"><defs><filter id="pencil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
   <g id="frame-round" class="frame" style="opacity:{1 if shape0 == 'round' and SHAPES and not CUTOUT else 0}" filter="url(#pencil)"><rect x="6" y="6" width="{BW - 12}" height="{BH - 12}" rx="{int(BW*0.05)}" fill="none" stroke="{TOK['navy']}" stroke-width="5.5" stroke-linejoin="round"/><rect x="14" y="14" width="{BW - 28}" height="{BH - 28}" rx="{int(BW*0.044)}" fill="none" stroke="{TOK['accent']}" stroke-width="2.5" opacity=".65"/></g>
   <g id="frame-pill" class="frame" style="opacity:{1 if shape0 == 'pill' and SHAPES and not CUTOUT else 0}" filter="url(#pencil)"><rect x="6" y="6" width="{BW - 12}" height="{BH - 12}" rx="{int(BW*0.2)}" fill="none" stroke="{TOK['navy']}" stroke-width="5.5"/><rect x="14" y="14" width="{BW - 28}" height="{BH - 28}" rx="{int(BW*0.19)}" fill="none" stroke="{TOK['accent']}" stroke-width="2.5" opacity=".65"/></g>
   <g id="frame-circle" class="frame" style="opacity:{1 if shape0 == 'circle' and SHAPES and not CUTOUT else 0}" filter="url(#pencil)"><circle cx="{BW//2}" cy="{ry}" r="{r - 6}" fill="none" stroke="{TOK['navy']}" stroke-width="5.5"/><circle cx="{BW//2}" cy="{ry}" r="{r - 15}" fill="none" stroke="{TOK['accent']}" stroke-width="2.5" opacity=".65"/></g></svg>'''
page = f'''<!doctype html>
<html lang="{LANG}" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<title>{esc(brand.get("name", "ad"))} — {esc(SB.get("name", PROJ.name))}</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}
#band-wrap{{top:{band0}px}} #captions{{top:{cap0}px}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="paper"></div>
  <div id="navy-wrap" style="{st(vis0['navy'])}"></div>
  <div id="cards-behind">{''.join(behind_html)}</div>
  <div id="vert-wrap" style="{st(vis0['vert'])}">{'<div id="vblob" class="blob"></div>' if CUTOUT else ''}<video id="vert-vid" src="media/{VID_V}" data-start="0" data-duration="{D}" data-track-index="0" muted playsinline></video></div>
  <div id="band-wrap" style="{st(vis0['band'])}"><div id="band-clip" style="clip-path:{'none' if (CUTOUT or not SHAPES) else CLIP[shape0]}">{'<div id="bblob" class="blob"></div>' if CUTOUT else ''}<video id="band-vid" src="media/{VID_B}" data-start="0" data-duration="{D}" data-track-index="0" muted playsinline></video></div>
  {frames}</div>
  <div id="vig-wrap" style="{st(vis0['vig'])}"></div>
  <div id="cards">{''.join(cards_html)}</div>
  <div id="captions">{''.join(caps)}</div>
  <div id="progress"></div>
  {''.join(audio)}{''.join(sfx_html)}
</div>
<script>
const fmt=(v,d)=>{{const s=v.toFixed(d){".replace('.',',')" if LANG == 'fr' else ''};return s.replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,'{"\\u202f" if LANG == "fr" else ","}');}};
const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["main"]=tl;
</script></body></html>'''
(OUT / 'index.html').write_text(page)
json.dump({'duration': D, 'beats': [{'mode': b['mode'], 'start': b['_s'], 'end': b['_e'], 'card': b.get('card', {}).get('type')} for b in beats], 'chunks': len(chunks), 'sfx': len(sfx_html), 'missing_sfx': sorted(missing_sfx)}, open(OUT.parent / f'{OUT.name}-resolved.json', 'w'), indent=1, ensure_ascii=False)
print(f"[build] {D}s · {len(beats)} beats · {len(cards_html) + len(behind_html)} cards · {len(chunks)} caption chunks · {len(sfx_html)} SFX{' · missing sfx: ' + ', '.join(sorted(missing_sfx)) if missing_sfx else ''}{' · no music bed' if not HAS_BED else ''} → {OUT / 'index.html'}")
