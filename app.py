# JULIUS AI - FINAL - SHORT LINES - NO BREAK
import os
import json
import requests
from flask import Flask
from flask import request
from flask import jsonify
from datetime import datetime
app = Flask(__name__)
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
def load_json(p, d):
    try:
        if os.path.exists(p):
            f = open(p, encoding="utf-8")
            data = json.load(f)
            f.close()
            return data
    except:
        pass
    return d
def save_json(p, d):
    try:
        f = open(p, "w", encoding="utf-8")
        json.dump(d, f, ensure_ascii=False)
        f.close()
    except:
        pass
PROMPTS = {}
PROMPTS["rukiga"] = "You are Julius AI. Reply in Rukiga only."
PROMPTS["luganda"] = "You are Julius AI. Reply in Luganda only."
PROMPTS["swahili"] = "You are Julius AI. Reply in Swahili only."
PROMPTS["english"] = "You are Julius AI. Reply in English. Help school."
def detect_language(t):
    t = t.lower()
    rukiga_words = ["oraire", "osiibire", "webare"]
    rukiga_words += ["agandi", "ruhanga", "indikuringi"]
    rukiga_words += ["ndikuringi", "eiziina", "omwana"]
    if any(w in t for w in rukiga_words):
        return "rukiga"
    luganda_words = ["oli otya", "gyebale", "katonda"]
    luganda_words += ["ssebo", "ssente", "bulungi"]
    if any(w in t for w in luganda_words):
        return "luganda"
    swahili_words = ["habari", "asante", "karibu"]
    swahili_words += ["mungu", "nzuri"]
    if any(w in t for w in swahili_words):
        return "swahili"
    return "english"
def clean_reply(r, lang):
    if lang == "rukiga":
        r = r.replace("Oli otya", "Ori ota")
    if lang == "luganda":
        r = r.replace("Agandi", "Oli otya")
    return r
def get_greeting(text, lang, cid):
    t = text.lower().strip()
    customers = load_json(CUSTOMERS_FILE, [])
    me = None
    for c in customers:
        if c["id"] == cid:
            me = c
            break
    name = ""
    if me and me.get("name"):
        name = " " + me["name"]
    if lang == "rukiga":
        if "oraire" in t:
            return "Ndaire gye" + name + " Nawe oraire ota"
        if "osiibire" in t:
            return "Nsiibire gye" + name + " Nawe osiibire ota"
        if "agandi" in t:
            return "Agandi" + name + " Nimarungi"
        if "webare" in t:
            return "Webare kusiima" + name
        if "eiziina ryangye ni" in t:
            nn = t.replace("eiziina ryangye ni", "")
            nn = nn.strip().title()
            if me:
                me["name"] = nn
                save_json(CUSTOMERS_FILE, customers)
            return "Webare " + nn + " Ndyakwijuka"
        return None
    if lang == "luganda":
        if "oli otya" in t:
            return "Bulungi" + name + " Nawe oli otya"
        return None
    if lang == "swahili":
        if "habari" in t:
            return "Nzuri sana" + name + " Nawe habari"
        return None
    if lang == "english":
        if "how are you" in t:
            return "I am fine" + name + " How are you"
        if "hello" in t or t == "hi":
            return "Hello" + name + " I am Julius"
        if "my name is" in t:
            nn = t.replace("my name is", "")
            nn = nn.strip().title()
            if me:
                me["name"] = nn
                save_json(CUSTOMERS_FILE, customers)
            return "Nice to meet you " + nn
        if "your name" in t:
            return "My name is Julius"
        return None
    return None
def ask_groq(text, lang, cid):
    g = get_greeting(text, lang, cid)
    if g:
        return g
    if not GROQ_KEY:
        if lang == "rukiga":
            return "Agandi Ndaire gye"
        return "Hello I can help school work"
    try:
        headers = {}
        headers["Authorization"] = "Bearer " + GROQ_KEY
        headers["Content-Type"] = "application/json"
        msg1 = {"role": "system", "content": PROMPTS[lang]}
        msg2 = {"role": "user", "content": text}
        payload = {}
        payload["model"] = "llama-3.1-8b-instant"
        payload["messages"] = [msg1, msg2]
        payload["temperature"] = 0.7
        payload["max_tokens"] = 600
        url = "https://api.groq.com/openai/v1/chat/completions"
        r = requests.post(url, headers=headers, json=payload, timeout=25)
        j = r.json()
        if "choices" in j:
            raw = j["choices"][0]["message"]["content"]
            return clean_reply(raw, lang)
        return "Agandi Network problem"
    except Exception as e:
        print("GROQ CRASH", e)
        return "Agandi Network problem"
def thank_you(plan, days, lang):
    if "MASTER" in plan:
        return "Webare Boss MUTABAZI196 yakozire"
    return "Thank you You bought " + plan
@app.route("/")
def home():
    try:
        from flask import render_template
        return render_template("index.html")
    except Exception as e:
        print("TEMPLATE ERROR", e)
        return "<h1>JULIUS AI</h1><p>Backend OK</p>"
@app.route("/health")
def health():
    return jsonify({"status": "ok"})
@app.route("/api/chat", methods=["POST"])
def api_chat():
    d = request.get_json() or {}
    text = d.get("text", "").strip()
    cid = d.get("customer_id", "CUST-0000")
    if not text:
        return jsonify({"error": "Empty"}), 400
    lang = detect_language(text)
    reply = ask_groq(text, lang, cid)
    chats = load_json(CHATS_FILE, {})
    if cid not in chats:
        chats[cid] = []
    chats[cid].append({"who": "user", "text": text})
    chats[cid].append({"who": "ai", "text": reply})
    save_json(CHATS_FILE, chats)
    customers = load_json(CUSTOMERS_FILE, [])
    found = None
    for c in customers:
        if c["id"] == cid:
            found = c
            break
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not found:
        customers.append({"id": cid, "firstSeen": now})
    save_json(CUSTOMERS_FILE, customers)
    return jsonify({"reply": reply, "lang": lang})
@app.route("/api/translate", methods=["POST"])
def api_translate():
    d = request.get_json() or {}
    scanned = d.get("text", "")
    to_lang = d.get("to", "rukiga")
    if not GROQ_KEY:
        return jsonify({"translated": "Add GROQ_API_KEY"}), 200
    if to_lang == "rukiga":
        to_name = "Rukiga"
    elif to_lang == "luganda":
        to_name = "Luganda"
    elif to_lang == "swahili":
        to_name = "Swahili"
    else:
        to_name = "English"
    sys_msg = "Translate to " + to_name
    headers = {}
    headers["Authorization"] = "Bearer " + GROQ_KEY
    headers["Content-Type"] = "application/json"
    msg1 = {"role": "system", "content": sys_msg}
    msg2 = {"role": "user", "content": scanned}
    payload = {}
    payload["model"] = "llama-3.1-8b-instant"
    payload["messages"] = [msg1, msg2]
    payload["temperature"] = 0.2
    payload["max_tokens"] = 800
    url = "https://api.groq.com/openai/v1/chat/completions"
    r = requests.post(url, headers=headers, json=payload, timeout=25)
    j = r.json()
    tr = j["choices"][0]["message"]["content"]
    tr = clean_reply(tr, to_lang)
    return jsonify({"translated": tr, "to": to_lang})
@app.route("/api/pay", methods=["POST"])
def api_pay():
    d = request.get_json() or {}
    code = d.get("code", "").strip().upper()
    lang = d.get("lang", "rukiga")
    v = VOUCHERS.get(code)
    if not v:
        return jsonify({"ok": False}), 400
    msg = thank_you(v["plan"], v["days"], lang)
    return jsonify({"ok": True, "plan": v["plan"], "days": v["days"], "thank_you": msg})
@app.route("/api/admin", methods=["POST"])
def api_admin():
    d = request.get_json() or {}
    code = d.get("code", "")
    if code != MASTER_CODE:
        return jsonify({"ok": False}), 403
    action = d.get("action", "")
    if action == "customers":
        return jsonify({"customers": load_json(CUSTOMERS_FILE, [])})
    if action == "broadcast":
        b = load_json(BROADCASTS_FILE, [])
        b.append({"text": d.get("text", "")})
        save_json(BROADCASTS_FILE, b)
        return jsonify({"ok": True})
    if action == "get_broadcasts":
        return jsonify({"broadcasts": load_json(BROADCASTS_FILE, [])})
    return jsonify({"ok": True})
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
