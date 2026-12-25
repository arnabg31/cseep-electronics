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
STUDENT = {}   # শিক্ষার্থীর কণ্ঠ: kind -> (voice, pitch)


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
        for line in p.read_text(encoding='utf-8-sig').splitlines():
            line = line.split('#', 1)[0].strip()
            if '=' in line:
                k, v = line.split('=', 1); cfg[k.strip().lower()] = v.strip()
    fem = (getattr(a, 'female', '') or cfg.get('female') or 'nabanita').lower()
    mal = (getattr(a, 'male', '') or cfg.get('male') or 'bashkar').lower()
    VOICES['female'] = VOICE_NAMES.get(fem, fem); VOICES['male'] = VOICE_NAMES.get(mal, mal)
    PITCH[VOICES['female']] = cfg.get('female_pitch', '+0Hz') or '+0Hz'
    PITCH[VOICES['male']] = cfg.get('male_pitch', '+0Hz') or '+0Hz'
    print(f"কণ্ঠ — মহিলা: {VOICES['female']} ({PITCH[VOICES['female']]}), পুরুষ: {VOICES['male']} ({PITCH[VOICES['male']]})")
    sf = (cfg.get('student_female') or 'nabanita').lower(); sm = (cfg.get('student_male') or 'pradeep').lower()
    STUDENT['female'] = (VOICE_NAMES.get(sf, sf), cfg.get('student_female_pitch') or '+18Hz')
    STUDENT['male'] = (VOICE_NAMES.get(sm, sm), cfg.get('student_male_pitch') or '+10Hz')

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

CHUNKS = []   # শেষ দৃশ্যের বাক্যাংশগুলো
KSPEC = {}    # কার্টুন-অংশের অ্যানিমেশন
KS_OF = {}    # দৃশ্য-নম্বর → অ্যানিমেশন

def chunk_sub(text):
    """সাবটাইটেলের জন্য ২ লাইনের মতো অংশ"""
    words = text.split(); out = []; cur = []
    for w in words:
        cur.append(w); ln = len(' '.join(cur))
        if (re.search(r'[।?!]$', w) and ln >= 30) or (re.search(r'[,;:—]$', w) and ln >= 55) or ln >= 82:
            out.append(' '.join(cur)); cur = []
    if cur:
        if out and len(' '.join(cur)) < 16: out[-1] += ' ' + ' '.join(cur)
        else: out.append(' '.join(cur))
    return out
DECO = {}
ANIM = True
CARTOON = True   # বিষয়ের কার্টুন অ্যানিমেশন
SHOW_STUDENT = False   # শিক্ষার্থী-চরিত্র পর্দায় দেখানো
DIALOGUE = False       # শিক্ষার্থীর প্রশ্ন (কথোপকথন)
STYLE = 'real'   # 'real' = আধা-রিয়েলিস্টিক, 'cartoon' = আগের কার্টুন
def art_module():
    import importlib
    return importlib.import_module('people_art' if STYLE == 'real' else 'teacher_art')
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
    if not mdir.is_dir() or s['type'] in ('overview', 'end', 'title', 'ask'): return None
    names = [f"{u['file'][:-4]}_s{i+1}"]
    if s.get('media'):
        p = mdir / s['media']
        if p.exists(): return p
    if s.get('image') and '.' not in s['image']: names.append(s['image'])
    for n in names:
        for ext in MEDIA_EXT:
            for cand in (mdir / (n + ext), mdir / (n + ext.upper())):
                if cand.exists(): return cand
    tag = s.get('image')
    if tag and '.' not in tag:
        vs = sorted(p for p in mdir.iterdir() if p.stem.startswith(tag + '_') and p.suffix.lower() in MEDIA_EXT)
        if vs:
            vids = [p for p in vs if p.suffix.lower() in VIDEO_EXT]; phs = [p for p in vs if p not in vids]
            pool = vids if (vids and (i % 2 == 0 or not phs)) else phs
            return pool[(u['module'] * 131 + u['index'] * 17 + i * 7) % len(pool)]
    return None

def assign_cartoons(scenes):
    """প্রতিটি দৃশ্যের লেখা ও সেশনের শিরোনাম পড়ে কার্টুন ঠিক করা ("cartoon" লেখা থাকলে সেটিই)"""
    import topic_cartoons as K
    prev = prev2 = None; ctx = ''
    for s in scenes:
        if s['type'] == 'session' and s.get('heading') != s.get('narration'): ctx = s.get('heading', '')
        if s['type'] not in ('lo', 'session', 'note'): continue
        tag = s.get('cartoon')
        if not tag:
            tag = K.pick(s.get('heading', '') + ' ' + s.get('narration', ''), ctx + ' ' + s.get('kicker', ''), prev, prev2)
            if not tag and s.get('image') in K.SCENES: tag = s['image']
        s['_ktag'] = tag; prev2, prev = prev, tag

def kanim(spec, x, y, w, h, t_off):
    """কার্টুন-অংশের নড়াচড়া → (ফিল্টার, x, y, enable)"""
    import math
    k = spec[0]; T = f'(t+{t_off:.2f})'
    if k == 'bob':
        A, P, ph = spec[1:4]; return '', f'{x}', f'{y}+{A}*sin(2*PI*({T}+{ph})/{P})', None
    if k == 'sway':
        A, P, ph = spec[1:4]; return '', f'{x}+{A}*sin(2*PI*({T}+{ph})/{P})', f'{y}', None
    if k == 'rock':
        A, P, ph = spec[1:4]; a = math.radians(A)
        rw = w * math.cos(a) + h * math.sin(a); rh = w * math.sin(a) + h * math.cos(a)
        pre = f",rotate='{a:.4f}*sin(2*PI*({T}+{ph})/{P})':c=none:ow={int(rw)//2*2}:oh={int(rh)//2*2}"
        return pre, f'{x - (int(rw)//2*2 - w) / 2:.1f}', f'{y - (int(rh)//2*2 - h) / 2:.1f}', None
    if k == 'spin':
        P = spec[1]; d = int(math.hypot(w, h)) // 2 * 2 + 2
        return f",rotate='2*PI*{T}/{P}':c=none:ow={d}:oh={d}", f'{x - (d - w) / 2:.1f}', f'{y - (d - h) / 2:.1f}', None
    if k == 'blink':
        P, a, b, ph = spec[1:5]; return '', f'{x}', f'{y}', f'between(mod(t+{ph},{P}),{a},{b})'
    if k == 'shoot':
        dx, dy, P, d = spec[1:5]; f = f'(1-clip(mod(t,{P})/{d},0,1))'
        return '', f'{x}+{dx}*{f}', f'{y}+{dy}*{f}', None
    if k == 'steps':
        dx, dy, n, P = spec[1:5]; st = f'mod(floor(t/{P}),{n})'; hop = f'22*sin(PI*clip(mod(t,{P})/0.4,0,1))'
        return '', f'{x}+{dx}*{st}', f'{y}+{dy}*{st}-{hop}', None
    if k == 'flow':
        dx, dy, P, ph = spec[1:5]; f = f'mod(t+{ph},{P})/{P}'
        return '', f'{x}+{dx}*{f}', f'{y}+{dy}*{f}', None
    return '', f'{x}', f'{y}', None

def media_credit(med, mdir):
    """Pexels থেকে নামানো হলে ছোট কৃতজ্ঞতা-লেখা"""
    try:
        c = json.loads((mdir / 'credits.json').read_text(encoding='utf-8')).get(med.name)
        if c: return ('ভিডিও' if med.suffix.lower() in VIDEO_EXT else 'ছবি') + ': ' + (c.get('by') or '') + ' / Pexels'
    except Exception: pass
    return 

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
.conv .main{padding:34px 455px 26px 455px;position:relative}
.conv .card{padding:40px 50px;gap:22px;justify-content:flex-start}
.conv .card.end{justify-content:center}
.conv .crow{display:flex;align-items:flex-start;justify-content:space-between;gap:24px}
.conv .crow .kicker{font-size:32px;flex:1;min-width:0}
.conv .cpic{flex:none;width:210px;height:210px}.conv .cpic img{width:100%%;height:100%%;object-fit:contain}
.conv .mframe{width:330px;height:248px}
.conv .card.hasm{gap:16px;padding:30px 44px}
.conv .hasm .mframe{width:100%%;height:400px;padding:10px;border-radius:22px}
.conv .hasm h1{font-size:44px}.conv .hasm h1.mid{font-size:38px}.conv .hasm h1.small{font-size:33px;line-height:1.42}
.conv .hasm .kicker{font-size:29px}
.mframe.cr .hole{height:calc(100%% - 30px)}
.conv .card.hask{gap:14px;padding:26px 44px;justify-content:flex-start}
.conv .hask .kicker{font-size:28px}
.conv.nost .main{padding-left:64px}
.conv.nost .foot{padding-left:80px}
.conv.nost .stage{width:1020px;height:577px;align-self:center}
.conv.nost .stage>svg,.conv.nost .stage .kp,.conv.nost .stage .kp svg{width:1020px;height:577px}
.conv.nost .subt{height:150px}
.conv.nost .tail.l{display:none}
.kchip{position:absolute;left:20px;top:18px;padding:8px 22px;border-radius:30px;background:#fff;color:#be185d;font-size:30px;font-weight:800;box-shadow:0 6px 16px rgba(0,0,0,.18);border:3px solid #fbcfe8;white-space:nowrap}
.stage{position:relative;width:920px;height:520px;flex:none;border-radius:22px;overflow:hidden;box-shadow:0 10px 26px rgba(30,60,30,.2);border:6px solid #fff}
.stage>svg,.stage .kp,.stage .kp svg{position:absolute;left:0;top:0;width:920px;height:520px}
.subt{position:relative;height:178px;flex:none}
.subt .sb{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;text-align:center;font-size:37px;font-weight:700;line-height:1.42;color:#14532d;padding:0 8px}
.mframe .credit{font-size:17px;color:#5d6a5a;text-align:right;padding:6px 6px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.conv h1{font-size:54px}.conv h1.mid{font-size:44px}.conv h1.small{font-size:37px}
.conv .sub{font-size:31px}.conv .chip{font-size:27px;padding:7px 22px}
.conv .end h1{font-size:88px}.conv .endpic{width:230px;height:230px}
.conv ol li{font-size:calc(var(--fs,36px) - 3px);padding:12px 20px;gap:18px}
.conv .foot{padding:0 470px 18px;justify-content:center}.conv .foot>span:first-child{display:none}.conv .dots{gap:7px}.conv .dots span{width:11px;height:11px}.conv .dots span.on{width:30px}
.conv .card{justify-content:center}
.conv .card.ask{gap:30px}.conv .card.ask .kicker{font-size:38px}.conv .card.ask h1{font-size:62px;line-height:1.4}.conv .card.ask h1.mid{font-size:52px}
.qmark{position:absolute;right:46px;bottom:30px;font-size:230px;font-weight:800;color:#be185d;opacity:.12;line-height:1}
.tail{position:absolute;bottom:150px;width:0;height:0;border-top:30px solid transparent;border-bottom:30px solid transparent}
.tail.l{left:418px;border-right:40px solid #b8c9a6}.tail.l i{position:absolute;left:5px;top:-25px;border-top:25px solid transparent;border-bottom:25px solid transparent;border-right:34px solid #edf2e4}
.tail.r{right:418px;border-left:40px solid #b8c9a6}.tail.r i{position:absolute;right:5px;top:-25px;border-top:25px solid transparent;border-bottom:25px solid transparent;border-left:34px solid #edf2e4}
.card.ask{border-left:22px solid #be185d;background:#f6eaf0}
.card.ask .kicker{color:#be185d}
.card.ask h1{color:#831843}
.dots{display:flex;gap:10px}.dots span{width:16px;height:16px;border-radius:50%%;background:#9fb38c}.dots span.on{background:#15803d;width:44px;border-radius:9px}
"""

def chunk_text(text):
    """লেখাকে ছোট ছোট বাক্যাংশে ভাগ — কণ্ঠের সাথে একটার পর একটা দেখা যাবে"""
    words = text.split(); out = []; cur = []
    for w in words:
        cur.append(w); ln = len(' '.join(cur))
        if (re.search(r'[।,;:?!—]$', w) and ln >= 16) or ln >= 46:
            out.append(' '.join(cur)); cur = []
    if cur:
        if out and len(' '.join(cur)) < 12: out[-1] += ' ' + ' '.join(cur)
        else: out.append(' '.join(cur))
    return out

def frame(u, s, idx, total, imgdir, teach=False, media=False, conv=False):
    """একটি দৃশ্যের মার্কআপ ও অ্যানিমেশনের স্তরগুলোর (layer) তালিকা"""
    t = s['type']; bm = bnd(u['module']); CHUNKS[:] = []; KSPEC.clear()
    src = img_uri(s.get('image'), imgdir)
    L = []
    def lay(name, inner, tag='div', cls='', extra=''):
        L.append(name); return f'<{tag} class="{cls}" data-l="{name}"{extra}>{inner}</{tag}>'
    def chips_html():
        if not s.get('chips'): return ''
        return lay('chips', ''.join(f'<span class="chip{" alt" if i else ""}">{esc(c)}</span>' for i, c in enumerate(s['chips'])), cls='chips')
    def split(inner):
        if conv: return inner
        if media:
            pic = lay('mframe', '<div class="hole"></div>', cls='mframe')
            return '<div class="split"><div class="txt">' + inner + '</div>' + pic + '</div>'
        if not src: return inner
        pic = lay('pic', '<img src="' + src + '">', cls='pic')
        return '<div class="split"><div class="txt">' + inner + '</div>' + pic + '</div>'
    if t in ('title', 'lo', 'session', 'note', 'ask'):
        icon = {'lo': '🎯 ', 'note': {'note': '📝 ', 'activity': '🧩 ', 'output': '✅ ', 'warn': '⚠️ '}.get(s.get('tone'), '📝 ')}.get(t, '')
        hl = len(s.get('heading', ''))
        hcls = {'title': '', 'lo': 'mid'}.get(t) if t in ('title', 'lo') else ('' if hl < 60 else 'mid' if hl < 130 else 'small')
        if t == 'note': hcls = 'mid' if hl < 120 else 'small'
        if t == 'ask': hcls = '' if hl < 70 else 'mid'
        chunks = chunk_text(s['heading']) if (ANIM and t in ('lo', 'session', 'note') and len(s['heading']) > 40) else []
        if len(chunks) > 1:
            spans = []
            for k, c in enumerate(chunks):
                L.append(f'w{k}'); L.append(f'w{k}*'); spans.append(f'<span data-l="w{k}">{esc(c)}</span>')
            head = f'<h1 class="{hcls}">' + ' '.join(spans) + '</h1>'
        else:
            chunks = []; head = lay('heading', esc(s['heading']), tag='h1', cls=hcls)
        CHUNKS[:] = chunks
        ksc = None
        if conv and CARTOON and not media and t in ('lo', 'session', 'note'):
            import topic_cartoons as K
            ksc = K.scene(s.get('_ktag') or s.get('image', ''))
        if ksc:
            for n_ in [x for x in L if x.startswith('w')]: L.remove(n_)
            subs = chunk_sub(s['heading']); CHUNKS[:] = subs
            # প্রতিটি বাক্যাংশের কথা পড়ে কার্টুন — বিষয় বদলালে কার্টুনও বদলায়
            base_tag = s.get('_ktag') or s.get('image', '')
            ctx = s.get('kicker', '')
            groups = []; kws = []; cur = None
            for k, c in enumerate(subs):
                tg = None if s.get('cartoon') else K.pick(c, ctx, None)
                if not tg or not K.SCENES.get(tg): tg = cur or base_tag
                kws.append(K.best_kw(tg, c) if not s.get('cartoon') else None)
                if tg != cur and len(groups) < 3: groups.append((tg, k)); cur = tg
            if not groups: groups = [(base_tag, 0)]
            KSPEC.clear(); st = ''
            for g, (tg, k0) in enumerate(groups):
                bgsvg, parts = K.scene(tg)
                st += f'<div class="kp" data-l="c{g}_bg">{bgsvg}</div>'; L.append(f'c{g}_bg'); KSPEC[f'c{g}_bg'] = ('none',)
                for nm, sv, an in parts:
                    st += f'<div class="kp" data-l="c{g}_{nm}">{sv}</div>'; L.append(f'c{g}_{nm}'); KSPEC[f'c{g}_{nm}'] = an
            for k, w in enumerate(kws):
                if w: st += f'<div class="kchip" data-l="q{k}">🔑 {esc(w)}</div>'; L.append(f'q{k}')
            KSPEC['__groups'] = [k0 for _, k0 in groups]
            sb = ''.join(f'<div class="sb" data-l="u{k}">{esc(c)}</div>' for k, c in enumerate(subs))
            L.extend(f'u{k}' for k in range(len(subs)))
            inner = lay('kicker', esc(icon) + esc(s['kicker']), cls='kicker') + f'<div class="stage">{st}</div><div class="subt">{sb}</div>'
        elif conv:
            icon = '🙋 ' if t == 'ask' else icon
            cr = media if isinstance(media, str) and media else ''
            if media:
                mf = lay('mframe', '<div class="hole"></div>' + (f'<div class="credit">{esc(cr)}</div>' if cr else ''), cls='mframe' + (' cr' if cr else ''))
                inner = lay('kicker', esc(icon) + esc(s['kicker']), cls='kicker') + mf + head
                pic = mf
            else:
                pic = lay('pic', '<img src="' + src + '">', cls='cpic') if src else ''
                inner = '<div class="crow">' + lay('kicker', esc(icon) + esc(s['kicker']), cls='kicker') + pic + '</div>' + head
            if t == 'ask' and not pic: inner = '<div class="qmark">?</div>' + inner
        else:
            inner = lay('kicker', esc(icon) + esc(s['kicker']), cls='kicker') + head
        if s.get('sub') and not ksc: inner += lay('sub', esc(s['sub']), cls='sub')
        if not ksc: inner += chips_html()
        tone = (f' tone-{s.get("tone", "note")}' if t == 'note' else ' ask' if t == 'ask' else '') + (' hasm' if conv and media else '') + (' hask' if ksc else '')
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
    if conv: body += '<div class="tail ' + ('l' if s.get('speaker') == 'student' else 'r') + '"><i></i></div>'
    markup = (f'<div class="top"><span class="mod">মডিউল {bm}: {esc(u["module_title"])}</span><span class="course">কাস্টমার কেয়ার এক্সিকিউটিভ · ELE/Q4603</span></div>'
              f'<div class="main">{body}</div><div class="foot"><span>{esc(u["title"])}</span><span class="dots">{dots}</span></div>')
    return d1(markup), L, (('teach conv' + ('' if SHOW_STUDENT else ' nost')) if conv else 'teach' if teach else '')

def tall_page(markup, layers, fontdir, extra_cls=''):
    rules = ''
    for i, n in enumerate(layers):
        b = n.rstrip('*')
        rules += f'.blk.L{i} [data-l="{b}"],.blk.L{i} [data-l="{b}"] *{{visibility:visible}}'
        if n.endswith('*'): rules += f'.blk.L{i} [data-l="{b}"]{{color:#be185d}}'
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
           '--default-background-color=00000000', '--virtual-time-budget=6000', '--run-all-compositor-stages-before-draw', f'--screenshot={png_path}', Path(html_path).resolve().as_uri()]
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

def sprite_sheet(browser, profile, work, html_text, name, states, VW, VH):
    """চরিত্রের সব ফ্রেম এক পাতায় এঁকে কেটে নেওয়া; কোনো ফ্রেম অসম্পূর্ণ এলে আবার আঁকা"""
    from PIL import Image
    hp = work / f'{name}.html'; hp.write_text(html_text, encoding='utf-8')
    rows = (len(states) + 5) // 6
    for attempt in range(4):
        png = work / f'{name}_sheet{attempt}.png'
        screenshot_sized(browser, hp, png, profile, VW * 6, VH * rows)
        im = Image.open(png).convert('RGBA'); crops = []; ok = True
        for i in range(len(states)):
            x, y = (i % 6) * VW, (i // 6) * VH
            c = im.crop((x, y, x + VW, y + VH)); bb = c.getchannel('A').getbbox()
            if not bb or bb[3] < VH - 3 or bb[1] > 160: ok = False
            crops.append(c)
        if ok: return crops
    raise RuntimeError('চরিত্রের ছবি ঠিকমতো আঁকা যায়নি (ব্রাউজার সমস্যা) — আবার চালান')

def prepare_teachers(browser, profile, work):
    """দুই চরিত্রের সব ফ্রেম (৩ ভঙ্গি × ৩ মুখ × ২ চোখ) একবার PNG করে রাখা"""
    T = art_module()
    from PIL import Image
    frames = {}
    for kind in ('female', 'male'):
        crops = sprite_sheet(browser, profile, work, T.sheet_html(kind), f'teacher_{kind}', T.STATES, T.VW, T.VH)
        for st, c in zip(T.STATES, crops):
            fp = work / f'teacher_{kind}_{st[0]}_{st[1]}_{st[2]}.png'
            c.save(fp)
            frames[(kind,) + st] = fp
    return frames

CONV_T = (1490, 418, 0.8)    # কথোপকথনে শিক্ষক: x, y, মাপ
CONV_S = (8, 476, 0.74)       # শিক্ষার্থী

def prepare_conv(browser, profile, work, tframes):
    """কথোপকথনের জন্য শিক্ষক (ছোট) ও শিক্ষার্থীর ফ্রেম"""
    T = art_module()
    from PIL import Image
    out = {}
    for key, fp in tframes.items():
        im = Image.open(fp); sc = CONV_T[2]
        p2 = work / ('c_' + fp.name); im.resize((int(T.VW * sc), int(T.VH * sc)), Image.LANCZOS).save(p2)
        out[key] = p2
    for kind in (('female', 'male') if SHOW_STUDENT else ()):
        crops = sprite_sheet(browser, profile, work, T.student_sheet_html(kind), f'student_{kind}', T.S_STATES, T.VW, T.VH); sc = CONV_S[2]
        for st, c in zip(T.S_STATES, crops):
            fp = work / f'student_{kind}_{st[0]}_{st[1]}_{st[2]}.png'
            c.resize((int(T.VW * sc), int(T.VH * sc)), Image.LANCZOS).save(fp)
            out[('st_' + kind,) + st] = fp
    return out

# ---------------------------------------------------------------- কথোপকথন (শিক্ষক-শিক্ষার্থী)
def conversation(u, tkind):
    """ভিডিও স্ক্রিপ্টের দৃশ্যগুলোর মাঝে শিক্ষার্থীর প্রশ্ন ও প্রতিক্রিয়া যোগ"""
    T = art_module()
    skind = 'male' if tkind == 'female' else 'female'
    sname = T.SNAME[skind]; TT = 'ম্যাডাম' if tkind == 'female' else 'স্যার'
    ASK = ['{T}, এবার {x} — এই বিষয়টা একটু বুঝিয়ে বলবেন?', '{T}, {x} নিয়ে একটু বলবেন?',
           '{T}, {x} — এ বিষয়ে আমাদের কী কী জানা দরকার?', 'পরের বিষয় {x}, তাই তো {T}? এটা একটু বুঝিয়ে দিন।']
    ACK = ['ভালো প্রশ্ন। ', 'অবশ্যই, শোনো। ', 'খুব দরকারি প্রশ্ন। ', 'চলো, বুঝিয়ে বলি। ']
    REACT = ['আচ্ছা, বুঝলাম। তারপর?', 'বাহ্, এটা তো জানা ছিল না! আরও বলুন, {T}।', 'ঠিক আছে {T}, এরপর কী?']
    def ask(text, kick=None):
        return {'type': 'ask', 'speaker': 'student', 'kicker': kick or f'{sname}-র প্রশ্ন', 'heading': text, 'narration': text, 'image': ''}
    out = []; k = 0; pts = 0
    for s in u['slides']:
        s = dict(s); s['speaker'] = 'teacher'; t = s['type']
        is_point = t == 'session' and s.get('heading') == s.get('narration')
        if t == 'title':
            out.append(s)
            out.append({'type': 'ask', 'speaker': 'student', 'kicker': sname, 'heading': f'নমস্কার {TT}! আমরা শুরু করার জন্য তৈরি।',
                        'narration': f'নমস্কার {TT}! আমরা শুরু করার জন্য তৈরি।', 'image': ''}); continue
        if t == 'lo':
            out.append(ask(f'{TT}, এই অংশ শেষে আমরা কী কী পারব?'))
            s['narration'] = 'দারুণ প্রশ্ন। ' + s['narration']
        elif t == 'overview':
            out.append(ask(f'{TT}, এই অংশে কী কী থাকছে?'))
        elif t == 'session' and not is_point:
            x = s['heading'].rstrip('।?')
            out.append(ask(ASK[k % len(ASK)].format(T=TT, x=x)))
            s['narration'] = ACK[k % len(ACK)] + s['narration']; k += 1; pts = 0
        elif is_point:
            pts += 1
            if pts in (3, 6):
                out.append(ask(REACT[(k + pts) % len(REACT)].format(T=TT), kick=sname))
        elif t == 'note' and s.get('tone') == 'warn':
            out.append(ask(f'{TT}, এখানে কোন কোন বিষয়ে খুব সাবধান থাকতে হবে?'))
        elif t == 'end':
            out.append(s)
            out.append({'type': 'ask', 'speaker': 'student', 'kicker': sname, 'heading': f'ধন্যবাদ {TT}! আজ অনেক কিছু শিখলাম।',
                        'narration': f'ধন্যবাদ {TT}! আজ অনেক কিছু শিখলাম।', 'image': 'trophy'}); continue
        out.append(s)
    return out, skind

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

def render_clip(ff, base, layers, stype, audio, dur, out, teacher_list=None, t_off=0.0, media=None, reveal=None, deco=None, chars=None, kspec=None):
    """base + স্তরগুলো অ্যানিমেশনসহ জুড়ে একটি দৃশ্যের ভিডিও"""
    args = ['-loop', '1', '-framerate', str(FPS), '-i', str(base)]
    for n, lp, x, y, *_ in layers: args += ['-loop', '1', '-framerate', str(FPS), '-i', str(lp)]
    if audio: args += ['-i', str(audio)]
    else: args += ['-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono']
    ai = len(layers) + 1
    if chars is None: chars = [(teacher_list, TX, TY)] if teacher_list else []
    for cl, _, _ in chars: args += ['-f', 'concat', '-safe', '0', '-i', str(cl)]
    nch = len(chars)
    media_idx = None; is_video = False
    if media:
        is_video = media.suffix.lower() in VIDEO_EXT
        media_idx = ai + 1 + nch
        args += (['-stream_loop', '-1', '-i', str(media)] if is_video else ['-loop', '1', '-framerate', str(FPS), '-i', str(media)])
    out_t = max(0.5, dur - 0.45)
    dec_idx = None
    if deco:
        dec_idx = (media_idx + 1) if media_idx is not None else ai + 1 + nch
        for k in ('shimmer', 'bar', 'bubble'): args += ['-loop', '1', '-framerate', str(FPS), '-i', str(deco[k])]
    EX = f'140*pow(clip((t-{out_t:.2f})/0.4,0,1),2)'   # দৃশ্য শেষে বাঁ দিকে সরে যাওয়া
    g = []; prev = '0:v'
    rows = sum(1 for n, *_ in layers if n.startswith('row'))
    for i, (n, lp, x, y, hole) in enumerate(layers, 1):
        if kspec and n in kspec and n != '__groups':
            from PIL import Image as _I
            w, h = _I.open(lp).size
            pre, xe, ye, en = kanim(kspec[n], x, y, w, h, t_off)
            ts, te = 0.25, out_t; grp = kspec.get('__groups') or [0]
            m_ = re.match(r'c(\d+)_', n)
            if m_ and reveal:
                gi = int(m_.group(1))
                if gi > 0 and grp[gi] < len(reveal): ts = max(0.25, reveal[grp[gi]] - 0.15)
                if gi + 1 < len(grp) and grp[gi + 1] < len(reveal): te = max(ts + 0.4, reveal[grp[gi + 1]] - 0.15)
            g.append(f'[{i}:v]format=rgba{pre},fade=t=in:st={ts:.2f}:d={0.5 if ts <= 0.25 else 0.35}:alpha=1,fade=t=out:st={te:.2f}:d={0.4 if te >= out_t else 0.35}:alpha=1[l{i}]')
            if ANIM: xe = f'({xe})-{EX}'
            g.append(f"[{prev}][l{i}]overlay=x='{xe}':y='{ye}':eval=frame" + (f":enable='{en}'" if en else '') + f"[v{i}]")
            prev = f'v{i}'; continue
        if n[:1] in 'uq' and n[1:].isdigit() and reveal:
            k = int(n[1:]); T = reveal[k]; nxt = reveal[k + 1] if k + 1 < len(reveal) else None
            fx = f'fade=t=in:st={T}:d=0.3:alpha=1,' + (f'fade=t=out:st={max(T + 0.3, nxt - 0.25):.2f}:d=0.25:alpha=1' if nxt else f'fade=t=out:st={out_t:.2f}:d=0.4:alpha=1')
            g.append(f'[{i}:v]format=rgba,{fx}[l{i}]')
            g.append(f"[{prev}][l{i}]overlay=x={x}:y='{y}+12*pow(1-clip((t-{T})/0.3,0,1),3)':eval=frame[v{i}]")
            prev = f'v{i}'; continue
        if n.startswith('w') and reveal:
            k = int(n.strip('w*')); T = reveal[k]; d = 0.35
            nxt = reveal[k + 1] if k + 1 < len(reveal) else out_t - 0.5
            xe, ye = f'{x}', f'{y}+18*pow(1-clip((t-{T})/{d},0,1),3)'
            if n.endswith('*'):
                fx = f'fade=t=in:st={T}:d={d}:alpha=1,fade=t=out:st={max(T + d, nxt):.2f}:d=0.45:alpha=1'
            else:
                fx = f'fade=t=in:st={T}:d={d}:alpha=1,fade=t=out:st={out_t:.2f}:d=0.4:alpha=1'
            g.append(f'[{i}:v]format=rgba,{fx}[l{i}]')
        else:
            T, d, xe, ye = anim(n, x, y, stype, rows)
            rot = ''
            if ANIM and n in ('pic', 'endpic', 'ovpic'):
                rot = f",rotate='0.045*sin(2*PI*(t+{t_off:.2f})/4.6)':c=none:ow=rotw(0.05):oh=roth(0.05)"
            g.append(f'[{i}:v]format=rgba{rot},fade=t=in:st={T}:d={d}:alpha=1,fade=t=out:st={out_t:.2f}:d=0.4:alpha=1[l{i}]')
        if ANIM: xe = f'({xe})-{EX}'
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
    if deco:
        di = dec_idx; to = f'{t_off:.2f}'
        g.append(f"[{prev}][{di}:v]overlay=x='mod((t+{to})*430,3400)-700':y=0:eval=frame[vs]")          # শিরোনাম-পট্টিতে আলোর ঝিলিক
        g.append(f"[vs][{di+1}:v]overlay=x='-W+W*min(t/{max(dur - 0.6, 0.5):.2f},1)':y=H-7:eval=frame[vb]")   # কণ্ঠের অগ্রগতি-রেখা
        prev = 'vb'
        if nch:
            g.append(f'[{di+2}:v]split=4[b0][b1][b2][b3]')
            for j, (bx, sp, ph, amp) in enumerate([(1380, 38, 0, 40), (1560, 52, 420, 55), (1740, 30, 760, 35), (1850, 45, 250, 25)]):
                sc = [1.0, 0.6, 0.8, 0.45][j]
                g.append(f'[b{j}]scale=iw*{sc}:-1[bb{j}]')
                g.append(f"[{prev}][bb{j}]overlay=x='{bx}+{amp}*sin((t+{to})/{1.7+j*0.4})':y='1080-mod((t+{to})*{sp}+{ph},1000)':eval=frame[vu{j}]")
                prev = f'vu{j}'
    for j, (cl, cx, cy) in enumerate(chars):
        g.append(f'[{ai+1+j}:v]fps={FPS},format=rgba[ch{j}]')
        g.append(f"[{prev}][ch{j}]overlay=x={cx}:y='{cy}+3*sin(2*PI*(t+{t_off:.2f}+{j*1.3})/{3.2+j*0.5})':eval=frame[vc{j}]")
        prev = f'vc{j}'
    g.append(f'[{prev}]format=yuv420p[v]')
    g.append(f'[{ai}:a]apad,aresample=44100[a]')
    args += ['-filter_complex', ';'.join(g), '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}', '-r', str(FPS),
             '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '128k', '-ac', '1', str(out)]
    run_ff(ff, args)

def make_deco(work):
    """আলোর ঝিলিক, অগ্রগতি-রেখা ও বুদবুদ — একবার তৈরি"""
    from PIL import Image, ImageDraw
    sh = Image.new('RGBA', (360, 110), (0, 0, 0, 0)); px = sh.load()
    for x in range(360):
        for y in range(110):
            c = x - 140 + y * 0.6
            a = max(0.0, 1 - abs(c - 60) / 60.0)
            px[x, y] = (255, 255, 230, int(70 * a * a))
    bar = Image.new('RGBA', (W, 7), (202, 138, 4, 255))
    bub = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(bub)
    d.ellipse((4, 4, 116, 116), fill=(255, 255, 255, 46), outline=(255, 255, 255, 110), width=3)
    d.ellipse((30, 24, 52, 46), fill=(255, 255, 255, 120))
    out = {}
    for k, im in (('shimmer', sh), ('bar', bar), ('bubble', bub)):
        p = work / f'deco_{k}.png'; im.save(p); out[k] = p
    return out

def reveal_times(s, chunks, speech):
    """কোন বাক্যাংশ কখন দেখা যাবে — কণ্ঠে সেটি যখন বলা হচ্ছে"""
    if not chunks: return None
    nar = s.get('narration', ''); head = s.get('heading', '')
    pos = nar.find(head[:25]) if head else -1
    total = max(len(nar), 1); base = pos if pos >= 0 else 0
    span = len(head) if pos >= 0 else total
    out = []; acc = 0
    for c in chunks:
        out.append(round(0.35 + speech * (base + acc * span / max(len(head), 1)) / total, 2)); acc += len(c) + 1
    out[0] = min(out[0], 0.6)
    return out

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
    ap.add_argument('--slides', action='store_true', help='আগের মতো সাধারণ (কম অ্যানিমেশনের) ভিডিও')
    ap.add_argument('--no-conversation', action='store_true', help='শিক্ষার্থী ছাড়া, শুধু শিক্ষক')
    ap.add_argument('--with-student', action='store_true', help='শিক্ষার্থী-চরিত্রও পর্দায় দেখানো (কথোপকথনসহ)')
    ap.add_argument('--with-questions', action='store_true', help='শিক্ষার্থীর প্রশ্ন (কণ্ঠে) রাখা')
    ap.add_argument('--no-topic-cartoon', action='store_true', help='বিষয়ের কার্টুন অ্যানিমেশন ছাড়া (লেখার কার্ড)')
    ap.add_argument('--cartoon', action='store_true', help='আগের কার্টুন চরিত্র (ডিফল্ট: আধা-রিয়েলিস্টিক)')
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

    global ANIM, STYLE, CARTOON, SHOW_STUDENT
    SHOW_STUDENT = a.with_student
    global DIALOGUE
    DIALOGUE = a.with_questions or a.with_student
    CARTOON = not a.no_topic_cartoon
    ANIM = not a.slides
    STYLE = 'cartoon' if a.cartoon else 'real'
    teach = not a.no_teacher
    sys.path.insert(0, str(here))
    tframes = prepare_teachers(browser, profile, tmp) if teach else {}
    conv = teach and not a.no_conversation
    if conv: tframes = prepare_conv(browser, profile, tmp, tframes)

    def plan(u, tkind):
        if conv and DIALOGUE: sc, sk = conversation(u, tkind)
        else: sc, sk = [dict(x, speaker='teacher') for x in u['slides']], None
        if CARTOON: assign_cartoons(sc)
        return sc, sk

    def char_tracks(s, i, tkind, skind, levels, work):
        """শিক্ষক (ও শিক্ষার্থী) — যে কথা বলছে তার মুখ নড়ে, অন্যজন শোনে"""
        n = len(levels); quiet = [0.0] * n
        if not conv:
            return None, [(teacher_track(tframes, tkind, pose_for(s, i), levels, i, work, f's{i}'), TX, TY)]
        stu = s.get('speaker') == 'student'
        tp = 'rest' if stu else pose_for(s, i)
        tl = teacher_track(tframes, tkind, tp, quiet if stu else levels, i, work, f's{i}t')
        if not SHOW_STUDENT: return None, [(tl, CONV_T[0], CONV_T[1])]
        sl = teacher_track(tframes, 'st_' + skind, 'raise' if (stu and s['type'] == 'ask' and s['kicker'].endswith('প্রশ্ন')) else 'rest',
                           levels if stu else quiet, i + 5, work, f's{i}s')
        if not SHOW_STUDENT: return None, [(tl, CONV_T[0], CONV_T[1])]
        return None, [(sl, CONV_S[0], CONV_S[1]), (tl, CONV_T[0], CONV_T[1])]

    def pose_for(s, i):
        if s['type'] in ('title', 'end'): return 'wave'
        if s['type'] == 'overview': return 'rest'
        return 'point' if i % 2 == 0 else 'rest'

    mdir = here / 'media'

    def build_scene(u, i, s, work, total=None, orig=None):
        med = find_media(u, orig if orig is not None else i, s, mdir) if s['type'] != 'ask' else None
        if med and CARTOON and conv and (orig if orig is not None else i) % 2 == 1:
            import topic_cartoons as K
            if K.scene(s.get('_ktag') or s.get('image', '')): med = None
        markup, layers, xc = frame(u, s, i, total or len(u['slides']), imgdir, teach, (media_credit(med, mdir) or True) if med else False, conv)
        hp = work / f's{i}.html'; hp.write_text(tall_page(markup, layers, fontdir, xc), encoding='utf-8')
        png = work / f's{i}_tall.png'; screenshot(browser, hp, png, profile, H * (len(layers) + 1))
        chunks = list(CHUNKS); KS_OF[i] = dict(KSPEC)
        base, lays = split_layers(png, layers, work, f's{i}')
        return base, lays, med, chunks

    if ANIM: DECO['d'] = make_deco(tmp)

    def min_dur(s):
        return 3.2 + 0.28 * len(s.get('items', []))

    try:
        # ---- প্রিভিউ: কণ্ঠ ছাড়া, প্রতিটি দৃশ্য অল্প সময়ের
        if a.preview:
            outdir = here / 'preview'; outdir.mkdir(exist_ok=True)
            for u in units:
                work = tmp / u['file'][:-4]; work.mkdir(exist_ok=True); clips = []; t_acc = 0.0
                tkind = 'female' if u['index'] % 2 == 0 else 'male'
                scenes, skind = plan(u, tkind); oi = -1
                for i, s in enumerate(scenes):
                    if s['type'] != 'ask': oi += 1
                    base, layers, med, chunks = build_scene(u, i, s, work, len(scenes), oi)
                    dur = max(min_dur(s), 1.2 + 0.055 * len(s.get('narration', ''))) if ANIM else min_dur(s) + 0.8; chars = None
                    if teach:
                        nf = int(dur * FPS) + 2
                        _, chars = char_tracks(s, i, tkind, skind, fake_levels(nf, int((dur - 1.0) * FPS), i), work)
                    c = work / f'c{i}.mp4'; render_clip(ff, base, layers, s['type'], None, dur, c, None, t_acc, med, reveal_times(s, chunks, dur - 0.9), DECO.get('d'), chars or [], dict(KS_OF.get(i, {}))); clips.append(c); t_acc += dur
                    print(f'  দৃশ্য {i+1}/{len(scenes)} ✔', flush=True)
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

        async def tts(text, voice, path, pitch=None):
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(text, voice, rate=a.rate, pitch=pitch or PITCH.get(voice, '+0Hz')).save(str(path)); return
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
                tkind = 'female' if voice == VOICES['female'] else 'male'
                scenes, skind = plan(u, tkind)
                sv = STUDENT.get(skind) if skind else None
                sv = sv if (conv and DIALOGUE) else None
                stamp = STYLE + '3' + ('|kart3' if CARTOON else '') + ('|stu' if SHOW_STUDENT else '') + '|' + ('conv1|' + '|'.join(sv) + '|' if sv else 'solo|') + ('anim4|' if ANIM else '') + ('teacher3|' if teach else 'motion2|') + voice + '|' + hashlib.md5((json.dumps(u['slides'], ensure_ascii=False) + a.rate + PITCH.get(voice, '') + msig).encode('utf-8')).hexdigest()[:12]
                key = u['folder'] + '/' + u['file']
                tag = f"[{n}/{len(units)}] {key} ({'মহিলা' if voice == VOICES['female'] else 'পুরুষ' if voice == VOICES['male'] else voice} শিক্ষক{', শিক্ষার্থী: ' + ('মেয়ে' if skind == 'female' else 'ছেলে') if conv else ''}, {len(scenes)}টি দৃশ্য)"
                if out.exists() and out.stat().st_size > 0 and not a.force and rec.get(key) == stamp:
                    print(tag, '— আগে থেকেই আছে, বাদ দেওয়া হলো'); skip += 1
                else:
                    print(tag, '... তৈরি হচ্ছে', flush=True)
                    try:
                        work = tmp / u['file'][:-4]; work.mkdir(exist_ok=True); clips = []; t_acc = 0.0
                        oi = -1
                        for i, s in enumerate(scenes):
                            if s['type'] != 'ask': oi += 1
                            base, layers, med, chunks = build_scene(u, i, s, work, len(scenes), oi)
                            mp3 = work / f's{i}.mp3'
                            if s.get('speaker') == 'student' and sv: await tts(s['narration'], sv[0], mp3, sv[1])
                            else: await tts(s['narration'], voice, mp3)
                            dur = max(media_duration(ff, mp3) + (0.6 if s['type'] == 'ask' else 0.9), 2.2 if s['type'] == 'ask' else min_dur(s)); chars = None
                            if teach:
                                nf = int(dur * FPS) + 2
                                _, chars = char_tracks(s, i, tkind, skind, audio_levels(ff, mp3, nf), work)
                            c = work / f'c{i}.mp4'; render_clip(ff, base, layers, s['type'], mp3, dur, c, None, t_acc, med, reveal_times(s, chunks, dur - 0.9), DECO.get('d'), chars or [], dict(KS_OF.get(i, {}))); clips.append(c); t_acc += dur
                            print(f'    দৃশ্য {i+1}/{len(scenes)} ✔', flush=True)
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
