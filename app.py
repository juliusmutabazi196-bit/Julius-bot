import os, json, requests, random, string
from flask import Flask, request, jsonify
from datetime import datetime
app = Flask(__name__)
K = os.environ.get("GROQ_API_KEY", "")
MASTER = "MUTABAZI96"
MASTER_CODES = ["MUTABAZI96", "MUTABAZI196", "JULIUS-BOSS-2026", "KABALE-MASTER-99"]
M = "MUTABAZI96"
PAY_NUMBER = "0794685901"
PAY_NAME = "MUTABAZI"
V = {"MUTABAZI96": 3650, "MUTABAZI196": 3650, "JULIUS-BOSS-2026": 3650, "KABALE-MASTER-99": 3650, "JULIUS-500": 1, "JULIUS-2500": 7, "JULIUS-5000": 30, "FRIENDS-10000": 30}
CF = "/tmp/c.json"
UF = "/tmp/u.json"
PF = "/tmp/p.json"
GF = "/tmp/g.json"
MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
FREE_LIMIT = 10
def load(p, d):
    try:
        if os.path.exists(p):
            return json.load(open(p))
    except:
        pass
    return d
def save(p, d):
    try:
        json.dump(d, open(p, "w"))
    except:
        pass
def lang(t):
    t = t.lower()
    if any(w in t for w in ["oraire", "osiibire", "webare", "agandi", "ruhanga", "indikuringi"]):
        return "rukiga"
    if any(w in t for w in ["oli otya", "gyebale", "katonda"]):
        return "luganda"
    if any(w in t for w in ["habari", "asante", "karibu"]):
        return "swahili"
    return "english"
def greet(t, lg, cid):
    t = t.lower()
    us = load(UF, [])
    nm = ""
    for c in us:
        if c["id"] == cid:
            nm = " " + c.get("name", "")
    if lg == "rukiga":
        if "agandi" in t:
            return "Agandi" + nm + " Nimarungi Oraire ota"
        if "oraire" in t:
            return "Ndaire gye" + nm + " Nawe oraire ota"
        if "webare" in t:
            return "Webare kusiima" + nm
        return None
    if lg == "english":
        if "how are you" in t:
            return "I am fine" + nm + " How are you"
        if "hello" in t or t == "hi":
            return "Hello" + nm + " I am Julius"
        if "my name is" in t:
            nn = t.replace("my name is", "").strip().title()
            for c in us:
                if c["id"] == cid:
                    c["name"] = nn
            save(UF, us)
            return "Nice to meet you " + nn
        return None
    if lg == "luganda" and "oli otya" in t:
        return "Bulungi" + nm + " Nawe oli otya"
    if lg == "swahili" and "habari" in t:
        return "Nzuri sana" + nm + " Nawe habari"
    return None
def prompt(lg):
    if lg == "rukiga":
        return "You are JULIUS teacher in Kabale. Reply ONLY in Rukiga Baibuli spelling. NEVER use Luganda Swahili English words. Never mix. Use Agandi Webare Ruhanga. Explain school step by step."
    if lg == "luganda":
        return "You are JULIUS teacher. Reply ONLY in Luganda. NEVER use Rukiga Swahili English words. Never mix. Use Oli otya Gyebale Katonda. Explain school step by step."
    if lg == "swahili":
        return "You are JULIUS teacher. Reply ONLY in Swahili. NEVER use Rukiga Luganda English words. Never mix. Use Habari Asante Mungu. Explain school step by step."
    return "You are JULIUS teacher in Kabale. Reply ONLY in English. NEVER use Rukiga Luganda Swahili words. Never mix. Explain step by step. Maths Step 1 Step 2 Answer. Science What Where Why Example."
def brain(txt, lg, cid):
    g = greet(txt, lg, cid)
    if g:
        return g
    if not K:
        return "Owner has not added GROQ_API_KEY in Render"
    hs = load(CF, {}).get(cid, [])[-6:]
    ms = [{"role": "system", "content": prompt(lg)}]
    for h in hs:
        ms.append({"role": "user" if h["who"] == "user" else "assistant", "content": h["text"]})
    ms.append({"role": "user", "content": txt})
    hd = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
    for model_name in MODELS:
        try:
            pl = {"model": model_name, "messages": ms, "temperature": 0.7, "max_tokens": 500}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hd, json=pl, timeout=30)
            j = r.json()
            if "choices" in
