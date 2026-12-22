# কণ্ঠের নমুনা — চারটি বাংলা কণ্ঠে একই বাক্য শুনুন, তারপর voice-settings.txt-এ পছন্দেরটি লিখুন
import asyncio, os, sys
import edge_tts
TEXT = 'নমস্কার! আমি আপনার প্রশিক্ষক। আজ আমরা শিখব, কীভাবে ফোনে কাস্টমারের সমস্যা মন দিয়ে শুনে সঠিক সমাধান দিতে হয়।'
V = [('1 female - nabanita (new).mp3', 'bn-BD-NabanitaNeural'), ('2 female - tanishaa (old).mp3', 'bn-IN-TanishaaNeural'),
     ('3 male - bashkar.mp3', 'bn-IN-BashkarNeural'), ('4 male - pradeep.mp3', 'bn-BD-PradeepNeural')]
async def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice-samples'); os.makedirs(out, exist_ok=True)
    for name, v in V:
        await edge_tts.Communicate(TEXT, v).save(os.path.join(out, name)); print('তৈরি:', name)
    print('\nvoice-samples ফোল্ডারে চারটি নমুনা আছে — শুনে দেখুন।')
    if sys.platform.startswith('win'): os.startfile(out)
asyncio.run(main())
