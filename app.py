from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import re, requests, os, json, urllib.request

app = Flask(__name__)

TOKEN = "ju8mlzbbuff8w1zn"
INSTANCE = "190192"
ADMIN_NUM = "256794685901"
MASTER = "MUTABAZI196"
URL = f"https://api.ultramsg.com/{INSTANCE}/messages/chat"
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")

paid_users = {}
msg_count = {}
used_tx = set()
user_lang = {}

PLANS = {
    "DAY": {"price": 500, "days": 1, "msgs": 60},
    "WEEK": {"price": 2500, "days": 7, "msgs": 60},
    "MONTH": {"price": 5000, "days": 30, "msgs": 60},
    "INST": {"price": 10000, "days": 365, "msgs": 999999},
}

def send_whatsapp(to, text):
    try: requests.post(URL, data={"token": TOKEN, "to": to, "body": text}, timeout=10)
    except: pass

def normalize_phone(p):
    p = re.sub(r'\D', '', str(p))
    if p.startswith("0"): p = "256" + p[1:]
    if len(p) == 9: p = "256" + p
    return p

def is_paid(phone):
    return phone in paid_users and paid_users[phone] > datetime.now()

def ask_big_brain(text, lang="run"):
    if not GEMINI_KEY:
        return None
    lang_names = {
        "run": "Runyankore ONLY. Do not mix English. Answer ONLY in Runyankore.",
        "ruk": "Rukiga ONLY. Do not mix Runyankore or English. Answer ONLY in Rukiga.",
        "en": "English ONLY. Do not mix other languages.",
        "sw": "Swahili ONLY. Do not mix other languages.",
        "lug": "Luganda ONLY. Do not mix other languages."
    }
    lang_instruction = lang_names.get(lang, lang_names["run"])
    prompt = f"""You are Runyankore-Rukiga AI, a helpful assistant for Uganda.
Rules:
1. {lang_instruction}
2. Be short, simple, friendly. Max 3 sentences.
3. Use simple words for village people.
4. Never mix languages unless user asks to translate.
5. If user asks to TRANSLATE, give translation only.
6. Be clean, no bad words, no politics.
7. If you don't know, say so in that language.
User says: {text}
Answer:"""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={GEMINI_KEY}"
        data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
            answer = result["candidates"][0]["content"]["parts"][0]["text"]
            return answer.strip()[:800]
    except Exception as e:
        print("Gemini error:", e)
        return None

DICTIONARY = {
    "agandi": "Agandi sebo? = How are you, sir? [DICTIONARY]",
    "hello": "Agandi [DICTIONARY]", "how are you": "Agandi sebo? / Oli otya? [DICTIONARY]",
    "children": "Abaana [DICTIONARY]", "cow": "Ente - cattle kept for milk or beef [DICTIONARY]",
    "cattle": "Ente [DICTIONARY]", "chair": "Entebe [DICTIONARY]",
    "idea": "Enteekateeka - one's opinions and ideas [DICTIONARY]",
    "proverb": "Enfumu - condensed saying with hidden rich meaning [DICTIONARY]",
    "phone": "Esimu - telephone [DICTIONARY]", "telephone": "Esimu [DICTIONARY]",
    "drum": "Engoma [DICTIONARY]", "music": "Endongo - music, pleasant sound [DICTIONARY]",
    "gold": "Zaabu [DICTIONARY]", "grandmother": "Kaaka [DICTIONARY]",
    "grace": "Eneema - God's mercy and favour [DICTIONARY]",
    "food": "Endyaga - food [DICTIONARY]", "disease": "Endwara [DICTIONARY]",
    "war": "Endwano - wars or conflicts [DICTIONARY]", "face": "Ahamaisho [DICTIONARY]",
    "between": "Ahagati [DICTIONARY]", "because": "Ahabw'okuba [DICTIONARY]",
    "two": "Ibiri [DICTIONARY]", "three": "Ishatu [DICTIONARY]", "four": "Ina [DICTIONARY]",
    "five": "Itaano [DICTIONARY]", "ten": "Ikumi [DICTIONARY]", "hundred": "Igana [DICTIONARY]",
    "go": "Irooko [DICTIONARY]", "we": "Itwe [DICTIONARY]", "you": "Iwe / Imwe [DICTIONARY]",
    "father": "Ishe [DICTIONARY]", "grandfather": "Ishenkuru [DICTIONARY]",
    "hand": "Engaro [DICTIONARY]", "shield": "Engabo [DICTIONARY]",
    "leopard": "Engwe [DICTIONARY]", "gorilla": "Engagi [DICTIONARY]",
    "plate": "Esohaani [DICTIONARY]", "store": "Esitooha [DICTIONARY]",
    "lamp": "Etaara [DICTIONARY]", "mosquito": "Esiri [DICTIONARY]",
}

EXTRA_300 = {
    "business": "Obushubuzi", "customer": "Omuguzi", "money": "Empiya / Sente",
    "profit": "Amagara", "loss": "Okufiirwa", "shop": "Eduuka", "market": "Akatale",
    "price": "Ebeeyi", "cheap": "Ekiguse", "expensive": "Ekihango", "discount": "Okugabanya ebeeyi",
    "debt": "Eibanja", "loan": "Okwewola", "pay": "Okuliha", "salary": "Omushahara",
    "work": "Omurimo", "job": "Akazi", "boss": "Mukuru", "worker": "Omukozi",
    "farmer": "Omuhingi", "farm": "Omusiri", "milk": "Amate", "water": "Amaizi",
    "sell": "Okuguza", "buy": "Okugura", "contract": "Endagaano", "meeting": "Okuhigaanira",
    "plan": "Enteekateeka", "success": "Okusingura", "capital": "Entandikiro",
    "bank": "Banka", "account": "Akawunti", "receipt": "Risiti", "delivery": "Okutwara",
    "quality": "Obutungi", "trust": "Okwesiga", "hard work": "Okukora n'amaani",
    "patience": "Okugumisiriza", "opportunity": "Omugisha", "growth": "Okukura",
    "rich": "Omugagga", "poor": "Omworo", "help": "Obuyonzi",
    "partner": "Munywani w'obushubuzi", "tomorrow": "Nyenkya", "today": "Erizooba",
    "unity is strength": "Obumwe n'amaani", "together we rise": "Twine hamwe nitukura",
    "patience wins": "Okugumisiriza nikusinza", "respect elders": "Okukwata abakuru",
    "god is good": "Ruhanga ni murungi", "don't give up": "Otagwa aho",
    "family first": "Eka n'etandikiro", "truth sets free": "Amazima nigatugabura",
    "time is money": "Obwire n'empiya", "education is light": "Okushoma n'omushana",
    "fun": "Okushemererwa", "happy": "Omushemererwe", "laugh": "Okuseka", "smile": "Okumwenya",
    "play": "Okuzanya", "dance": "Okuzina", "sing": "Okuyimba", "song": "Orunyimba",
    "party": "Ekivvulu", "game": "Omuzano", "football": "Omupiira", "run": "Okuruka / Okuwiruka",
    "story": "Orugano", "child": "Omwana", "baby": "Akaana", "friend": "Munywani",
    "love": "Okukunda", "beautiful": "Omunyakarungi", "sweet": "Omunyereere",
    "sun": "Eizooba", "moon": "Omwezi", "star": "Enyota", "rain": "Enjura",
    "flower": "Eishaka", "bird": "Ekinyonyi", "dog": "Embwa", "cat": "Enjangu",
    "monkey": "Enkobe", "elephant": "Enjovu", "lion": "Empisi", "chicken": "Enkoko",
    "banana": "Ebitokye", "mango": "Emiyembe", "tea": "Chai", "coffee": "Kawa",
    "joke": "Enkoko ekaraba omuhanda habwaki? Kugura ebitokye! | Embuzi yariire homework yangye!",
    "funny": "Omushekesheshe - You are funny!",
    "prediction": "Erizooba oza kuseka - Today you will smile. Empiya nizeiija - Money is coming.",
    "blessing": "Omugisha - Ruhanga aza kuiha - God will provide",
    "good news": "Amakuru marungi nigaija - Good news is coming",
    "you will succeed": "Oza kusingura", "your business will grow": "Obushubuzi bwawe buza kukura",
    "peace is coming": "Obusingye nibuija", "health is coming": "Amagara nigaija",
    "keep going": "Guma n'okugenda", "don't fear": "Otitiina", "be strong": "Ba ow'amaani",
    "god is with you": "Ruhanga ari naawe",
}

RUKIGA_DICT = {
    "how are you": "Agandi? Oli ota?", "thank you": "Webale / Oyebare",
    "food": "Ebyokurya", "water": "Amazi", "come here": "Yija hano",
    "child": "Omwana", "cow": "Ente", "money": "Empiya / Sente",
    "love": "Okukunda", "good morning": "Agandi, oreire ota?",
    "goodbye": "Oraleeba", "friend": "Munywani", "mother": "Nyina",
    "father": "Taata", "house": "Enju", "school": "Eshomero",
    "work": "Omurimo", "business": "Obushubuzi", "market": "Akatale",
    "shop": "Eduuka", "phone": "Esimu", "song": "Orunyimba",
    "sing": "Okuyimba", "dance": "Okuzina", "laugh": "Okuseka",
    "happy": "Oshomerirwe", "beautiful": "Omunyakarungi",
    "god": "Ruhanga", "god is good": "Ruhanga ni murungi",
    "blessing": "Omugisha", "joke": "Orugero - Enkoko ekaraba omuhanda habwaki?",
    "prediction": "Obunagiro - Erizooba oza kuseka",
}

SWAHILI_DICT = {
    "how are you": "Habari yako?", "thank you": "Asante / Asante sana",
    "water": "Maji", "cow": "Ng'ombe", "child": "Mtoto",
    "food": "Chakula", "money": "Pesa", "love": "Upendo",
    "good morning": "Habari za asubuhi?", "goodbye": "Kwaheri",
    "come here": "Njoo hapa", "friend": "Rafiki", "mother": "Mama",
    "father": "Baba", "house": "Nyumba", "school": "Shule",
    "work": "Kazi", "business": "Biashara", "market": "Soko",
    "shop": "Duka", "phone": "Simu", "song": "Wimbo",
    "sing": "Kuimba", "dance": "Kucheza", "laugh": "Kucheka",
    "happy": "Mwenye furaha", "beautiful": "Mzuri",
    "god": "Mungu", "god is good": "Mungu ni mwema",
    "blessing": "Baraka", "joke": "Utani - Mbuzi amekula homework yangu!",
    "prediction": "Utabiri - Leo utatabasamu",
}

LUGANDA_DICT = {
    "how are you": "Oli otya?", "thank you": "Webale nyo",
    "water": "Amazzi", "cow": "Ente", "child": "Omwana",
    "food": "Emmere", "money": "Ssente", "love": "Okwagala",
    "good morning": "Wasuze otya?", "goodbye": "Welaba",
    "come here": "Jja wano", "friend": "Mukwano", "mother": "Maama",
    "father": "Taata", "house": "Ennyumba", "school": "Essomero",
    "work": "Omulimo", "business": "Obusuubuzi", "market": "Akatale",
    "shop": "Eduuka", "phone": "Essimu", "song": "Oluyimba",
    "sing": "Okuyimba", "dance": "Okuzina", "laugh": "Okuseka",
    "happy": "Ossanyuse", "beautiful": "Mulungi",
    "god": "Katonda", "god is good": "Katonda mulungi",
    "blessing": "Omukisa", "joke": "Olugero - Enkoko lwaki yasala oluguudo? Okugula amatooke!",
    "prediction": "Obunnabbi - Leero ojja kuseka",
}

def make_song(topic, lang="run"):
    topic = topic.lower().strip() or "love"
    if lang == "en":
        return f"""SONG: {topic.upper()} - English

Verse 1:
Hello, hello, how are you?
I am happy, I love you so much
God bless you, God bless you
Today your day will be so good

Chorus:
Let us dance, let us sing, let us laugh together
Unity is strength, we are together
{topic} is a blessing, {topic} is life
Keep going, keep going, don't give up

Tap Listen to hear me SING!"""
    if lang == "sw":
        return f"""SONG: {topic.upper()} - Swahili

Verse 1:
Jambo, jambo, habari yako?
Nina furaha, nakupenda sana
Mungu akubariki, Mungu akubariki
Leo siku yako itakuwa nzuri

Chorus:
Tucheze, tuimbe, tucheke pamoja
Umoja ni nguvu, tuko pamoja
{topic} ni baraka, {topic} ni uzima
Endelea, endelea, usikate tamaa

Tap Listen to hear me SING!"""
    if lang == "lug":
        return f"""SONG: {topic.upper()} - Luganda

Verse 1:
Oli otya? Oli otya?
Nsanyuse, nkwagala nyo
Katonda akukuume, akukuume
Olunaku lwo lube lulungi

Chorus:
Tuzine, tuyimbe, tuseke wamu
Obumu bwe maanyi, tuli wamu
{topic} mukisa, {topic} bulamu
Genda mu maaso, tovaayo

Tap Listen to hear me SING!"""
    if lang == "ruk":
        return f"""SONG: {topic.upper()} - Rukiga

Verse 1:
Agandi, agandi, oli ota?
Nshomerirwe, nkukunda munonga
Ruhanga akugabe omugisha
Erizooba ryawe ribe rirungi

Chorus:
Tuzine, tuyimbe, tuseke hamwe
Obumwe n'amaani, twine hamwe
{topic} ni omugisha, {topic} ni amagara
Tugume, tugume, tutaferwa

Tap Listen to hear me SING!"""
    return f"""SONG: {topic.upper()} - Runyankore

Verse 1:
Agandi, agandi, oli otya?
Nkushemererwa, nkukunda munonga
Ruhanga akugabe omugisha
Erizooba ryawe ribe rirungi

Chorus:
Tuzine, tuyimbe, tuseke hamwe
Obumwe n'amaani, twine hamwe
{topic} ni omugisha, {topic} ni amagara
Tugume, tugume, tutaferwa

Verse 2:
Empiya nizeiija, amagara nigaija
Eka yawe eza kushemererwa
Otagwa aho, guma n'okugenda
Ruhanga ari naawe, ototiina

Tap Listen to hear me SING this!"""

def do_translate(text):
    t = text.lower().strip
