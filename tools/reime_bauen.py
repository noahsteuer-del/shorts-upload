"""Baut docs/reime.txt: Wort, Lautschrift, Häufigkeit. Lautschrift: ein Zeichen pro Laut, ' vor betontem Vokal.

Braucht: apt install espeak-ng wngerman wamerican hunspell-de-de, pip install wordfreq
Aufruf:  python3 tools/reime_bauen.py
"""
import ctypes as C, pathlib, re
from wordfreq import zipf_frequency as zipf

lib = C.CDLL('libespeak-ng.so.1')
lib.espeak_Initialize(2, 0, None, 0)
lib.espeak_TextToPhonemes.restype = C.c_char_p

# Im Deutschen gebräuchlich, aber englisch ausgesprochen
ANGLIZISMEN = '''Action After Airbag Album:- Baby Backstage Background Bag Ballin Band:- Bang Bar:- Battle Beat Beats Beef Bitch Bitches Blunt Boss Bounce Boy Boys
Brain Break Bro Bros Business Buzz Call Camp Cap Cash Champ Champion Chance:- Chart Charts Chat Check checken:tS'Ek@n Chill chillen:tS'Il@n chillt:tS'Ilt Clean Clown Club:- Coach Code Cool Crack
Crew Crime Cruisen:kr'uz@n Cup Cut Dance Date Dates Deal Dealer Deals Dope Down Drip Drive Drop Drugs Drums Fake Fame Fan Fans Fashion Fast:- Feature Features Feed Feedback Feeling Fight Fire Flash
Flashback Flex flexen:fl'Eks@n Flow Flows Freak Freaks Freestyle Fresh Game Gamer Gang Gangs Gangster Ghetto Ghost Girl Girls Goal Gym Haze Hate Hater Highlight High Hit:- Hits Homie Homies Hood Hoodie Hook Hype
Insider Jackpot Jackett:- Job Jobs Joint Joints Joke Kick Kicks Killer King Label Level Life Lifestyle Like Likes Limit:- Line Lines Live Lockdown Loop Loser Loyal:- Mainstream Match Mic
Mindset Mix:- Money Mood Move Moves Nice Okay Online Outfit Outlaw Party Peace Peak Player Playlist Plug Post:- Producer Punch Punchline Rap Rapper Rappers Real:- Remix Respect:- Rhyme Rhymes Ride Roadtrip Rolex:r'olEks
Sample Scene:- Score Screen Set Shit Shop Shot Shots Show Shows Skill Skills Skit Slang Smart Smoke Snack Snacks Snare Sneaker Snitch Soul Sound Sounds Speed Spotlight Squad Stage Star:- Story
Storys:st'oris Stream Streams Street Streets Stress:- Studio:- Style Styles Swag Sweatshirt Tape Tapes Team Teams Trap Trapper Track Tracks Trailer Trend:- Trick:- Trip Trips Trouble T-Shirt:t'iS'6rt Update Vibe Vibes Video:-
Weed Weekend Wifi Winner Workflow'''.split()
SLANG = '''Digga:d'Ig6 Digger:d'Ig6 Brudi:br'udi Bruda:br'ud6 Alter:'alt6 Para:p'ar6 Baba:b'ab6 Babo:b'abo Cousin:kuz'EN Dicka:d'Ik6 Chaya:x'aj6 Habibi:hab'ibi Lan:l'An Wallah:v'ala Yallah:j'ala Moruk:m'orUk
Kanacke:- Bre:br'E Ehrenmann:'er@nm'an Benz:b'Ents Mercedes:mErts'ed@s Benzer:b'Ents6 Lambo:l'ambo Ferrari:fEr'Ari Rari:r'Ari Gucci:g'utSi Prada:pr'Ad6 Louis:l'ui Versace:vErs'AtS@ Nike:n'1ki Adidas:'adidas Jordans:dZ'Ord@ns
Knete:kn'et@ Patte:p'at@ Batzen:b'ats@n Kies:k'is Moneten:mon'et@n Lila:l'il6 Kush:k'US Ott:'Ot Hase:h'Az@ Cypher:s'1f6 Bars:b'Ars Hustle:h'as@l Hustler:h'asl6 Lowkey:l'ok'i Brudis:br'udis Ghettos:g'Etos'''.split()
# herabwürdigende Bezeichnungen schlägt der Finder nicht vor
SPERRE = re.compile(r'^(nigg|neger|kanak|zigeuner|schwuchtel|faggot|fag$|fags$|kike|spic$|spics$|chink|judensau|untermensch|tranny|trannies|retard|coon|gook|wetback)', re.I)

GENAU = {'Weg': "v'ek"}

LAUTE = {'a':'a','ɑː':'A','ɑ':'a','aː':'A','ɛ':'E','ɛː':'e','eː':'e','e':'e','ɪ':'I','iː':'i','i':'i','ɔ':'O','ɔː':'O','oː':'o','o':'o','ʊ':'U','uː':'u','u':'u','ʏ':'Y','y':'Y','yː':'y','œ':'Q','øː':'q','ø':'q',
 'aɪ':'1','aʊ':'2','ɔø':'3','ɔʏ':'3','ɔɪ':'3','ə':'@','ɜ':'6','ɚ':'6','ɐ':'@','æ':'E','ʌ':'a','ɜː':'Qr','eɪ':'e','oʊ':'o','aɪɚ':'16','aʊɚ':'26','aɪə':'1@','iə':'i@','ᵻ':'I','əl':'@l','n̩':'@n','l̩':'@l','ɪə':'I6','ɒ':'O','ɔ̃':'ON','ɑ̃':'aN','ɛ̃':'EN','œ̃':'QN','aɪʊ':'1U','ææ':'E','ɛɹ':'Er','ɑːɹ':'Ar','oːɹ':'or','ɔːɹ':'or','ʊɹ':'ur','ɪɹ':'ir',
 'ts':'ts','tʃ':'tS','dʒ':'dZ','pf':'pf','θ':'s','ð':'z','ʃ':'S','ʒ':'Z','ç':'C','x':'x','ŋ':'N','ɾ':'r','ɹ':'r','r':'r','ʁ':'r','w':'v','ɡ':'g','ʔ':'','??':'','1':'','ɛɪ':'e','ɬ':'l','ɫ':'l','ɲ':'nj','j':'j','h':'h','β':'v','ks':'ks'}
for c in 'pbtdkfvszmnl': LAUTE[c] = c
VOKALE = set('aAEeIiOoUuYyQq123@6')
unbekannt = {}

def laute(w, sprache):
    b = C.create_string_buffer(w.encode()); p = C.c_void_p(C.addressof(b)); roh = []
    while p.value: roh.append((lib.espeak_TextToPhonemes(C.byref(p), 1, (ord('_') << 8) | 2) or b'').decode())
    if len(roh) != 1 or '(' in roh[0] or ' ' in roh[0].strip(): return ''      # Buchstabiertes, Sprachwechsel
    aus = []; ph = [x for x in roh[0].strip().split('_') if x]
    for i, x in enumerate(ph):
        ton = 'ˈ' in x or 'ˌ' in x; x = x.replace('ˈ', '').replace('ˌ', '')
        if sprache == 'en':
            danach = ph[i+1] if i+1 < len(ph) else ''
            if x == 'ɾ': x = 't'
            if x == 'ɑː' and danach != 'ɹ' and 'o' in w.lower(): x = 'ɒ'
            if x in ('ɔː', 'ɔ') and danach == 'ɹ': x = 'oː'
        if x not in LAUTE:
            unbekannt.setdefault((sprache, x), w); return ''
        z = LAUTE[x]; aus.append(("'" if ton and z and z[0] in VOKALE else '') + z)
    s = ''.join(aus)
    if s.endswith('A') and not s.endswith("'A"): s = s[:-1] + '6'                # Mama, Digga
    return s if VOKALE & set(s) else ''

def stimme(v): lib.espeak_SetVoiceByName(v.encode())
def ziffer(z): return max(0, min(25, round((z - 1.5) * 5)))
zeilen, extra = [], {}

stimme('en-us')
for e in ANGLIZISMEN + SLANG:
    w, _, l = e.partition(':')
    if l == '-': continue                                                       # wird normal deutsch gesprochen
    l = l or laute(w, 'en')
    if l: extra[w.lower()] = (w, l, ziffer(max(zipf(w, 'de'), 3.3)))
zeilen += [('b',) + e for e in extra.values()]

stimme('de')
woerter = {}
# die Wortliste nennt nur 'liebe', das Wörterbuch kennt auch 'Liebe'
nomen = {m for m in re.findall(r'^([A-ZÄÖÜ][a-zäöüß]+)(?:/|$)', pathlib.Path('/usr/share/hunspell/de_DE.dic').read_text('latin-1' if b'ISO8859' in pathlib.Path('/usr/share/hunspell/de_DE.aff').read_bytes()[:3000] else 'utf-8'), re.M)}
liste = pathlib.Path('/usr/share/dict/ngerman').read_text().split()
klein = {w for w in liste if w[0].islower()}
for w in liste + sorted(n for n in nomen if n.lower() in klein):
    if len(w) < 2 or not re.fullmatch(r'[A-Za-zÄÖÜäöüßéè]+', w) or w[1:] != w[1:].lower() or w.lower() in extra or SPERRE.match(w): continue
    z = zipf(w, 'de')
    if z < 2.1: continue
    l = GENAU.get(w) or laute(w, 'de')
    if l and ((w.lower(), l) not in woerter or w[0].isupper()): woerter[w.lower(), l] = w
zeilen += [('d', w, l, ziffer(zipf(w, 'de'))) for (_, l), w in woerter.items()]

stimme('en-us')
for w in pathlib.Path('/usr/share/dict/american-english').read_text().split():
    if not re.fullmatch(r'[a-z]{2,}', w) or w in extra or SPERRE.match(w) or zipf(w, 'en') < 2.9: continue
    l = laute(w, 'en')
    if l: zeilen.append(('e', w, l, ziffer(zipf(w, 'en'))))

ziel = pathlib.Path(__file__).parent.parent / 'docs/reime.txt'
aus = []
for s in 'bde':
    aus.append('#' + s)
    aus += [f'{w}\t{l}\t{chr(97+z)}' for t, w, l, z in sorted(zeilen, key=lambda x: (-x[3], x[1])) if t == s]
ziel.write_text('\n'.join(aus) + '\n')
print({s: sum(t == s for t, *_ in zeilen) for s in 'bde'}, ziel.stat().st_size, 'Byte'); print('unbekannte Laute', unbekannt)
