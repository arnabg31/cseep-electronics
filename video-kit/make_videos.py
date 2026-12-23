#!/usr/bin/env python3
"""
কাস্টমার কেয়ার এক্সিকিউটিভ — প্রতিটি ইউনিটের মোশন (অ্যানিমেটেড) ভিডিও স্বয়ংক্রিয়ভাবে তৈরি করে।

প্রতিটি দৃশ্যে শিরোনাম, লেখা, ছবি ও তালিকা অ্যানিমেশনে পর্দায় আসে, ছবি আলতো দোলে,
আর দৃশ্য বদলের সময় লেখা মসৃণভাবে মিলিয়ে যায়। সাথে বাংলা ন্যারেশন (কণ্ঠ)।
ফাইল যায়:  cce-moduleN/videos/video_cN_K.mp4  এবং  videos.js-এ নিজে থেকে যুক্ত হয়।

ব্যবহার (video-kit ফোল্ডার থেকে):
    py make_videos.py                          # সব ভিডিও (আগে তৈরি ও অপরিবর্তিতগুলো বাদ)
    py make_videos.py --only 2                 # শুধু মডিউল ২
    py make_videos.py --file video_c2_3.mp4    # শুধু একটি ভিডিও নতুন করে
    py make_videos.py --voice female           # female / male / alternate (ডিফল্ট) / alternate-male
    py make_videos.py --preview video_c1_1.mp4 # কণ্ঠ ছাড়া ছোট প্রিভিউ ভিডিও — preview ফোল্ডারে
    py make_videos.py --force                  # সব নতুন করে

দরকার: Python 3.8+, ইন্টারনেট, Microsoft Edge বা Google Chrome।
প্রথমবার:  py -m pip install edge-tts imageio-ffmpeg pillow
"""
import os, argparse, asyncio, hashlib, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

VOICE_NAMES = {'nabanita': 'bn-BD-NabanitaNeural', 'tanishaa': 'bn-IN-TanishaaNeural',
               'bashkar': 'bn-IN-BashkarNeural', 'pradeep': 'bn-BD-PradeepNeural'}
VOICES = {'female': VOICE_NAMES['nabanita'], 'male': VOICE_NAMES['bashkar']}
PITCH = {}


def load_script_json(path):
    """এডিট করা স্ক্রিপ্ট ফাইল পড়া — লেখার ভেতরে Enter/Tab থাকলেও চলবে; ভুল হলে কোথায় ভুল তা বাংলায় দেখায়"""
    import json, re, sys
    raw = open(path, encoding='utf-8-sig').read()
    try:
        data = json.loads(raw, strict=False)
    except json.JSONDecodeError as e:
        lines = raw.splitlines()
        bad = lines[e.lineno - 1] if 0 < e.lineno <= len(lines) else ''
        lo = max(0, e.colno - 60)
        print('\n⚠️ ' + os.path.basename(str(path)) + ' ফাইলে এডিট করার সময় একটি ভুল হয়েছে।')
        print(f'   লাইন {e.lineno}, অক্ষর {e.colno} এর কাছে:')
        print('   …' + bad[lo:e.colno + 40] + '…')
        print('   সাধারণ কারণ: লেখার ভেতরে " (ডাবল কোট) চিহ্ন দেওয়া, বা লেখার শেষের " ও , মুছে যাওয়া।')
        print('   লেখার ভেতরে উদ্ধৃতি দিতে " এর বদলে ‘ ’ বা “ ” ব্যবহার করুন। ভুলটি ঠিক করে সেভ করে আবার চালান।')
        sys.exit(1)
    def clean(x):
        if isinstance(x, str): return re.sub(r'\s*[\r\n\t]+\s*', ' ', x).strip()
        if isinstance(x, list): return [clean(i) for i in x]
        if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
        return x
    return clean(data)

def load_voice_settings(here, a):
    """voice-settings.txt (Notepad-এ বদলানো যায়) + --female/--male দিয়ে কণ্ঠ ঠিক করা"""
    cfg = {}
    p = here / 'voice-settings.txt' if hasattr(here, 'joinpath') else None
    if p is None:
        import pathlib; p = pathlib.Path(here) / 'voice-settings.txt'
    if p.exists():
        for line in p.read_text(encoding='utf-8').splitlines():
            line = line.split('#', 1)[0].strip()
            if '=' in line:
                k, v = line.split('=', 1); cfg[k.strip().lower()] = v.strip()
    fem = (getattr(a, 'female', '') or cfg.get('female') or 'nabanita').lower()
    mal = (getattr(a, 'male', '') or cfg.get('male') or 'bashkar').lower()
    VOICES['female'] = VOICE_NAMES.get(fem, fem); VOICES['male'] = VOICE_NAMES.get(mal, mal)
    PITCH[VOICES['female']] = cfg.get('female_pitch', '+0Hz') or '+0Hz'
    PITCH[VOICES['male']] = cfg.get('male_pitch', '+0Hz') or '+0Hz'
    print(f"কণ্ঠ — মহিলা: {VOICES['female']} ({PITCH[VOICES['female']]}), পুরুষ: {VOICES['male']} ({PITCH[VOICES['male']]})")

W, H = 1920, 1080
FPS = 25
BG = '0xcbd9bd'

# ---------------------------------------------------------------- সহায়ক
def find_browser():
    env = os.environ
    cands = []
    for base in (env.get('ProgramFiles(x86)'), env.get('ProgramFiles'), env.get('LOCALAPPDATA')):
        if base:
            cands += [Path(base) / 'Microsoft/Edge/Application/msedge.exe', Path(base) / 'Google/Chrome/Application/chrome.exe']
    cands += [Path('/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'),
              Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')]
    for c in cands:
        if c.exists(): return str(c)
    for name in ('msedge', 'microsoft-edge', 'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome'):
        p = shutil.which(name)
        if p: return p
    return None

def esc(s): return html.escape(str(s))
def bnd(s): return str(s).translate(str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯'))
def d1(h):
    parts = re.split(r'(<[^>]+>)', h)
    return ''.join(p if p.startswith('<') else p.replace('১', '<span class="d1">১</span>') for p in parts)

def load_js_map(path):
    if not path.exists(): return {}
    t = path.read_text(encoding='utf-8')
    m = re.search(r'=\s*(\{.*\})\s*;?\s*$', t, re.S)
    try: return json.loads(m.group(1)) if m else {}
    except Exception: return {}

def save_js_map(path, data):
    path.write_text('/* স্বয়ংক্রিয়ভাবে তৈরি — হাতে সম্পাদনা না করাই ভালো */\nwindow.MODULE_VIDEOS = '
                    + json.dumps(data, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')

MEDIA_EXT = ('.mp4', '.mov', '.webm', '.m4v', '.mkv', '.jpg', '.jpeg', '.png', '.webp')
VIDEO_EXT = ('.mp4', '.mov', '.webm', '.m4v', '.mkv')

def find_media(u, i, s, mdir):
    """এই দৃশ্যের জন্য আপনার নিজের ছবি/ভিডিও (অগ্রাধিকার: দৃশ্য-নির্দিষ্ট > json-এর media > বিষয়ের নাম)"""
    if not mdir.is_dir() or s['type'] in ('overview', 'end'): return None
    names = [f"{u['file'][:-4]}_s{i+1}"]
    if s.get('media'):
        p = mdir / s['media']
        if p.exists(): return p
    if s.get('image') and '.' not in s['image']: names.append(s['image'])
    for n in names:
        for ext in MEDIA_EXT:
            for cand in (mdir / (n + ext), mdir / (n + ext.upper())):
                if cand.exists(): return cand
    return None

def img_uri(name, imgdir):
    if not name: return ''
    p = imgdir / (name if '.' in name else name + '.svg')
    return p.resolve().as_uri() if p.exists() else ''

# ---------------------------------------------------------------- নকশা
CSS = """
@font-face{font-family:'HS';font-weight:500;src:url('%(f)s/hind-siliguri-bengali-500-normal.woff2')}
@font-face{font-family:'HS';font-weight:600;src:url('%(f)s/hind-siliguri-bengali-600-normal.woff2')}
@font-face{font-family:'HS';font-weight:700 800;src:url('%(f)s/hind-siliguri-bengali-700-normal.woff2')}
@font-face{font-family:'HSL';font-weight:500;src:url('%(f)s/hind-siliguri-latin-500-normal.woff2')}
@font-face{font-family:'HSL';font-weight:600;src:url('%(f)s/hind-siliguri-latin-600-normal.woff2')}
@font-face{font-family:'HSL';font-weight:700 800;src:url('%(f)s/hind-siliguri-latin-700-normal.woff2')}
@font-face{font-family:'NB';font-weight:800;src:url('%(f)s/noto-sans-bengali-bengali-800-normal.woff2')}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;background:transparent}
body{font-family:'HSL','HS','Nirmala UI',sans-serif;color:#1f2a1f}
.blk{width:1920px;height:1080px;overflow:hidden;display:flex;flex-direction:column;position:relative}
.blk.base{background:#cbd9bd}
.blk.layer *{visibility:hidden}
.blk.base [data-l],.blk.base [data-l] *{visibility:hidden}
.d1{font-family:'NB','HS',sans-serif;font-weight:800;font-size:1.1em;line-height:1;display:inline-block}
.top{height:118px;background:linear-gradient(120deg,#14532d,#166534 50%%,#4d7c0f);border-bottom:8px solid #ca8a04;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 70px}
.top .mod{flex:1;min-width:0;font-size:34px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top .course{font-size:26px;font-weight:600;opacity:.92;white-space:nowrap;margin-left:40px}
.main{flex:1;padding:56px 90px 40px;display:flex}
.card{flex:1;background:#edf2e4;border:3px solid #b8c9a6;border-radius:34px;box-shadow:0 14px 34px rgba(30,60,30,.14);padding:64px 80px;display:flex;flex-direction:column;justify-content:center;gap:34px;position:relative;overflow:hidden}
.card.left{border-left:22px solid #15803d}
.kicker{font-size:40px;font-weight:700;color:#a16207;align-self:flex-start}
h1{font-size:78px;line-height:1.3;font-weight:800;color:#166534}
h1.mid{font-size:62px;line-height:1.38}
h1.small{font-size:52px;line-height:1.45;color:#1f2a1f}
.sub{font-size:40px;font-weight:600;color:#5d6a5a;line-height:1.4}
.chips{display:flex;gap:20px;flex-wrap:wrap;align-self:flex-start}
.chip{font-size:34px;font-weight:700;padding:10px 30px;border-radius:999px;background:#fff;border:3px solid #b8c9a6;color:#166534}
.chip.alt{color:#a16207;border-color:#e3c77a}
ol{list-style:none;display:flex;flex-direction:column;gap:16px}
ol li{display:grid;grid-template-columns:auto 1fr auto;gap:26px;align-items:start;background:#fff;border:3px solid #d3dec6;border-radius:20px;padding:16px 26px;font-size:var(--fs,36px);font-weight:600;line-height:1.4}
ol li b{color:#15803d;font-weight:800;white-space:nowrap}
ol li i{font-style:normal;color:#a16207;font-weight:700;white-space:nowrap}
.tone-note{border-left-color:#ca8a04!important;background:#f7f1dc}
.tone-output{border-left-color:#a16207!important;background:#f3eedf}
.tone-warn{border-left-color:#dc2626!important;background:#f8e6e3}
.tone-warn .kicker{color:#b91c1c}
.end{align-items:center;text-align:center}
.end h1{font-size:110px}.end .kicker,.end .chips{align-self:center}
.split{display:flex;align-items:center;gap:56px;height:100%%}
.txt{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:30px}
.pic{flex:none;width:540px;height:540px}
.pic img,.ovpic img,.endpic img{width:100%%;height:100%%;object-fit:contain}
.split h1{font-size:68px}.split h1.mid{font-size:54px}.split h1.small{font-size:44px}
.ovpic{position:absolute;right:40px;top:30px;width:150px;height:150px}
.endpic{width:300px;height:300px}
.mframe{flex:none;width:470px;height:352px;background:#fff;border-radius:26px;padding:12px;box-shadow:0 14px 30px rgba(30,60,30,.22)}
.mframe .hole{width:100%%;height:100%%;background:#ff00ff}
.teach .mframe{width:440px;height:330px}
.teach .main{padding-right:620px}
.teach .foot{padding-right:640px}
.teach .card{padding:54px 64px}
.teach .split{gap:40px}
.teach .pic{width:380px;height:380px}
.teach h1{font-size:64px}.teach h1.mid{font-size:52px}.teach h1.small{font-size:42px}
.teach .split h1{font-size:56px}.teach .split h1.mid{font-size:46px}.teach .split h1.small{font-size:38px}
.teach .kicker{font-size:36px}.teach .sub{font-size:34px}
.teach .chip{font-size:30px;padding:8px 24px}
.teach .end h1{font-size:96px}
.foot{height:64px;display:flex;align-items:center;justify-content:space-between;padding:0 90px 18px;font-size:26px;font-weight:600;color:#3f5a3a}
.dots{display:flex;gap:10px}.dots span{width:16px;height:16px;border-radius:50%%;background:#9fb38c}.dots span.on{background:#15803d;width:44px;border-radius:9px}
"""

def frame(u, s, idx, total, imgdir, teach=False, media=False):
    """একটি দৃশ্যের মার্কআপ ও অ্যানিমেশনের স্তরগুলোর (layer) তালিকা"""
    t = s['type']; bm = bnd(u['module'])
    src = img_uri(s.get('image'), imgdir)
    L = []
    def lay(name, inner, tag='div', cls='', extra=''):
        L.append(name); return f'<{tag} class="{cls}" data-l="{name}"{extra}>{inner}</{tag}>'
    def chips_html():
        if not s.get('chips'): return ''
        return lay('chips', ''.join(f'<span class="chip{" alt" if i else ""}">{esc(c)}</span>' for i, c in enumerate(s['chips'])), cls='chips')
    def split(inner):
        if media:
            pic = lay('mframe', '<div class="hole"></div>', cls='mframe')
            return '<div class="split"><div class="txt">' + inner + '</div>' + pic + '</div>'
        if not src: return inner
        pic = lay('pic', '<img src="' + src + '">', cls='pic')
        return '<div class="split"><div class="txt">' + inner + '</div>' + pic + '</div>'
    if t in ('title', 'lo', 'session', 'note'):
        icon = {'lo': '🎯 ', 'note': {'note': '📝 ', 'activity': '🧩 ', 'output': '✅ ', 'warn': '⚠️ '}.get(s.get('tone'), '📝 ')}.get(t, '')
        hl = len(s.get('heading', ''))
        hcls = {'title': '', 'lo': 'mid'}.get(t) if t in ('title', 'lo') else ('' if hl < 60 else 'mid' if hl < 130 else 'small')
        if t == 'note': hcls = 'mid' if hl < 120 else 'small'
        inner = lay('kicker', esc(icon) + esc(s['kicker']), cls='kicker') + lay('heading', esc(s['heading']), tag='h1', cls=hcls)
        if s.get('sub'): inner += lay('sub', esc(s['sub']), cls='sub')
        inner += chips_html()
        tone = f' tone-{s.get("tone", "note")}' if t == 'note' else ''
        body = f'<div class="card left{tone}">{split(inner)}</div>'
    elif t == 'overview':
        n = len(s['items']); fs = (38 if n <= 4 else 33 if n <= 6 else 29) - (5 if teach else 0)
        rows = ''.join(lay(f'row{i}', f'<b>{esc(a)}</b><span>{esc(b)}</span><i>{esc(c)}</i>', tag='li') for i, (a, b, c) in enumerate(s['items']))
        op = lay('ovpic', f'<img src="{src}">', cls='ovpic') if src else ''
        kst = ' style="min-height:90px;display:flex;align-items:center"'
        kk = lay('kicker', esc(s['kicker']), cls='kicker', extra=kst)
        body = f'<div class="card" style="--fs:{fs}px;justify-content:flex-start;gap:26px;padding:50px 64px">{op}{kk}<ol>{rows}</ol></div>'
    else:
        ep = lay('endpic', f'<img src="{src}">', cls='endpic') if src else ''
        body = (f'<div class="card end">{ep}{lay("kicker", esc(s["kicker"]), cls="kicker")}{lay("heading", esc(s["heading"]), tag="h1")}'
                f'{lay("sub", esc(s.get("sub", "")), cls="sub")}</div>')
    dots = ''.join(f'<span class="{"on" if i == idx else ""}"></span>' for i in range(total))
    markup = (f'<div class="top"><span class="mod">মডিউল {bm}: {esc(u["module_title"])}</span><span class="course">কাস্টমার কেয়ার এক্সিকিউটিভ · ELE/Q4603</span></div>'
              f'<div class="main">{body}</div><div class="foot"><span>{esc(u["title"])}</span><span class="dots">{dots}</span></div>')
    return d1(markup), L, ('teach' if teach else '')

def tall_page(markup, layers, fontdir, extra_cls=''):
    rules = ''.join(f'.blk.L{i} [data-l="{n}"],.blk.L{i} [data-l="{n}"] *{{visibility:visible}}' for i, n in enumerate(layers))
    blocks = f'<div class="blk base {extra_cls}">{markup}</div>' + ''.join(f'<div class="blk layer L{i} {extra_cls}">{markup}</div>' for i in range(len(layers)))
    return f'<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8"><style>{CSS % {"f": fontdir}}{rules}</style></head><body>{blocks}</body></html>'

def screenshot(browser, html_path, png_path, profile, height):
    cmd = [browser, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
           '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync',
           '--disable-features=Translate,OptimizationHints,MediaRouter', f'--user-data-dir={profile}',
           '--force-device-scale-factor=1', f'--window-size={W},{height}', '--default-background-color=00000000',
           '--virtual-time-budget=4000', '--allow-file-access-from-files', f'--screenshot={png_path}', Path(html_path).resolve().as_uri()]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    if not Path(png_path).exists() or Path(png_path).stat().st_size == 0:
        raise RuntimeError('দৃশ্যের ছবি তৈরি হয়নি (ব্রাউজার সমস্যা)')

def screenshot_sized(browser, html_path, png_path, profile, width, height):
    cmd = [browser, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
           '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync',
           f'--user-data-dir={profile}', '--force-device-scale-factor=1', f'--window-size={width},{height}',
           '--default-background-color=00000000', '--virtual-time-budget=3000', f'--screenshot={png_path}', Path(html_path).resolve().as_uri()]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    if not Path(png_path).exists(): raise RuntimeError('শিক্ষক-চরিত্রের ছবি তৈরি হয়নি (ব্রাউজার সমস্যা)')

def split_layers(png, layers, work, prefix):
    """লম্বা স্ক্রিনশট থেকে base ও প্রতিটি স্তর আলাদা করা (স্বচ্ছ অংশ কেটে ছোট করা)"""
    from PIL import Image
    im = Image.open(png).convert('RGBA')
    base = im.crop((0, 0, W, H)).convert('RGB'); bp = work / f'{prefix}_base.png'; base.save(bp)
    out = []
    for i, n in enumerate(layers):
        blk = im.crop((0, H * (i + 1), W, H * (i + 2)))
        box = blk.getchannel('A').getbbox()
        if not box: continue
        x0, y0, x1, y1 = max(0, box[0] - 4), max(0, box[1] - 4), min(W, box[2] + 4), min(H, box[3] + 4)
        crop = blk.crop((x0, y0, x1, y1))
        hole = None
        if n == 'mframe':
            r, g, b, al = crop.split()
            from PIL import ImageChops
            mask = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v > 230 else 0), b.point(lambda v: 255 if v > 230 else 0)), g.point(lambda v: 255 if v < 30 else 0))
            hb = mask.getbbox()
            if hb: hole = (x0 + hb[0] - 1, y0 + hb[1] - 1, hb[2] - hb[0] + 2, hb[3] - hb[1] + 2)
        lp = work / f'{prefix}_{n}.png'; crop.save(lp)
        out.append((n, lp, x0, y0, hole))
    return bp, out

def anim(name, x0, y0, stype, rowcount):
    """প্রতিটি স্তরের শুরু-সময় ও গতিপথ (ffmpeg এক্সপ্রেশন)"""
    def P(T, d): return f'pow(1-clip((t-{T})/{d},0,1),3)'
    if name == 'kicker':  T, d = (0.6, 0.5) if stype == 'end' else (0.15, 0.5); return T, d, f'{x0}-90*{P(T,d)}', f'{y0}'
    if name == 'heading': T, d = (0.9, 0.6) if stype == 'end' else (0.45, 0.65); return T, d, f'{x0}', f'{y0}+60*{P(T,d)}'
    if name == 'sub':     T, d = (1.3, 0.5) if stype == 'end' else (0.9, 0.5); return T, d, f'{x0}', f'{y0}+40*{P(T,d)}'
    if name == 'chips':   T, d = 1.2, 0.5; return T, d, f'{x0}', f'{y0}+50*{P(T,d)}'
    if name == 'pic':     T, d = 0.3, 0.9; return T, d, f'{x0}', f'{y0}+90*{P(T,d)}+10*sin(2*PI*(t-{T})/3.4)'
    if name == 'mframe':  T, d = 0.3, 0.8; return T, d, f'{x0}', f'{y0}+70*{P(T,d)}'
    if name == 'ovpic':   T, d = 0.2, 0.6; return T, d, f'{x0}', f'{y0}+40*{P(T,d)}+5*sin(2*PI*(t-{T})/3)'
    if name == 'endpic':  T, d = 0.1, 0.8; return T, d, f'{x0}', f'{y0}-150*{P(T,d)}+6*sin(2*PI*(t-{T})/2.6)'
    if name.startswith('row'):
        i = int(name[3:]); T, d = 0.5 + 0.28 * i, 0.5; return T, d, f'{x0}+160*{P(T,d)}', f'{y0}'
    return 0.2, 0.5, f'{x0}', f'{y0}'

def media_duration(ff, path):
    r = subprocess.run([ff, '-i', str(path)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    m = re.search(r'Duration:\s*(\d+):(\d+):([\d.]+)', r.stderr.decode('utf-8', 'replace'))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 4.0

def run_ff(ff, args):
    r = subprocess.run([ff, '-y', '-loglevel', 'error'] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError('ffmpeg ত্রুটি: ' + r.stderr.decode('utf-8', 'replace')[-500:])

# ---------------------------------------------------------------- শিক্ষক-চরিত্র
TX, TY = 1340, 262          # পর্দায় শিক্ষকের অবস্থান

def prepare_teachers(browser, profile, work):
    """দুই চরিত্রের সব ফ্রেম (৩ ভঙ্গি × ৩ মুখ × ২ চোখ) একবার PNG করে রাখা"""
    import teacher_art as T
    from PIL import Image
    frames = {}
    for kind in ('female', 'male'):
        hp = work / f'teacher_{kind}.html'; hp.write_text(T.sheet_html(kind), encoding='utf-8')
        png = work / f'teacher_{kind}_sheet.png'
        rows = (len(T.STATES) + 5) // 6
        cmd_h = T.VH * rows
        screenshot_sized(browser, hp, png, profile, T.VW * 6, cmd_h)
        im = Image.open(png).convert('RGBA')
        for i, st in enumerate(T.STATES):
            x, y = (i % 6) * T.VW, (i // 6) * T.VH
            fp = work / f'teacher_{kind}_{st[0]}_{st[1]}_{st[2]}.png'
            im.crop((x, y, x + T.VW, y + T.VH)).save(fp)
            frames[(kind,) + st] = fp
    return frames

def audio_levels(ff, mp3, n_frames):
    """কণ্ঠের জোর (প্রতি ভিডিও-ফ্রেমে) — মুখ নড়ানোর জন্য"""
    from array import array
    import math
    rate = 16000; win = rate // FPS
    r = subprocess.run([ff, '-v', 'error', '-i', str(mp3), '-f', 's16le', '-ac', '1', '-ar', str(rate), '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    a = array('h'); a.frombytes(r.stdout[:len(r.stdout) // 2 * 2])
    if sys.byteorder == 'big': a.byteswap()
    lv = []
    for i in range(n_frames):
        seg = a[i * win:(i + 1) * win]
        lv.append(math.sqrt(sum(v * v for v in seg) / len(seg)) if len(seg) else 0.0)
    loud = sorted(v for v in lv if v > 200)
    ref = loud[int(len(loud) * 0.85)] if loud else 1.0
    return [v / ref for v in lv]

def fake_levels(n_frames, speak_frames, seed):
    import random
    rnd = random.Random(seed); out = []
    for i in range(n_frames):
        out.append(0.0 if i >= speak_frames or (i // 9) % 4 == 3 else rnd.choice([0.2, 0.6, 0.9, 1.1, 0.4]))
    return out

def mouth_states(levels):
    st = [0 if v < 0.18 else 1 if v < 0.55 else 2 for v in levels]
    for i in range(1, len(st) - 1):            # এক ফ্রেমের ঝাঁকুনি বাদ
        if st[i - 1] == st[i + 1] != st[i]: st[i] = st[i - 1]
    return st

def teacher_track(frames, kind, pose, levels, seed, work, name):
    """প্রতি ফ্রেমে কোন ছবি — ffmpeg concat তালিকা"""
    n = len(levels); mouths = mouth_states(levels)
    blink = [0] * n; t = 1.2 + (seed % 7) * 0.3
    while t < n / FPS:
        f0 = int(t * FPS)
        for k in range(f0, min(n, f0 + 3)): blink[k] = 1
        t += 3.0 + ((seed * 13 + int(t * 10)) % 17) / 10.0
    seq = [frames[(kind, pose, mouths[i], blink[i])] for i in range(n)]
    lines, i = [], 0
    while i < n:
        j = i
        while j + 1 < n and seq[j + 1] == seq[i]: j += 1
        lines.append(f"file '{seq[i].as_posix()}'\nduration {(j - i + 1) / FPS:.4f}\n"); i = j + 1
    lines.append(f"file '{seq[-1].as_posix()}'\n")
    lp = work / f'{name}_teacher.txt'; lp.write_text(''.join(lines), encoding='utf-8')
    return lp

def render_clip(ff, base, layers, stype, audio, dur, out, teacher_list=None, t_off=0.0, media=None):
    """base + স্তরগুলো অ্যানিমেশনসহ জুড়ে একটি দৃশ্যের ভিডিও"""
    args = ['-loop', '1', '-framerate', str(FPS), '-i', str(base)]
    for n, lp, x, y, *_ in layers: args += ['-loop', '1', '-framerate', str(FPS), '-i', str(lp)]
    if audio: args += ['-i', str(audio)]
    else: args += ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono']
    ai = len(layers) + 1
    if teacher_list: args += ['-f', 'concat', '-safe', '0', '-i', str(teacher_list)]
    media_idx = None; is_video = False
    if media:
        is_video = media.suffix.lower() in VIDEO_EXT
        media_idx = ai + (2 if teacher_list else 1)
        args += (['-stream_loop', '-1', '-i', str(media)] if is_video else ['-loop', '1', '-framerate', str(FPS), '-i', str(media)])
    out_t = max(0.5, dur - 0.45)
    g = []; prev = '0:v'
    rows = sum(1 for n, *_ in layers if n.startswith('row'))
    for i, (n, lp, x, y, hole) in enumerate(layers, 1):
        T, d, xe, ye = anim(n, x, y, stype, rows)
        g.append(f'[{i}:v]format=rgba,fade=t=in:st={T}:d={d}:alpha=1,fade=t=out:st={out_t:.2f}:d=0.4:alpha=1[l{i}]')
        g.append(f"[{prev}][l{i}]overlay=x='{xe}':y='{ye}':eval=frame[v{i}]")
        prev = f'v{i}'
        if n == 'mframe' and hole and media_idx is not None:
            hx, hy, hw, hh = hole; hw += hw % 2; hh += hh % 2
            _, _, mxe, mye = anim('mframe', hx, hy, stype, rows)
            if is_video:
                src = f'[{media_idx}:v]fps={FPS},scale={hw}:{hh}:force_original_aspect_ratio=increase,crop={hw}:{hh},setsar=1'
            else:   # স্থির ছবি: ধীরে সরে যাওয়া (Ken Burns)
                ow, oh = int(hw * 1.18) // 2 * 2, int(hh * 1.18) // 2 * 2
                src = (f"[{media_idx}:v]scale={ow}:{oh}:force_original_aspect_ratio=increase,crop={ow}:{oh},setsar=1,"
                       f"crop={hw}:{hh}:x='(iw-ow)*min(t/{dur:.2f},1)':y='(ih-oh)*(0.5+0.4*sin(t/{dur:.2f}*PI-PI/2))'")
            g.append(f'{src},format=rgba,fade=t=in:st={T}:d={d}:alpha=1,fade=t=out:st={out_t:.2f}:d=0.4:alpha=1[med]')
            g.append(f"[{prev}][med]overlay=x='{mxe}':y='{mye}':eval=frame[vm]")
            prev = 'vm'
    if teacher_list:
        g.append(f'[{ai+1}:v]fps={FPS},format=rgba[tch]')
        g.append(f"[{prev}][tch]overlay=x={TX}:y='{TY}+3*sin(2*PI*(t+{t_off:.2f})/3.2)':eval=frame[vt]")
        prev = 'vt'
    g.append(f'[{prev}]format=yuv420p[v]')
    g.append(f'[{ai}:a]apad,aresample=44100[a]')
    args += ['-filter_complex', ';'.join(g), '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}', '-r', str(FPS),
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '128k', '-ac', '1', str(out)]
    run_ff(ff, args)

def concat(ff, clips, out, work):
    lst = work / 'list.txt'
    lst.write_text(''.join(f"file '{c.as_posix()}'\n" for c in clips), encoding='utf-8')
    run_ff(ff, ['-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', '-movflags', '+faststart', str(out)])

# ---------------------------------------------------------------- মূল কাজ
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', default='alternate', help='female / male / alternate / alternate-male')
    ap.add_argument('--rate', default='-5%', help='পড়ার গতি, যেমন -10%% বা +0%%')
    ap.add_argument('--only', type=int, default=0, help='শুধু এই মডিউল নম্বর')
    ap.add_argument('--file', default='', help='শুধু এই ভিডিওগুলো (কমা দিয়ে একাধিক)')
    ap.add_argument('--preview', default='', help='কণ্ঠ ছাড়া ছোট প্রিভিউ ভিডিও')
    ap.add_argument('--force', action='store_true', help='সব নতুন করে')
    ap.add_argument('--no-teacher', action='store_true', help='শিক্ষক-চরিত্র ছাড়া ভিডিও')
    ap.add_argument('--female', default='', help='মহিলা কণ্ঠ: nabanita (ডিফল্ট) বা tanishaa')
    ap.add_argument('--male', default='', help='পুরুষ কণ্ঠ: bashkar (ডিফল্ট) বা pradeep')
    a = ap.parse_args()

    here = Path(__file__).resolve().parent
    load_voice_settings(here, a)
    root = here.parent
    if not (root / 'cce-module1').is_dir() or not (root / 'assets' / 'fonts').is_dir():
        print('⚠️ video-kit ফোল্ডারটি প্রজেক্ট ফোল্ডারের (যেখানে index.html ও cce-module1 আছে) ভেতরে রাখুন।'); sys.exit(1)
    browser = find_browser()
    if not browser:
        print('⚠️ Microsoft Edge বা Google Chrome পাওয়া যায়নি। যেকোনো একটি ইনস্টল করে আবার চালান।'); sys.exit(1)
    try:
        import PIL  # noqa
    except ImportError:
        print('pillow ইনস্টল নেই। চালান:  py -m pip install pillow'); sys.exit(1)
    try:
        import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        ff = shutil.which('ffmpeg')
    if not ff:
        print('ffmpeg পাওয়া যায়নি। চালান:  py -m pip install imageio-ffmpeg'); sys.exit(1)
    fontdir = (root / 'assets' / 'fonts').resolve().as_uri()
    imgdir = here / 'illustrations'

    units = load_script_json(str(here / 'video_scripts.json'))
    if a.only: units = [u for u in units if u['module'] == a.only]
    sel = a.file or a.preview
    if sel:
        want = {x.strip().replace('\\', '/').split('/')[-1] for x in sel.split(',') if x.strip()}
        units = [u for u in units if u['file'] in want]
        if not units: print('⚠️ এই নামে কোনো ভিডিও video_scripts.json-এ পাওয়া যায়নি:', sel); sys.exit(1)
        a.force = True

    tmp = Path(tempfile.mkdtemp(prefix='cce_video_'))
    profile = tmp / 'browser-profile'
    print('ব্রাউজার:', browser)

    teach = not a.no_teacher
    sys.path.insert(0, str(here))
    tframes = prepare_teachers(browser, profile, tmp) if teach else {}

    def pose_for(s, i):
        if s['type'] in ('title', 'end'): return 'wave'
        if s['type'] == 'overview': return 'rest'
        return 'point' if i % 2 == 0 else 'rest'

    mdir = here / 'media'

    def build_scene(u, i, s, work):
        med = find_media(u, i, s, mdir)
        markup, layers, xc = frame(u, s, i, len(u['slides']), imgdir, teach, bool(med))
        hp = work / f's{i}.html'; hp.write_text(tall_page(markup, layers, fontdir, xc), encoding='utf-8')
        png = work / f's{i}_tall.png'; screenshot(browser, hp, png, profile, H * (len(layers) + 1))
        base, lays = split_layers(png, layers, work, f's{i}')
        return base, lays, med

    def min_dur(s):
        return 3.2 + 0.28 * len(s.get('items', []))

    try:
        # ---- প্রিভিউ: কণ্ঠ ছাড়া, প্রতিটি দৃশ্য অল্প সময়ের
        if a.preview:
            outdir = here / 'preview'; outdir.mkdir(exist_ok=True)
            for u in units:
                work = tmp / u['file'][:-4]; work.mkdir(exist_ok=True); clips = []; t_acc = 0.0
                for i, s in enumerate(u['slides']):
                    base, layers, med = build_scene(u, i, s, work)
                    dur = min_dur(s) + 0.8; tl = None
                    if teach:
                        nf = int(dur * FPS) + 2
                        tl = teacher_track(tframes, 'female' if u['index'] % 2 == 0 else 'male', pose_for(s, i), fake_levels(nf, int((dur - 1.0) * FPS), i), i, work, f's{i}')
                    c = work / f'c{i}.mp4'; render_clip(ff, base, layers, s['type'], None, dur, c, tl, t_acc, med); clips.append(c); t_acc += dur
                    print(f'  দৃশ্য {i+1}/{len(u["slides"])} ✔', flush=True)
                out = outdir / f'{u["file"][:-4]}_preview.mp4'; concat(ff, clips, out, work)
                print('✔ প্রিভিউ:', out)
            return

        try:
            import edge_tts
        except ImportError:
            print('edge-tts ইনস্টল নেই। চালান:  py -m pip install edge-tts imageio-ffmpeg pillow'); sys.exit(1)

        rec_path = here / 'videos-made.json'
        try: rec = json.loads(rec_path.read_text(encoding='utf-8'))
        except Exception: rec = {}

        def voice_for(u):
            if a.voice in ('alternate', 'alternate-male'):
                first, second = ('female', 'male') if a.voice == 'alternate' else ('male', 'female')
                return VOICES[first if u['index'] % 2 == 0 else second]
            return VOICES.get(a.voice, a.voice)

        async def tts(text, voice, path):
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(text, voice, rate=a.rate, pitch=PITCH.get(voice, '+0Hz')).save(str(path)); return
                except Exception:
                    if attempt == 2: raise
                    await asyncio.sleep(3)

        async def run():
            done = skip = fail = 0
            for n, u in enumerate(units, 1):
                vdir = root / u['folder'] / 'videos'; vdir.mkdir(exist_ok=True)
                out = vdir / u['file']
                voice = voice_for(u)
                meds = [find_media(u, i, sl, mdir) for i, sl in enumerate(u['slides'])]
                msig = '|'.join(f'{m.name}:{m.stat().st_size}:{int(m.stat().st_mtime)}' for m in meds if m)
                stamp = ('teacher3|' if teach else 'motion2|') + voice + '|' + hashlib.md5((json.dumps(u['slides'], ensure_ascii=False) + a.rate + PITCH.get(voice, '') + msig).encode('utf-8')).hexdigest()[:12]
                key = u['folder'] + '/' + u['file']
                tag = f"[{n}/{len(units)}] {key} ({'মহিলা' if voice == VOICES['female'] else 'পুরুষ' if voice == VOICES['male'] else voice}, {len(u['slides'])}টি দৃশ্য)"
                if out.exists() and out.stat().st_size > 0 and not a.force and rec.get(key) == stamp:
                    print(tag, '— আগে থেকেই আছে, বাদ দেওয়া হলো'); skip += 1
                else:
                    print(tag, '... তৈরি হচ্ছে', flush=True)
                    try:
                        work = tmp / u['file'][:-4]; work.mkdir(exist_ok=True); clips = []; t_acc = 0.0
                        kind = 'female' if voice == VOICES['female'] else 'male'
                        for i, s in enumerate(u['slides']):
                            base, layers, med = build_scene(u, i, s, work)
                            mp3 = work / f's{i}.mp3'; await tts(s['narration'], voice, mp3)
                            dur = max(media_duration(ff, mp3) + 0.9, min_dur(s)); tl = None
                            if teach:
                                nf = int(dur * FPS) + 2
                                tl = teacher_track(tframes, kind, pose_for(s, i), audio_levels(ff, mp3, nf), i, work, f's{i}')
                            c = work / f'c{i}.mp4'; render_clip(ff, base, layers, s['type'], mp3, dur, c, tl, t_acc, med); clips.append(c); t_acc += dur
                            print(f'    দৃশ্য {i+1}/{len(u["slides"])} ✔', flush=True)
                        part = work / 'out.mp4'; concat(ff, clips, part, work)
                        shutil.move(str(part), str(out)); shutil.rmtree(work, ignore_errors=True)
                        rec[key] = stamp; rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=0), encoding='utf-8')
                        print('   ✔ সম্পন্ন'); done += 1
                    except Exception as e:
                        print('   ✘ ব্যর্থ:', e); fail += 1
                        continue
                js = root / u['folder'] / 'videos.js'
                data = load_js_map(js); cur = data.get(u['key'])
                if cur and cur.get('type') == 'link':
                    print('   ℹ️ এই ইউনিটে আগে থেকে আপনার নিজের ভিডিও লিংক আছে, সেটাই রাখা হলো। নতুন ভিডিওটি videos ফোল্ডারে আছে।')
                elif not cur or cur.get('name') != u['file']:
                    data[u['key']] = {'type': 'file', 'name': u['file']}; save_js_map(js, data)
            print(f'\nশেষ! তৈরি: {done}, আগে থেকে ছিল: {skip}, ব্যর্থ: {fail}')
            if fail: print('ব্যর্থগুলোর জন্য একই কমান্ড আবার চালান — শুধু বাকিগুলো তৈরি হবে।')

        asyncio.run(run())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
