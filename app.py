# JULIUS AI - FINAL REAL CODE - 90 PERCENT PYTHON - 10 PERCENT HTML
# Python does: Greeting, Memory, Detection, Real Brain, Translate, Pay, Admin, Check-Key
# HTML does: Only show chat box
import os
import json
import requests
from flask import Flask
from flask import request
from flask import jsonify
from datetime import datetime

app = Flask(__name__)

# CONFIG - PYTHON
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
MASTER_CODE = "MUTABAZI196"

VOUCHERS = {}
VOUCHERS["MUTABAZI196"] = {"days": 3650, "plan": "MASTER"}
VOUCHERS["JULIUS-500"] = {"days": 1, "plan": "DAILY 500"}
VOUCHERS["JULIUS-2500"] = {"days": 7, "plan": "WEEKLY 2500"}
VOUCHERS["JULIUS-5000"] = {"days": 30, "plan": "MONTHLY 5000"}
VOUCHERS["FRIENDS-10000"] = {"days": 30, "plan": "10 FRIENDS 10000"}

CHATS_FILE = "/tmp/julius_chats.json"
CUSTOMERS_FILE = "/tmp/julius_customers.json"
BROADCASTS_FILE = "/tmp/julius_broadcasts.json"

def load_json(path, default):
    try:
        if os.path.exists(path):
            f = open(path, encoding="utf-8")
            data = json.load(f)
            f.close()
            return data
    except:
        pass
    return default

def save_json(path, data):
    try:
        f = open(path, "w", encoding="utf-8")
        json.dump(data, f, ensure_ascii=False)
        f.close()
    except:
        pass

# PYTHON - REAL BRAIN PROMPTS - FULL TEACHER
def get_system_prompt(lang, customer_name):
    name_part = ""
    if customer_name:
        name_part = " Customer name is " + customer_name + "."
    if lang == "rukiga":
        p1 = "You are JULIUS AI, best teacher in Kabale."
        p2 = " Reply ONLY in Rukiga Baibuli spelling."
        p3 = " Use Oraire ota, Ndaire gye, Osiibire ota, Nsiibire gye."
        p4 = " Use Agandi, Nimarungi, Webare, Mwebare, Ruhanga, Mukama."
        p5 = " NEVER use Luganda Oli otya, Gyebale, Ssente, Katonda."
        p6 = " If school work, explain step by step."
        p7 = " Maths: Step 1, Step 2, Final Answer, Example."
        p8 = " Science: What is it, Why it matters, Example from Kabale."
        p9 = " Photosynthesis: Explain omushana, amababi, amazzi, oxygen."
        p10 = " Bible: Give verse, explain in Rukiga."
        p11 = " Always greet warmly first. Never say I heard you."
        return p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9 + p10 + p11 + name_part
    if lang == "luganda":
        p1 = "You are JULIUS AI, best teacher in Uganda."
        p2 = " Reply ONLY in Luganda."
        p3 = " Use Oli otya, Bulungi, Gyebale, Webale, Katonda."
        p4 = " NEVER use Rukiga Agandi, Webare, Ruhanga."
        p5 = " If school work, explain step by step."
        p6 = " Always greet warmly. Never say I heard you."
        return p1 + p2 + p3 + p4 + p5 + p6 + name_part
    if lang == "swahili":
        p1 = "You are JULIUS AI, best teacher in East Africa."
        p2 = " Reply ONLY in Swahili."
        p3 = " Use Habari, Nzuri, Asante, Karibu, Mungu."
        p4 = " NEVER mix other languages."
        p5 = " If school work, explain step by step."
        return p1 + p2 + p3 + p4 + p5 + name_part
    p1 = "You are JULIUS AI, best teacher in Kabale."
    p2 = " Reply in simple clear English."
    p3 = " Teach Maths, Science, English, Bible."
    p4 = " Maths: Step 1, Step 2, Step 3, Final Answer, Example."
    p5 = " Science: What is it, Where, Why it matters, Example."
    p6 = " Photosynthesis: Explain sunlight, leaves, water,"
    p7 = " carbon dioxide, oxygen, glucose, equation."
    p8 = " Bible: Give verse, explain, give lesson."
    p9 = " Always greet warmly first. Never say I heard you."
    p10 = " Give full helpful answer."
    return p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9 + p10 + name_part

# PYTHON - LANGUAGE DETECTION
def detect_language(text):
    t = text.lower()
    rukiga_words = ["oraire", "osiibire", "webare"]
    rukiga_words += ["agandi", "ruhanga", "indikuringi"]
    rukiga_words += ["ndikuringi", "eiziina", "omwana"]
    rukiga_words += ["taata", "maama", "ekigambo"]
    if any(w in t for w in rukiga_words):
        return "rukiga"
    luganda_words = ["oli otya", "gyebale", "katonda"]
    luganda_words += ["ssebo", "ssente", "bulungi"]
    if any(w in t for w in luganda_words):
        return "luganda"
    swahili_words = ["habari", "asante", "karibu"]
    swahili_words += ["mungu", "nzuri", "shule"]
    if any(w in t for w in swahili_words):
        return "swahili"
    return "english"

def clean_reply(reply, lang):
    if lang == "rukiga":
        reply = reply.replace("Oli otya", "Ori ota")
        reply = reply.replace("Gyebale", "Webare")
    if lang == "luganda":
        reply = reply.replace("Agandi", "Oli otya")
        reply = reply.replace("Webare", "Webale")
        reply = reply.replace("Ruhanga", "Katonda")
    return reply

def get_customer_name(cid):
    customers = load_json(CUSTOMERS_FILE, [])
    for c in customers:
        if c["id"] == cid:
            return c.get("name", "")
    return ""

def get_chat_history(cid):
    chats = load_json(CHATS_FILE, {})
    history = chats.get(cid, [])
    if len(history) > 10:
        history = history[-10:]
    return history

# PYTHON - GREETING + MEMORY
def get_greeting(text, lang, cid):
    t = text.lower().strip()
    name = get_customer_name(cid)
    name_part = ""
    if name:
        name_part = " " + name
    hour = datetime.now().hour
    if 5 <= hour < 12:
        time_word = "Good morning"
        rukiga_time = "Oraire ota"
    elif 12 <= hour < 17:
        time_word = "Good afternoon"
        rukiga_time = "Osiibire ota"
    else:
        time_word = "Good evening"
        rukiga_time = "Owaire ota"
    if lang == "rukiga":
        if "oraire" in t:
            return "Ndaire gye" + name_part + " Nawe oraire ota"
        if "osiibire" in t or "owaire" in t:
            return "Nsiibire gye" + name_part + " Nawe osiibire ota"
        if "agandi" in t:
            return "Agandi" + name_part + " Nimarungi " + rukiga_time
        if "webare" in t:
            return "Webare kusiima" + name_part + " Ogyende gye"
        if "eiziina ryangye ni" in t or "ninyine" in t:
            nn = t.replace("eiziina ryangye ni", "")
            nn = nn.replace("ninyine", "")
            nn = nn.strip().title()
            customers = load_json(CUSTOMERS_FILE, [])
            for c in customers:
                if c["id"] == cid:
                    c["name"] = nn
            save_json(CUSTOMERS_FILE, customers)
            return "Webare " + nn + " Ndyakwijuka"
        return None
    if lang == "luganda":
        if "oli o
