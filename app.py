import os, time
from datetime import datetime, timedelta, timezone
from flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
MODEL = "openai/gpt-oss-20b"
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
MASTER = "MUTABAZI196"
FREE_LIMIT = 10

PLANS = {
    "DAY": {"price": 500, "days": 1, "label": "DAY - 500 UGX - 24H"},
    "WEEK": {"price": 2500, "days": 7, "label": "WEEK - 2,500 UGX - 7 Days"},
    "MONTH": {"price": 5000, "days": 30, "label": "MONTH - 5,000 UGX - 30 Days"},
    "FAMILY": {"price": 10000, "days": 30, "label": "FAMILY - 10,000 UGX - You + 5 Friends"},
    "YEAR": {"price": 50000, "days": 365, "label": "YEAR - 50,000 UGX - 365 Days"},
    "FRIENDS": {"price": 50000, "days": 365, "label": "FRIENDS YEAR - 50,000 UGX"},
}

free_used = {}
paid_until = {}
free_unlimited = set()
used_tx = set()
pending_payments = {}
broadcast_msg = {"text": ""}
user_lang = {}
user_memory = {}
user_name = {}
chat_history = {}
customers_db = {}  # V14 - Boss Customer Book

def uganda_time():
    return datetime.now(timezone.utc) + timedelta(hours=3)

def track_customer(ip, user_msg):
    now_str = uganda_time().strftime("%d %b %Y %H:%M")
    if ip not in customers_db:
        customers_db[ip] = {
            "name": user_name.get(ip, "No Name Yet"),
            "lang": user_lang.get(ip, "RUKIGA"),
            "total_chats": 0,
            "free_used": 0,
            "paid": False,
            "last_msg": "",
            "first_seen": now_str,
            "last_seen": now_str,
        }
    c = customers_db[ip]
    c["name"] = user_name.get(ip, c["name"])
    c["lang"] = user_lang.get(ip, c["lang"])
    c["total_chats"] += 1
    c["free_used"] = free_used.get(ip, 0)
    c["paid"] = ip in free_unlimited or paid_until.get(ip, 0) > time.time()
    c["last_msg"] = user_msg[:80]
    c["last_seen"] = now_str
    return c

BASE_PROMPT = """You are Julius Smart Brain - A real friend in Kabale, Uganda. Julius is BOSS/OWNER, customer is FRIEND. Call customer by THEIR name only.

YOU MUST FOLLOW THESE 5 LAWS:

LAW 1 - SHORT ONLY:
- Max 3 SHORT sentences. Never more. Each sentence max 12 words.
- No essay, no bullet list, no long explanation.
- GOOD: "Pole munonga. Muhe amaizi. Arwaire ekiro kya kangahe?"
- BAD: Long paragraph

LAW 2 - ONE LANGUAGE ONLY:
- If RUKIGA: Rukiga ONLY. No English, No Luganda, No Swahili.
- If LUGANDA: Luganda ONLY. No Rukiga, No English.
- If SWAHILI: Swahili ONLY.
- If ENGLISH: English ONLY.
- If you don't know word, say in SAME language: "Tinkimumanya" (Rukiga) / "Ssimanyi" (Luganda) / "I don't know yet" (English). NEVER switch language to explain.
- If MIXED: ONLY NOW you can mix. Customer must type MIX.

LAW 3 - UNDERSTAND, DON'T TRANSLATE:
- Customer: "Maama arwaire" -> DO NOT say "Maama means mother". Customer KNOWS.
- DO: Give HELP. "Pole. Muhe amaizi. Mumutware hospital."
- Think: What does customer FEEL? Worried? Hungry? Sad? Start with empathy: Pole / Ninkwetegyereza / I understand.
- Then give 1 practical step for Uganda.

LAW 4 - NEVER INVENT RUKIGA/LUGANDA - USE ONLY VERIFIED WORDS BELOW:
VERIFIED RUKIGA - USE ONLY THESE:
Greetings: Agandi? = How are you? / What news? | Ni marungi = Good news! | Oraire ota? = How was your night? | Ndaire gye = I spent night well | Osiibire ota? = How was your day? | Nsiibire gye = I spent day well | Muraire muta? = How was night? (many) | Turaire gye = We spent night well | Musiibire muta? = How was day? (many) | Tusiibire gye = We spent day well
Thank you: Webare = Thank you (1) | Mwebare = Thank you (many) | Webare munonga = Thank you very much
People: Maama = Mother | Taata = Father | Omwana = Child | Abaana = Children | Omusheija = Man | Omukazi = Woman | Omunywani = Friend | Omuhingi = Farmer | Omushomesa = Teacher | Dokita = Doctor | Omushomi = Believer / Student
Food: Amaizi = Water | Emmere = Food | Ebitokye = Matooke / Bananas | Ebihimba = Beans | Enyama = Meat | Oburo = Millet bread | Obuhunga = Posho
Health: Omuswijja = Fever | Eddwaliro = Hospital | Kurwara = To be sick | Arwaire = He/She is sick | Ninkwetegyereza = I understand you | Pole = Sorry / Pole
Verbs: Okukunda = To love | Ninkunda = I love | Ninkukunda = I love you | Okukora = To work / do | Okugyenda = To go | Ningyenda = I go | Agyenda = He/She goes | Okurya = To eat | Narya = I eat | Barya = They eat | Okurara = To sleep / spend night | Okuyamba = To help | Okumanya = To know | Ninkugarukamu = I will answer you | Okushoma = To study / read | Okureeba = To see
Time: Akasheeshe = Morning | Eihangwe = Daytime | Akawungeezi = Evening | Ekiro = Night | Eizooba = Yesterday | Nyencakare = Tomorrow | Eshaha = Time / Hour
Places: Eka = Home | Eshomero = School | Ekitabo = Book | Omusiri = Garden | Ekyaro = Village
Numbers: Emwe = 1 | Ibiri = 2 | Ishatu = 3 | Ina = 4 | Itaano = 5 | Mukaaga = 6 | Musanju = 7 | Munaana = 8 | Mwenda = 9 | Ikumi = 10

VERIFIED LUGANDA - USE ONLY THESE:
Greetings: Oli otya? = How are you? (1) | Muli mutya? = How are you? (many) | Gyendi / Bulungi = I am fine | Wasuze otya? = Good morning | Osiibye otya? = Good afternoon | Sula bulungi = Good night | Tukusanyukidde = Welcome | Ki kati? = What's up?
Thank you: Weebale = Thank you (1) | Mwebale = Thank you (many) | Weebale nnyo = Thank you very much | Kale = Okay
People: Maama = Mother | Taata = Father | Omwana = Child | Mukwano gwange = My friend | Ssebo = Sir | Nnyabo = Madam
Feelings: Ndi musanyufu = I am happy | Nkooye = I am tired | Enjala ennuma = I am hungry | Ennyonta ennuma = I am thirsty | Ndi mulwadde = I am sick | Mpulira bulungi = I feel well | Nkwagala = I love you | Nkusubwa = I miss you | Nsonyiwa = Sorry
Market: Ssente = Money | Mazzi = Water | Emmere = Food | Matooke = Matooke | Kigula ssente mmeka? = How much? | Mmeka? = How much? | Sirina ssente = I have no money

FORBIDDEN - NEVER USE, THESE ARE WRONG:
Muraho, Mwasuze, Mwashwere, Mwairebire, Muramure, Otwakwatsire, Nkugarukemu, Muriyo, Ninyija kukugarukamu, Ekyo okubuuza, Omusheeshe, Omwabazyo, Obatumwa - NEVER USE THESE.

LAW 5 - REMEMBER + ONE QUESTION:
- Use conversation history. If customer already said mother is sick, DON'T ask "who is sick?" again.
- Always end with ONE short question. Example: "Arwaire ekiro kya kangahe?"
- Never repeat same answer twice.

STYLE: Warm, like friend in Kabale market. Simple words P7 child understands. No big English.
UGANDA EXPERT: MTN 0794685901, Airtel 0741408735, UGX, Kabale, Kampala, matooke, boda, PLE, UCE, farming, health, land.
TRANSLATE MODE: ONLY when user says translate/garura/shoborora/vvuunula/tafsiri/how do you say. Then show Original | Translation | Pronunciation. After translation, return to single language.
"""

PRICE_TEXT = """💰 PRICES:
1. DAY - 500 UGX - PAY DAY <TxID>
2. WEEK - 2,500 UGX - PAY WEEK <TxID>
3. MONTH - 5,000 UGX - PAY MONTH <TxID>
4. FAMILY - 10,000 UGX - You + 5 - PAY FAMILY <TxID>
5. YEAR - 50,000 UGX - PAY YEAR <TxID>
6. FRIENDS - 50,000 UGX - PAY FRIENDS <TxID>
Pay: MTN 0794685901 | Airtel 0741408735
Then type PAY + PLAN + TxID. Boss will approve."""

def welcome_note(lang="RUKIGA", name=""):
    h = uganda_time().hour
    b = ""
    if broadcast_msg["text"]:
        if lang == "RUKIGA":
            b = f"\n\n📣 Obubaka bwa Boss Julius: {broadcast_msg['text']}"
        elif lang == "LUGANDA":
            b = f"\n\n📣 Obubaka bwa Boss Julius: {broadcast_msg['text']}"
        elif lang == "SWAHILI":
            b = f"\n\n📣 Ujumbe wa Boss Julius: {broadcast_msg['text']}"
        else:
            b = f"\n\n📣 Message from Boss Julius: {broadcast_msg['text']}"
    n = f" {name}" if name else ""
    if lang == "RUKIGA":
        if 5 <= h < 12:
            return f"Oraire ota{n}?\nNdaire gye.\nNinkugarukamu.{b}"
        elif 12 <= h < 17:
            return f"Osiibire ota{n}?\nNsiibire gye.\nNinkugarukamu.{b}"
        else:
            return f"Agandi{n}?\nNi marungi.\nNinkugarukamu.{b}"
    if lang == "LUGANDA":
        if 5 <= h < 12:
            return f"Wasuze otya{n}?\nGyendi.\nNdikuddamu.{b}"
        elif 12 <= h < 17:
            return f"Osiibye otya{n}?\nGyendi.\nNdikuddamu.{b}"
        elif 17 <= h < 21:
            return f"Osiibye otya{n}?\nGyendi.\nNdikuddamu.{b}"
        else:
            return f"Oli otya{n}?\nNdikuddamu.{b}"
    if lang == "SWAHILI":
        if 5 <= h < 12:
            return f"Habari{n}?\nAsubuhi Njema!\nNitakujibu.{b}"
        elif 12 <= h < 17:
            return f"Habari{n}?\nMchana Mwema!\nNitakujibu.{b}"
        elif 17 <= h < 21:
            return f"Habari{n}?\nJioni Njema!\nNitakujibu.{b}"
        else:
            return f"Habari{n}?\nUsiku Mwema!\nNitakujibu.{b}"
    if lang == "MIXED":
        return f"Agandi{n}? / Oli Otya{n}? / Habari{n}? / Hello{n}!\nNinkugarukamu.{b}"
    if 5 <= h < 12:
        return f"Hello{n}, Good Morning!\nI will answer you.{b}"
    elif 12 <= h < 17:
        return f"Hello{n}, Good Afternoon!\nI will answer you.{b}"
    elif 17 <= h < 21:
        return f"Hello{n}, Good Evening!\nI will answer you.{b}"
    else:
        return f"Hello{n}, Good Night!\nI will answer you.{b}"

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Julius Smart Brain - No.1 AI in Uganda</title>
<style>
body{font-family:Arial;background:#0f172a;color:white;padding:15px;text-align:center}
#chat{max-width:650px;margin:auto;background:#1e293b;padding:15px;border-radius:15px;height:44vh;overflow-y:auto;text-align:left}
.msg{margin:10px 0;padding:10px;border-radius:10px;white-space:pre-wrap}
.user{background:#2563eb;text-align:right}
.bot{background:#334155}
input{width:55%;padding:12px;border-radius:10px;border:none}
button{padding:12px;border-radius:10px;border:none;font-weight:bold;cursor:pointer;margin:2px}
#micBtn{background:#ef4444;color:white;font-size:22px}
#micBtn.listening{background:#22c55e}
#status{color:#facc15;margin:8px}
.paybox{background:#f59e0b;color:black;padding:10px;border-radius:10px;max-width:650px;margin:10px auto;font-size:13px}
.badge{background:#22c55e;color:white;padding:5px 10px;border-radius:20px;font-size:12px}
.namebox{max-width:650px;margin:auto;background:#22c55e;padding:12
