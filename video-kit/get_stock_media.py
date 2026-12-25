# -*- coding: utf-8 -*-
"""
বিষয় অনুযায়ী রিয়েল ছবি ও ছোট ভিডিও ক্লিপ Pexels থেকে media ফোল্ডারে নামানো।
Pexels-এর ছবি/ভিডিও বিনামূল্যে ব্যবহার করা যায় (https://www.pexels.com/license/)।
দরকার: একটি ফ্রি Pexels API key — pexels-key.txt ফাইলে লিখে রাখুন।

ব্যবহার:
  py get_stock_media.py                 (প্রতিটি বিষয়ে ৩টি ছবি + ২টি ভিডিও)
  py get_stock_media.py --photos 4 --videos 3
  py get_stock_media.py --only fire,firstaid      (শুধু এই বিষয়গুলো)
  py get_stock_media.py --redo fire               (এই বিষয়ের পুরোনোগুলো মুছে নতুন করে)
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MEDIA = HERE / 'media'
CREDITS = MEDIA / 'credits.json'

# বিষয় → ইংরেজি খোঁজার শব্দ (প্রথমটি না মিললে পরেরটি)
QUERIES = {
    'agent':      ['indian call center agent headset', 'call center agent headset'],
    'phone':      ['customer service phone call', 'woman talking on phone office'],
    'erp':        ['computer data entry office', 'person typing on computer office'],
    'printer':    ['office printer', 'printer printing paper'],
    'components': ['electronic components circuit board', 'circuit board closeup'],
    'industry':   ['electronics factory', 'electronics manufacturing'],
    'career':     ['young indian professional office', 'young professional office job'],
    'checklist':  ['checklist clipboard', 'ticking checklist'],
    'question':   ['customer asking question shop', 'people discussing question'],
    'escalation': ['manager discussion office', 'office meeting serious discussion'],
    'clock':      ['clock time', 'wall clock office'],
    'handshake':  ['business handshake', 'handshake customer'],
    'warning':    ['safety warning sign', 'caution sign'],
    'fire':       ['fire extinguisher', 'fire safety training'],
    'firstaid':   ['first aid kit', 'first aid training'],
    'ppe':        ['safety helmet gloves worker', 'personal protective equipment worker'],
    'electric':   ['electrical safety', 'electrician working safely'],
    'recycle':    ['electronic waste recycling', 'e-waste'],
    'heart':      ['cpr training', 'cpr dummy'],
    'exit':       ['emergency exit sign', 'emergency exit'],
    'lifting':    ['lifting box warehouse', 'worker carrying box'],
    'resume':     ['job interview', 'resume job application'],
    'digital':    ['laptop smartphone technology', 'using laptop and phone'],
    'team':       ['office team meeting', 'indian office team'],
    'eco':        ['energy saving light bulb', 'green environment'],
    'justice':    ['diverse team office', 'workplace equality'],
    'speech':     ['presentation speaking office', 'woman explaining customer'],
    'feedback':   ['customer feedback rating', 'five star rating'],
    'logbook':    ['writing notebook office', 'writing notes desk'],
    'office':     ['modern office workplace', 'indian office'],
    'repair':     ['technician repairing electronics', 'repairing laptop'],
    'privacy':    ['data privacy security', 'password security computer'],
    'target':     ['goal target success', 'archery target'],
    'trophy':     ['team celebration success', 'trophy'],
    'trainer':    ['classroom training adults', 'teacher training class india'],
    'puzzle':     ['teamwork problem solving', 'puzzle pieces'],
}

def read_key():
    k = os.environ.get('PEXELS_API_KEY', '').strip()
    f = HERE / 'pexels-key.txt'
    if not k and f.exists():
        for line in f.read_text(encoding='utf-8-sig').splitlines():
            line = line.split('#', 1)[0].strip()
            if line and ' ' not in line and line != 'PASTE_YOUR_KEY_HERE': k = line; break
    return k

def api(url, key):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'Authorization': key, 'User-Agent': 'cce-video-kit/1.0'})
            with urllib.request.urlopen(req, timeout=40) as r:
                left = r.headers.get('X-Ratelimit-Remaining')
                return json.loads(r.read().decode('utf-8')), left
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): sys.exit('\n✘ Pexels API key ঠিক নেই। pexels-key.txt ফাইলে সঠিক key লিখুন।')
            if e.code == 429:
                print('   ⏳ এক ঘণ্টায় অনেক অনুরোধ হয়ে গেছে — ১ মিনিট অপেক্ষা...'); time.sleep(65); continue
            if e.code == 404: return None, None
            time.sleep(3)
        except Exception as e:
            print('   নেটওয়ার্ক সমস্যা:', e); time.sleep(4)
    return None, None

def download(url, dest):
    tmp = dest.with_suffix(dest.suffix + '.part')
    req = urllib.request.Request(url, headers={'User-Agent': 'cce-video-kit/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
        while True:
            b = r.read(1 << 16)
            if not b: break
            f.write(b)
    tmp.replace(dest)

def search_photos(q, key, n):
    url = 'https://api.pexels.com/v1/search?' + urllib.parse.urlencode({'query': q, 'orientation': 'landscape', 'per_page': max(n * 3, 10)})
    d, left = api(url, key)
    return (d or {}).get('photos', []), left

def search_videos(q, key, n):
    p = urllib.parse.urlencode({'query': q, 'orientation': 'landscape', 'size': 'medium', 'per_page': max(n * 4, 12)})
    for base in ('https://api.pexels.com/videos/search?', 'https://api.pexels.com/v1/videos/search?'):
        d, left = api(base + p, key)
        if d is not None: return d.get('videos', []), left
    return [], None

def best_file(v):
    """১২৮০ চওড়ার কাছাকাছি mp4 — হালকা, কিন্তু পরিষ্কার"""
    fs = [f for f in v.get('video_files', []) if (f.get('file_type') or '').endswith('mp4') and f.get('width') and f.get('link')]
    fs = [f for f in fs if f['width'] >= f.get('height', 0)] or fs
    if not fs: return None
    return min(fs, key=lambda f: abs(f['width'] - 1280) + (0 if f.get('quality') == 'hd' else 200))

def existing(tag, kind):
    pat = '_p' if kind == 'p' else '_v'
    return sorted(p for p in MEDIA.glob(f'{tag}{pat}*') if not p.name.endswith('.part'))

def main():
    ap = argparse.ArgumentParser(description='Pexels থেকে বিষয়ভিত্তিক রিয়েল ছবি ও ভিডিও')
    ap.add_argument('--photos', type=int, default=3, help='প্রতি বিষয়ে কয়টি ছবি (ডিফল্ট ৩)')
    ap.add_argument('--videos', type=int, default=2, help='প্রতি বিষয়ে কয়টি ভিডিও ক্লিপ (ডিফল্ট ২)')
    ap.add_argument('--only', default='', help='শুধু এই বিষয়গুলো, কমা দিয়ে: fire,phone')
    ap.add_argument('--redo', default='', help='এই বিষয়গুলোর আগের নামানো ফাইল মুছে নতুন করে')
    a = ap.parse_args()
    key = read_key()
    if not key:
        sys.exit('\n✘ Pexels API key পাওয়া যায়নি।\n'
                 '  ১) https://www.pexels.com/api/ এ গিয়ে ফ্রি অ্যাকাউন্ট খুলে "Your API Key" কপি করুন।\n'
                 '  ২) video-kit ফোল্ডারের pexels-key.txt ফাইলটি Notepad-এ খুলে key-টি লিখে সেভ করুন।\n'
                 '  ৩) আবার চালান।')
    MEDIA.mkdir(exist_ok=True)
    credits = json.loads(CREDITS.read_text(encoding='utf-8')) if CREDITS.exists() else {}
    tags = [t.strip() for t in a.only.split(',') if t.strip()] or list(QUERIES)
    redo = {t.strip() for t in a.redo.split(',') if t.strip()}
    for t in redo:
        for p in list(MEDIA.glob(f'{t}_p*')) + list(MEDIA.glob(f'{t}_v*')):
            p.unlink(); credits.pop(p.name, None)
        if t not in tags: tags.append(t)
    used = {c.get('id') for c in credits.values()}
    total = 0
    for n, tag in enumerate(tags, 1):
        if tag not in QUERIES: print(f'? অচেনা বিষয়: {tag}'); continue
        print(f'[{n}/{len(tags)}] {tag}', flush=True)
        # ছবি
        need = a.photos - len(existing(tag, 'p')); k = len(existing(tag, 'p'))
        for q in QUERIES[tag]:
            if need <= 0: break
            photos, left = search_photos(q, key, need)
            for ph in photos:
                if need <= 0: break
                pid = f"p{ph.get('id')}"
                if pid in used: continue
                src = ph.get('src', {}); url = src.get('large2x') or src.get('large') or src.get('original')
                if not url: continue
                k += 1; dest = MEDIA / f'{tag}_p{k}.jpg'
                try: download(url, dest)
                except Exception as e: print('   ✘', e); k -= 1; continue
                credits[dest.name] = {'id': pid, 'by': ph.get('photographer', ''), 'url': ph.get('url', '')}
                used.add(pid); need -= 1; total += 1; print(f'   📷 {dest.name}  ({ph.get("photographer", "")})', flush=True)
        # ভিডিও
        need = a.videos - len(existing(tag, 'v')); k = len(existing(tag, 'v'))
        for q in QUERIES[tag]:
            if need <= 0: break
            vids, left = search_videos(q, key, need)
            for v in vids:
                if need <= 0: break
                vid = f"v{v.get('id')}"
                if vid in used or not (3 <= (v.get('duration') or 0) <= 45): continue
                f = best_file(v)
                if not f: continue
                k += 1; dest = MEDIA / f'{tag}_v{k}.mp4'
                try: download(f['link'], dest)
                except Exception as e: print('   ✘', e); k -= 1; continue
                credits[dest.name] = {'id': vid, 'by': (v.get('user') or {}).get('name', ''), 'url': v.get('url', '')}
                used.add(vid); need -= 1; total += 1; print(f'   🎞️ {dest.name}  ({(v.get("user") or {}).get("name", "")}, {v.get("duration")} সে.)', flush=True)
        CREDITS.write_text(json.dumps(credits, ensure_ascii=False, indent=1), encoding='utf-8')
    lines = ['ছবি ও ভিডিও: Pexels (https://www.pexels.com) — বিনামূল্যে ব্যবহারের লাইসেন্স', '']
    lines += [f'{k}: {v["by"]} — {v["url"]}' for k, v in sorted(credits.items())]
    (MEDIA / 'CREDITS - Pexels.txt').write_text('\n'.join(lines), encoding='utf-8')
    print(f'\nশেষ! নতুন নামানো হয়েছে: {total}টি ফাইল → media ফোল্ডার')
    print('এবার "Windows - Make all videos.bat" চালান — মাঝের দৃশ্যগুলোতে এই ছবি/ভিডিও বসবে।')
    print('কোনো ছবি পছন্দ না হলে media ফোল্ডার থেকে সেটি মুছে দিন, বা নিজের ছবি একই নামে রাখুন।')

if __name__ == '__main__':
    main()
