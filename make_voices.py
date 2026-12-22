#!/usr/bin/env python3
"""Make the voice lines for Raya's Garden Day (the garden and the dollhouse) with ElevenLabs.

Needs only Python 3 (no extra installs). Your API key is read from the
ELEVENLABS_API_KEY environment variable and is never written to any file.

  python3 make_voices.py voices          list the voices your account can use
  python3 make_voices.py sample [WHO]    one test line per character (or just WHO), into samples/
  python3 make_voices.py all             every line, into audio/ (skips lines already made)
  python3 make_voices.py redo ID ...     remake chosen lines, e.g. redo raya-003 mama-010
  python3 make_voices.py name [WHO]      hear each way of saying "Raya", into samples/raya-name/
  python3 make_voices.py redo raya-name  remake every line that says "Raya"
  python3 make_voices.py redo story      remake every line of one character
  python3 make_voices.py redo letter-a   remake the spelled words that have the letter A
  python3 make_voices.py game            put the audio into the game: Rayas-Garden-Day.html
  python3 make_voices.py count           how many characters are still to make

Options: --model MODEL_ID to try another model, --yes to skip the credit question.
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

# ---------------------------------------------------------------- settings
# Who speaks with which voice. Use a voice ID, or the exact name of a voice in
# your account (for example one you made in Voice Design). These five are
# ElevenLabs default voices, from its Default Voices page.
VOICES = {
    'story':   'XrExE9yKIg1WjnnlVkGX',  # Matilda: American, friendly (the narrator and signs)
    'mama':    'EXAVITQu4vr4xnSDxMaL',  # Sarah: young, soft
    'baba':    'cjVigY5qzO86Huf0OWal',  # Eric: American, friendly
    'raya':    'cgSgspJ2msm6clMCkdW9',  # Jessica: young, expressive
    'joylina': 'FGY2WhTYpPnrIDTdsKH5',  # Laura: young, upbeat
    # the dollhouse friends (modeled on the Gabby's Dollhouse characters)
    # Note: the catrat voice slot is used by Pandy Paws and the pandy voice slot by CatRat.
    'gabby':      'jBpfuIE2acCO8z3wKNLl',  # Gigi: young, American, playful/childlike
    'catrat':     'iP95p4xoKVk53GoZ742B',  # Chris: casual, American
    'pandy':      'bIHbv24MWmeRgasZH58o',  # Will: young, American (played higher, below)
    'mercat':     'Xb7hH8MSUJpSbSDYk0k2',  # Alice: clear, British
    'cakey':      'TX3LPaxmHKxFdv7VOQHJ',  # Liam: young, American (played higher, below)
    'kittyfairy': 'MF3mGyEYCl7XYWbV9V6O',  # Elli: young, gentle (played higher, below)
    'pillowcat':  'ThT5KcBeYPX3keUQqHPh',  # Dorothy: soft, young (played higher, below)
  'doozie':     'jBpfuIE2acCO8z3wKNLl',  # Gigi: young, American, playful/childlike
  'puggie':     'iP95p4xoKVk53GoZ742B',  # Chris: casual, American
  'creampup':   'Xb7hH8MSUJpSbSDYk0k2',  # Alice: clear, British
  'boxpup':     'Xb7hH8MSUJpSbSDYk0k2',  # Alice: clear, British
  'dreampup':   'jsCqWAovK2LkecY7zXl4',  # Freya: youthful, warm and dreamy
}
# Other default voices: Charlie (Australian) IKne3meq5aSn9XLyUdCD, George (British) JBFqnCBsd6RMkjVDRZzb.
# Run "python3 make_voices.py voices" to see every voice your account can use.

# Speaking speed for each character: 1.0 is normal, lower is slower.
# A character who is played higher (PITCH_UP) also plays faster, so they get a lower speed here to even it out.
SPEED = {'story': 0.9, 'mama': 1.0, 'baba': 1.0, 'raya': 1.0, 'joylina': 0.85,
         'gabby': 1.0, 'catrat': 0.95, 'pandy': 0.79, 'mercat': 0.89, 'cakey': 0.84,
         'kittyfairy': 0.95, 'pillowcat': 0.9,
  'doozie': 1.0,
  'puggie': 1.0,
  'creampup': 0.95,
  'boxpup': 0.95,
  'dreampup': 0.95}

# ElevenLabs has no pitch setting, so the game plays these characters' clips a
# little faster, which also makes them higher. 3 semitones = about 19% faster.
# Change it and run "python3 make_voices.py game" again; no credits needed.
PITCH_UP = {'joylina': 3, 'pandy': 4, 'mercat': 2, 'cakey': 5, 'kittyfairy': 3, 'pillowcat': 2,
            'doozie': 3, 'puggie': 2, 'creampup': 3, 'boxpup': 3, 'dreampup': 2}

# eleven_multilingual_v2 is ElevenLabs' default and steadiest model.
# eleven_v4 is its newest and most expressive, at the same price per character.
# eleven_flash_v2_5 costs half as much per character, with plainer voices.
MODEL = 'eleven_multilingual_v2'

# "Raya" is said RYE-uh (like the first two syllables of "Maya"). Voices often
# say it "ree-ya" or "ray-ya" instead. Writing it phonetically as "Rye-uh"
# makes every voice say the common word "rye" followed by "uh", which works on
# the main model and does not depend on phoneme tags (those only work on
# eleven_flash_v2, and are ignored for some voices). Hear the choices with
#   python3 make_voices.py name
# then set RAYA_PICK to the letter that sounds right and run: redo raya-name
# Each way is (what the voice is sent, model). None means the main MODEL below.
RAYA_WAYS = {
    'A': ('Rye-uh', None),
    'B': ('Ryeuh', None),
    'C': ('Rye-ah', None),
    'D': ('<phoneme alphabet="cmu-arpabet" ph="R AY1 AH0">Raya</phoneme>', 'eleven_flash_v2'),
    'E': ('/ˈraɪə/', 'eleven_v4'),
}
# One letter for every voice, or a dict to choose for one voice only, e.g.
# RAYA_PICK = {'joylina': 'B'}  (voices not listed use 'A').
# The narrator (story) says "Rye-uh" as "rai-oh", so it uses the phoneme tag.
RAYA_PICK = {'story': 'D', 'doozie': 'A', 'puggie': 'D', 'creampup': 'D', 'boxpup': 'A', 'dreampup': 'D'}
NAME_TEST = 'Good job, Raya! You did it.'

OUTPUT_FORMAT = 'mp3_44100_128'   # standard MP3, allowed on the free plan
# ------------------------------------------------------------------------

API = os.environ.get('ELEVENLABS_BASE_URL', 'https://api.elevenlabs.io')
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE_IDS = ['story-005', 'mama-048', 'baba-085', 'raya-007', 'joylina-131']  # each says Raya or is a full sentence
SAMPLE_TEXT = {'gabby': 'Welcome to the dollhouse!', 'catrat': 'I love to paint.', 'pandy': 'I have lots of toys.',
               'mercat': 'I am swimming in my pool.', 'cakey': 'I am baking yummy treats.',
               'kittyfairy': 'Hello! I am the little garden fairy.',
               'pillowcat': 'Yawn... hello! I am the rainbow pillow cat.',
               'dreampup': 'Fluff, fluff! I am DreamPup, the boss of bedtime!'}


class OutOfCredits(Exception):
    pass


def key():
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k:
        sys.exit('Set your key first (it stays in this terminal only):\n'
                 '  macOS/Linux:  export ELEVENLABS_API_KEY=your_key_here\n'
                 '  Windows:      set ELEVENLABS_API_KEY=your_key_here')
    return k


def call(method, path, body=None, query=None, tries=5):
    url = API + path + ('?' + urllib.parse.urlencode(query) if query else '')
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method, headers={
            'xi-api-key': key(), 'Content-Type': 'application/json', 'Accept': '*/*'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode('utf-8', 'replace')[:400]
            if e.code == 401 and 'quota' in detail.lower():
                raise OutOfCredits(detail)
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                wait = 5 * (attempt + 1)
                print(f'  busy ({e.code}), waiting {wait}s...')
                time.sleep(wait)
                continue
            sys.exit(f'ElevenLabs said {e.code}: {detail}')
        except urllib.error.URLError as e:
            if attempt < tries - 1:
                time.sleep(5)
                continue
            sys.exit(f'Could not reach ElevenLabs: {e.reason}\n'
                     '(On a Mac with Python from python.org, run "Install Certificates.command" once.)')


def load_lines():
    with open(os.path.join(HERE, 'lines.json'), encoding='utf-8') as f:
        lines = json.load(f)
    for ln in lines:
        ln['tts'] = ln.get('tts') or ln['say']  # a line may respell a word just for the voice
        if 'Raya' in ln['tts']:
            pick = RAYA_PICK.get(ln['voice'], 'A') if isinstance(RAYA_PICK, dict) else RAYA_PICK
            say_name(ln, pick)
    return lines


def say_name(ln, way):
    if way not in RAYA_WAYS:
        sys.exit(f'Unknown RAYA_PICK "{way}"; choose one of: ' + ', '.join(RAYA_WAYS))
    text, model = RAYA_WAYS[way]
    ln['tts'] = ln.get('tts', ln['say']).replace('Raya', text)
    if model:
        ln['tts_model'] = model
    else:
        ln.pop('tts_model', None)


def all_voices():
    voices, token = [], None
    while True:
        q = {'page_size': 100}
        if token:
            q['next_page_token'] = token
        page = json.loads(call('GET', '/v2/voices', query=q))
        voices += page.get('voices', [])
        token = page.get('next_page_token')
        if not page.get('has_more') or not token:
            return voices


def resolve_voices():
    ids = {}
    looks_like_id = lambda v: len(v) == 20 and v.isalnum()
    by_name = None
    for who, v in VOICES.items():
        if looks_like_id(v):
            ids[who] = v
            continue
        if by_name is None:
            by_name = {x['name'].lower(): x['voice_id'] for x in all_voices()}
        if v.lower() not in by_name:
            sys.exit(f'No voice named "{v}" for {who}. Run: python3 make_voices.py voices')
        ids[who] = by_name[v.lower()]
    return ids


def credits_left():
    try:
        s = json.loads(call('GET', '/v1/user/subscription'))
        return s['character_limit'] - s['character_count']
    except (SystemExit, Exception):
        return None  # some keys can't read usage; carry on without the check


MANIFEST = os.path.join(HERE, 'audio_texts.json')


def load_manifest():
    if not os.path.exists(MANIFEST):
        return {}
    with open(MANIFEST, encoding='utf-8') as f:
        return json.load(f)


def remember(line):
    """Record which words an audio file says, so the game never plays a stale clip."""
    data = load_manifest()
    entry = {'voice': line['voice'], 'text': line['text']}
    if line.get('tts', line['text']) != line['text']:
        entry['tts'] = line['tts']  # e.g. "Rye-uh" for Raya
    data[line['id']] = entry
    with open(MANIFEST, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)


def is_stale(line, manifest):
    old = manifest.get(line['id'])
    if old is None:
        return False
    if old.get('voice') != line['voice'] or old.get('text') != line['text']:
        return True
    spoken = line.get('tts', line['say'])
    if 'tts' in old:
        return old['tts'] != spoken
    # Older manifests only stored the display text. Lines that respell a word
    # (like Raya -> Rye-uh) need remaking when that spelling changes.
    return spoken != line['say']


def make(line, voice_id, model, folder):
    path = os.path.join(folder, line['id'] + '.mp3')
    audio = call('POST', '/v1/text-to-speech/' + voice_id,
                 body=dict({'text': line.get('tts', line['say']),
                            'model_id': line.get('tts_model', model)},
                           **({'voice_settings': {'speed': SPEED[line['voice']]}}
                              if SPEED.get(line['voice'], 1.0) != 1.0 else {})),
                 query={'output_format': OUTPUT_FORMAT})
    tmp = path + '.part'
    with open(tmp, 'wb') as f:
        f.write(audio)
    os.replace(tmp, path)  # a file only counts as made once it's complete
    if os.path.abspath(folder) == os.path.join(HERE, 'audio'):
        remember(line)


def run(lines, folder, model, ask=True, redo=False):
    os.makedirs(folder, exist_ok=True)
    todo = lines if redo else [ln for ln in lines if not os.path.exists(os.path.join(folder, ln['id'] + '.mp3'))]
    if not todo:
        print(f'All {len(lines)} lines are already in {os.path.basename(folder)}/. Nothing to do.')
        return
    need = sum(len(ln.get('tts', ln['say'])) for ln in todo)
    models = []
    for ln in todo:
        m = ln.get('tts_model', model)
        if m not in models:
            models.append(m)
    left = credits_left()
    print(f'{len(todo)} lines to make ({need:,} characters) with {" and ".join(models)}.')
    if left is not None:
        print(f'Your account has {left:,} characters left this month.')
        if need > left:
            print('That is not enough for all of them. It will make what it can and stop;\n'
                  'run the same command again after your credits refresh.')
    if ask and sys.stdin.isatty() and input('Go ahead? [y/N] ').strip().lower() != 'y':
        return
    ids = resolve_voices()
    done = 0
    try:
        for ln in todo:
            make(ln, ids[ln['voice']], model, folder)
            done += 1
            print(f'  {ln["id"]}  {ln["say"]}')
    except OutOfCredits:
        print('\nOut of credits for now. Everything made so far is saved.')
    except KeyboardInterrupt:
        print('\nStopped. Everything made so far is saved.')
    left_over = len(todo) - done
    print(f'\nMade {done} lines.' + (f' {left_over} still to make; run the same command again later.'
                                     if left_over else ' All done!'))


def build_game(lines):
    import base64
    tpl_path = os.path.join(HERE, 'game-template.html')
    with open(tpl_path, encoding='utf-8') as f:
        html = f.read()
    a, b = '/*VOICE_DATA*/', '/*END_VOICE_DATA*/'
    i, j = html.index(a) + len(a), html.index(b)
    clips = json.loads(html[i:j])
    rates, made, missing = {}, 0, []
    manifest = load_manifest()
    stale = []
    for ln in lines:
        p = os.path.join(HERE, 'audio', ln['id'] + '.mp3')
        if not (os.path.exists(p) and os.path.getsize(p) > 1000):
            missing.append(ln['id'])  # keeps the game's earlier voice for this line
            continue
        if manifest and (is_stale(ln, manifest) or ln['id'] not in manifest):
            # The audio file says different words (for example an old friend's
            # name) or was recorded with an old spelling of "Raya". Skip it so
            # the game uses the browser voice instead.
            stale.append(ln['id'])
            continue
        key = ln['voice'] + '|' + ln['text']
        with open(p, 'rb') as f:
            clips[key] = base64.b64encode(f.read()).decode()
        if PITCH_UP.get(ln['voice']):
            rates[key] = round(2 ** (PITCH_UP[ln['voice']] / 12), 4)
        made += 1
    html = html[:i] + json.dumps(clips, separators=(',', ':')).replace('</', '<\\/') + html[j:]
    r = '/*VOICE_RATE*/{}/*END_VOICE_RATE*/'
    if r in html:
        html = html.replace(r, '/*VOICE_RATE*/' + json.dumps(rates, separators=(',', ':')) + '/*END_VOICE_RATE*/')
    out = os.path.join(HERE, 'Rayas-Garden-Day.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    # Give the offline service worker a fresh cache name so installed tablets
    # pick up this new build the next time they open the game online.
    sw_path = os.path.join(HERE, 'sw.js')
    if os.path.exists(sw_path):
        import hashlib, re
        digest = hashlib.sha256(html.encode('utf-8')).hexdigest()[:12]
        with open(sw_path, encoding='utf-8') as f:
            sw = f.read()
        sw_new = re.sub(r"const CACHE = '[^']*';", f"const CACHE = 'raya-garden-{digest}';", sw, count=1)
        if sw_new != sw:
            with open(sw_path, 'w', encoding='utf-8') as f:
                f.write(sw_new)
    print(f'Put {made} ElevenLabs lines into the game ({len(html) / 1e6:.1f} MB).')
    if stale:
        print(f'{len(stale)} lines have old audio with different words or pronunciation and use the computer voice.')
        print('  Make them again with: python3 make_voices.py redo stale')
    if missing:
        print(f'{len(missing)} lines have no audio yet and use the computer voice.')
    print('Open Rayas-Garden-Day.html in your browser. It works with no internet.')


def main():
    args = sys.argv[1:]
    model, ask = MODEL, True
    if '--model' in args:
        i = args.index('--model'); model = args[i + 1]; del args[i:i + 2]
    if '--yes' in args:
        args.remove('--yes'); ask = False
    cmd = args[0] if args else ''
    if cmd in ('voices', 'sample', 'all', 'redo', 'name'):
        key()
    lines = load_lines()

    if cmd == 'game':
        build_game(lines)
    elif cmd == 'count':
        todo = [ln for ln in lines if not os.path.exists(os.path.join(HERE, 'audio', ln['id'] + '.mp3'))]
        by = {}
        for ln in todo:
            by[ln['voice']] = by.get(ln['voice'], 0) + len(ln['say'])
        print(f'{len(todo)} lines still to make, {sum(by.values()):,} characters.')
        for w, n in by.items():
            print(f'  {w:<10} {n:,}')
    elif cmd == 'voices':
        for v in sorted(all_voices(), key=lambda x: x['name'].lower()):
            lab = v.get('labels') or {}
            desc = ', '.join(str(lab[k]) for k in ('gender', 'age', 'accent', 'descriptive', 'description') if lab.get(k))
            print(f'{v["voice_id"]}  {v["name"]:<28} {desc}')
    elif cmd == 'sample':  # always remakes, so you can try new settings
        who = args[1:] or list(VOICES)
        pick = [ln for ln in lines if ln['id'] in SAMPLE_IDS and ln['voice'] in who]
        for w in who:  # characters with no set sample line use their greeting
            if not any(ln['voice'] == w for ln in pick):
                pick += [ln for ln in lines if ln['voice'] == w and ln['text'] == SAMPLE_TEXT.get(w)][:1] \
                        or [ln for ln in lines if ln['voice'] == w][:1]
        run(pick, os.path.join(HERE, 'samples', model), model, ask, redo=True)
        print('Listen in the samples folder. Change VOICES, MODEL or RAYA_PICK at the top and run sample again.')
    elif cmd == 'name':  # one short test line per way of writing Raya, for each voice that says it
        who = args[1:] or [w for w in VOICES if any(ln['voice'] == w and 'Raya' in ln['say'] for ln in lines)]
        bad = [w for w in who if w not in VOICES]
        if bad:
            sys.exit('Unknown character: ' + ', '.join(bad))
        pick = []
        for way in RAYA_WAYS:
            for w in who:
                ln = {'id': f'{way}-{w}', 'voice': w, 'say': f'[{way}] {NAME_TEST}', 'text': NAME_TEST}
                say_name(ln, way)
                ln['tts'] = ln['tts'].replace(f'[{way}] ', '')
                pick.append(ln)
        run(pick, os.path.join(HERE, 'samples', 'raya-name'), model, ask, redo=True)
        print('Listen in samples/raya-name: A-story.mp3 is way A in the narrator voice, and so on.')
        print("Set RAYA_PICK at the top of this file to the best letter (or a dict like {'joylina': 'B'}),")
        print('then: python3 make_voices.py redo raya-name')
    elif cmd == 'all':
        run(lines, os.path.join(HERE, 'audio'), model, ask)
    elif cmd == 'redo' and len(args) > 1:
        wanted = args[1:]
        # each word can be a line id (raya-007), a character (story), raya-name
        # (every line that says Raya) or letter-a (spelled words with the letter A)
        known = {ln['id'] for ln in lines}
        bad = [w for w in wanted if w not in known and w not in VOICES and w not in ('raya-name', 'letter-a', 'stale')]
        if bad:
            sys.exit('Unknown line id: ' + ', '.join(bad) + ' (ids are in lines.json)')
        manifest = load_manifest()
        def has_audio(ln):
            p = os.path.join(HERE, 'audio', ln['id'] + '.mp3')
            return os.path.exists(p) and os.path.getsize(p) > 1000
        def stale(ln):
            return has_audio(ln) and (ln['id'] not in manifest or is_stale(ln, manifest))
        pick = [ln for ln in lines if ln['id'] in wanted or ln['voice'] in wanted
                or ('raya-name' in wanted and 'Raya' in ln['text'])
                or ('stale' in wanted and stale(ln))
                or (ln.get('fix') in wanted)]
        run(pick, os.path.join(HERE, 'audio'), model, ask, redo=True)  # old file is replaced only once the new one arrives
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
