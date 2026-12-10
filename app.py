# ============================================================
# JULIUS AI - FINAL PRODUCTION CODE - RIGHT CODE - NOT TEST
# Owner: MUTABAZI196 - Kabale, Uganda
# Features: Greeting Memory, 4 Languages, Groq Brain,
# Scan + Translate, History, Pay + Voucher, Owner Panel,
# Broadcast, Customers, Voice English Only
# ============================================================

import os
import json
import requests
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# ------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
MASTER_CODE = "MUTABAZI196"

VOUCHERS = {
    "MUTABAZI196": {
        "days": 3650,
        "plan": "MASTER"
    },
    "JULIUS-500": {
        "days": 1,
        "plan": "DAILY 500"
    },
    "JULIUS-2500": {
        "days": 7,
        "plan": "WEEKLY 2500"
    },
    "JULIUS-5000": {
        "days": 30,
        "plan": "MONTHLY 5000"
    },
    "FRIENDS-10000": {
        "days": 30,
        "plan": "10 FRIENDS 10000"
    },
}

CHATS_FILE = "/tmp/julius_chats.json"
CUSTOMERS_FILE = "/tmp/julius_customers.json"
BROADCASTS_FILE = "/tmp/julius_broadcasts.json"

# ------------------------------------------------------------
# HELPERS - LOAD / SAVE
# ------------------------------------------------------------
def load_json(path, default):
    try:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print("LOAD ERROR:", e)
    return default

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("SAVE ERROR:", e)

# ------------------------------------------------------------
# PROMPTS - REAL BRAIN INSTRUCTIONS
# ------------------------------------------------------------
PROMPTS = {
    "rukiga": (
        "You are Julius AI, a helpful teacher in Kabale, Uganda. "
        "Reply ONLY in Runyankore-Rukiga, Baibuli spelling. "
        "Use: Oraire ota? Ndaire gye, Osiibire ota? Nsiibire gye, "
        "Agandi? Nimarungi, Webare, Mwebare, Ruhanga, Mukama, Ekigambo, Amagara, Omushana. "
        "NEVER use Luganda words: Oli otya, Gyebale, Ssente, Emmere, Katonda. "
        "Always greet warmly first if user greets. "
        "Explain school work step by step: maths, science, English, Baibuli. "
        "Be warm, helpful, give full answer, not short. "
        "If user asks about photosynthesis, maths, science, explain clearly in Rukiga."
    ),
    "luganda": (
        "You are Julius AI, a helpful teacher in Uganda. "
        "Reply ONLY in Luganda. "
        "Use: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda, Mukama, Emmere, Amazzi, Ssente. "
        "NEVER use Rukiga words: Agandi, Webare, Ruhanga, Oraire. "
        "Always greet warmly first. "
        "Explain school work step by step: maths, science, English, Bible. "
        "Be warm, helpful, full answer."
    ),
    "swahili": (
        "You are Julius AI, a helpful teacher in East Africa. "
        "Reply ONLY in Swahili. "
        "Use: Habari, Nzuri, Asante, Karibu, Mungu, Mama, Baba, Chakula, Maji, Shule. "
        "NEVER mix other languages. "
        "Always greet warmly first. "
        "Explain school work step by step. "
        "Be warm, helpful, full answer."
    ),
    "english": (
        "You are Julius AI, a helpful teacher in Kabale, Uganda. "
        "Reply in simple clear English. "
        "Help with school work, maths, science, English, Bible. "
        "Always greet warmly first if user greets. "
        "Explain step by step, be warm, helpful, give full answer, not short. "
        "If user asks about photosynthesis, explain what it is, where it happens, equation, why it matters."
    ),
}

# ------------------------------------------------------------
# LANGUAGE DETECTION - FIXED FOR INDIKURINGI
# ------------------------------------------------------------
def detect_language(text):
    t = text.lower()

    rukiga_words = [
        "oraire", "osiibire", "ndaire", "nsiibire",
        "webare", "mwebare", "agandi", "nimarungi",
        "ruhanga", "mukama", "indikuringi", "ndikuringi",
        "eiziina", "orikuruga", "omwana", "taata", "maama",
        "ekigambo", "omushana", "kandi", "amagara",
        "owaire", "ninyine", "gye", "eishomero"
    ]
    if any(w in t for w in rukiga_words):
        return "rukiga"

    luganda_words = [
        "oli otya", "gyebale", "ssebo", "nyabo",
        "ssente", "katonda", "bulungi", "emmere",
        "amazzi", "osiibye", "erinnya"
    ]
    if any(w in t for w in luganda_words):
        return "luganda"

    swahili_words = [
        "habari", "asante", "karibu", "kwaheri",
        "mungu", "nzuri", "shule", "sawa", "pole"
    ]
    if any(w in t for w in swahili_words):
        return "swahili"

    return "english"

def clean_reply(reply, lang):
    if lang == "rukiga":
        reply = reply.replace("Oli otya", "
