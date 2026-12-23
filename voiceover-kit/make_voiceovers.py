#!/usr/bin/env python3
"""
কাস্টমার কেয়ার এক্সিকিউটিভ প্রজেক্টের সব ভয়েসওভার একবারে তৈরি করে।

ব্যবহার (প্রজেক্ট ফোল্ডারের ভেতরে voiceover-kit ফোল্ডার থেকে):
    python make_voiceovers.py                 # ডিফল্ট: পরিচিতি মহিলা, ইউনিট ১ পুরুষ, ইউনিট ২ মহিলা... পালা করে
    python make_voiceovers.py --voice female  # সব মহিলা কণ্ঠে
    python make_voiceovers.py --voice male    # পুরুষ কণ্ঠ
    python make_voiceovers.py --voice mix     # পরিচিতি মহিলা কণ্ঠে; বাকি প্রতিটি অডিওর ভেতরে বাক্য ধরে মহিলা-পুরুষ পালা করে
    python make_voiceovers.py --voice alternate   # পুরো ফাইল ধরে মহিলা ও পুরুষ পালা করে
    python make_voiceovers.py --voice alternate-male   # পুরুষ দিয়ে শুরু করে পালা করে
    python make_voiceovers.py --force         # আগের ফাইল থাকলেও নতুন করে বানাবে
    python make_voiceovers.py --only 2        # শুধু মডিউল ২
    python make_voiceovers.py --file audio_c2_3.mp3              # শুধু এই একটি ফাইল নতুন করে
    python make_voiceovers.py --file audio_c2_3.mp3 --voice male # একটি ফাইল অন্য কণ্ঠে
    python make_voiceovers.py --rate -10%     # একটু ধীরে পড়বে

দরকার: Python 3.8+ এবং ইন্টারনেট সংযোগ। প্রথমবার:  pip install edge-tts
"""
import os, argparse, asyncio, hashlib, json, os, re, sys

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voice', default='alternate', help='female / male / mix / alternate / alternate-male অথবা পুরো ভয়েসের নাম')
    ap.add_argument('--rate', default='-5%', help='পড়ার গতি, যেমন -10%% বা +0%%')
    ap.add_argument('--force', action='store_true', help='আগের ফাইল মুছে নতুন করে তৈরি')
    ap.add_argument('--only', type=int, default=0, help='শুধু এই মডিউল নম্বর')
    ap.add_argument('--file', default='', help='শুধু এই ফাইলগুলো নতুন করে তৈরি (কমা দিয়ে একাধিক)')
    ap.add_argument('--female', default='', help='মহিলা কণ্ঠ: nabanita (ডিফল্ট) বা tanishaa')
    ap.add_argument('--male', default='', help='পুরুষ কণ্ঠ: bashkar (ডিফল্ট) বা pradeep')
    a = ap.parse_args()

    try:
        import edge_tts
    except ImportError:
        print('edge-tts ইনস্টল করা নেই। চালান:  pip install edge-tts'); sys.exit(1)

    here = os.path.dirname(os.path.abspath(__file__))
    load_voice_settings(here, a)
    root = os.path.dirname(here)
    if not os.path.isdir(os.path.join(root, 'cce-module1')):
        print('⚠️ voiceover-kit ফোল্ডারটি প্রজেক্ট ফোল্ডারের (যেখানে index.html ও cce-module1 আছে) ভেতরে রাখুন।'); sys.exit(1)

    items = load_script_json(os.path.join(here, 'scripts.json'))
    if a.only: items = [i for i in items if i['folder'] == f'cce-module{a.only}']
    if a.file:
        want = {x.strip().replace('\\', '/').split('/')[-1] for x in a.file.split(',') if x.strip()}
        items = [i for i in items if i['file'] in want]
        if not items: print('⚠️ এই নামে কোনো ফাইল scripts.json-এ পাওয়া যায়নি:', a.file); sys.exit(1)
        a.force = True
    # প্রতিটি মডিউলের ভেতরে ক্রম অনুযায়ী কণ্ঠ ঠিক করা (পরিচিতি = ০, ইউনিট ১, ২, ...)
    def voice_for(it):
        if a.voice == 'mix':
            return VOICES['female'] if file_index(it) == 0 else 'mix'
        if a.voice in ('alternate', 'alternate-male'):
            idx = int(it['file'].rsplit('_', 1)[1].split('.')[0])
            first, second = ('female', 'male') if a.voice == 'alternate' else ('male', 'female')
            return VOICES[first if idx % 2 == 0 else second]
        return VOICES.get(a.voice, a.voice)

    def file_index(it):
        return int(it['file'].rsplit('_', 1)[1].split('.')[0])

    async def synth_bytes(text, voice):
        buf = bytearray()
        async for ch in edge_tts.Communicate(text, voice, rate=a.rate, pitch=PITCH.get(voice, '+0Hz')).stream():
            if ch.get('type') == 'audio': buf += ch['data']
        return bytes(buf)

    async def make_file(it, out, voice):
        if voice == 'mix':
            # বাক্য ধরে ভাগ করে মহিলা-পুরুষ পালা করে পড়া, তারপর এক ফাইলে জোড়া
            parts = [x.strip() for x in re.split(r'(?<=[।?!])\s+', it['text']) if x.strip()]
            data = bytearray()
            for i, part in enumerate(parts):
                data += await synth_bytes(part, VOICES['female'] if i % 2 == 0 else VOICES['male'])
            open(out, 'wb').write(data)
        else:
            await edge_tts.Communicate(it['text'], voice, rate=a.rate, pitch=PITCH.get(voice, '+0Hz')).save(out)

    rec_path = os.path.join(here, 'voices-made.json')
    try: rec = json.load(open(rec_path, encoding='utf-8'))
    except Exception: rec = {}

    async def run():
        done = skip = fail = 0
        for n, it in enumerate(items, 1):
            out = os.path.join(root, it['folder'], it['file'])
            key = it['folder'] + '/' + it['file']
            old = rec.get(key, '')
            explicit_voice = '--voice' in sys.argv
            pin = bool(a.file and explicit_voice)                    # --file দিয়ে নিজে কণ্ঠ বাছলে সেটা মনে রাখা
            if old.startswith('PIN|') and not explicit_voice:
                voice = old.split('|')[1]; pin = True                 # আগে বাছা কণ্ঠ বজায় থাকবে
            else:
                voice = voice_for(it)
            tag = f"[{n}/{len(items)}] {it['folder']}/{it['file']} ({'মহিলা' if voice == VOICES['female'] else 'পুরুষ' if voice == VOICES['male'] else 'মহিলা-পুরুষ পালা করে' if voice == 'mix' else voice})"
            h = hashlib.md5((it['text'] + '|' + a.rate + PITCH.get(voice, '')).encode('utf-8')).hexdigest()[:10]
            stamp = ('PIN|' if pin else '') + voice + '|' + h
            same = (old == stamp) or ('|' not in old and old == voice)   # পুরোনো রেকর্ডে শুধু কণ্ঠ ছিল
            if os.path.exists(out) and os.path.getsize(out) > 0 and not a.force and same:
                if old != stamp: rec[key] = stamp
                print(tag, '— আগে থেকেই আছে, বাদ দেওয়া হলো'); skip += 1; continue
            for attempt in range(3):
                try:
                    await make_file(it, out, voice)
                    rec[key] = stamp
                    json.dump(rec, open(rec_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
                    print(tag, '✔'); done += 1; break
                except Exception as e:
                    if attempt == 2:
                        print(tag, '✘ ব্যর্থ:', e); fail += 1
                    else:
                        await asyncio.sleep(3)
        json.dump(rec, open(rec_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(f'\nশেষ! তৈরি: {done}, আগে থেকে ছিল: {skip}, ব্যর্থ: {fail}')
        if fail: print('ব্যর্থ ফাইলগুলোর জন্য একই কমান্ড আবার চালান — শুধু বাকিগুলো তৈরি হবে।')
    asyncio.run(run())

if __name__ == '__main__':
    main()
