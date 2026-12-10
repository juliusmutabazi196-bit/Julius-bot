# JULIUS AI - FINAL REAL CODE - PYTHON IS BRAIN
# HTML is only display, all logic is Python
import os
import json
import requests
from flask import Flask
from flask import request
from flask import jsonify
from datetime import datetime

app = Flask(__name__)

# CONFIG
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

# PYTHON - PROMPTS
PROMPTS = {}
PROMPTS["rukiga"] = "You are Julius AI. Reply in Rukiga only."
PROMPTS["luganda"] = "You are Julius AI. Reply in Luganda only."
PROMPTS["swahili"] = "You are Julius AI. Reply in Swahili only."
PROMPTS["english"] = "You are Julius AI. Reply in English. Help school."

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
    luganda_words += ["emmere", "amazzi"]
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
    if lang == "luganda":
        reply = reply.replace("Agandi", "Oli otya")
        reply = reply.replace("Webare", "Webale")
    return reply

# PYTHON - GREETING + MEMORY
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
    hour = datetime.now().hour
    if 5 <= hour < 12:
        greet_time = "Good morning"
    elif 12 <= hour < 17:
        greet_time = "Good afternoon"
    else:
        greet_time = "Good evening"
    if lang == "rukiga":
        if "oraire" in t:
            return "Ndaire gye" + name + " Nawe oraire ota"
        if "osiibire" in t or "owaire" in t:
            return "Nsiibire gye" + name + " Nawe osiibire ota"
        if "agandi" in t:
            return "Agandi" + name + " Nimarungi Oraire ota"
        if "webare" in t or "mwebare" in t:
            return "Webare kusiima" + name + " Ogyende gye"
        if "eiziina ryangye ni" in t or "ninyine" in t:
            nn = t.replace("eiziina ryangye ni", "")
            nn = nn.replace("ninyine", "")
            nn = nn.strip().title()
            if me:
                me["name"] = nn
                save_json(CUSTOMERS_FILE, customers)
            return "Webare " + nn + " Ndyakwijuka"
        if "eizina" in t or "izina" in t:
            return "Eiziina ryangye ni Julius"
        return None
    if lang == "luganda":
        if "oli otya" in t:
            return "Bulungi" + name + " Nawe oli otya"
        if "gyebale" in t or "webale" in t:
            return "Webale kusiima" + name
        if "erinnya" in t:
            return "Erinnya lyange ni Julius"
        return None
    if lang == "swahili":
        if "habari" in t:
            return "Nzuri sana" + name + " Nawe habari"
        if "asante" in t:
            return "Karibu sana" + name
        if "jina" in t:
            return "Jina langu ni Julius"
        return None
    if lang == "english":
        if "good morning" in t:
            return "Good morning" + name + " How are you"
        if "good afternoon" in t:
            return "Good afternoon" + name + " How are you"
        if "good evening" in t:
            return "Good evening" + name + " How are you"
        if "how are you" in t:
            return "I am fine" + name + " How are you"
        if "hello" in t or t == "hi":
            return "Hello" + name + " " + greet_time + " I am Julius"
        if "thank" in t:
            return "You are welcome" + name
        if "my name is" in t:
            nn = t.replace("my name is", "")
            nn = nn.strip().title()
            if me:
                me["name"] = nn
                save_json(CUSTOMERS_FILE, customers)
            return "Nice to meet you " + nn + " I will remember you"
        if "your name" in t or "who are you" in t:
            return "My name is Julius What is your name"
        return None
    return None

# PYTHON - TRANSLATE LOGIC
def translate_text(text, to_lang):
    if not GROQ_KEY:
        return "Add GROQ_API_KEY in Render"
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
    msg2 = {"role": "user", "content": text}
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
    return tr

# PYTHON - BRAIN - GROQ
def ask_groq(text, lang, cid):
    g = get_greeting(text, lang, cid)
    if g:
        return g
    if not GROQ_KEY:
        if lang == "rukiga":
            return "Agandi Ndaire gye Ninkuyamba school"
        if lang == "luganda":
            return "Bulungi Nnyinza kukuyamba school"
        if lang == "swahili":
            return "Nzuri Naweza kukusaidia school"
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

# PYTHON - PAY THANK YOU
def thank_you(plan, days, lang):
    if "MASTER" in plan:
        return "Webare Boss MUTABAZI196 yakozire"
    if lang == "rukiga":
        return "Webare munonga Oguze " + plan
    if lang == "luganda":
        return "Webale nyo Ogudde " + plan
    if lang == "swahili":
        return "Asante sana Umenunua " + plan
    return "Thank you You bought " + plan

# PYTHON - SCAN HANDLING - TEXT ONLY, NO HTML LOGIC
# Scan is done in browser, translate is done in Python above

# PYTHON - HOME - HTML IS ONLY DISPLAY, SMALL
@app.route("/")
def home():
    page = ""
    page += "<!DOCTYPE html><html><head>"
    page += "<meta charset='UTF-8'>"
    page += "<meta name='viewport' content='width=device-width'>"
    page += "<title>JULIUS AI</title>"
    page += "<style>body{margin:0;font-family:Arial;"
    page += "background:#0f172a;color:white}"
    page += "#chat{height:60vh;overflow-y:auto;padding:12px}"
    page += ".msg{padding:10px;margin:6px;border-radius:10px}"
    page += ".user{background:#22c55e;color:black}"
    page += ".ai{background:#1e293b}"
    page += "</style></head><body>"
    page += "<h2 style='text-align:center'>JULIUS AI</h2>"
    page += "<p style='text-align:center'>Kabale Rukiga Luganda Swahili English</p>"
    page += "<div id='chat'></div>"
    page += "<div style='display:flex;gap:8px;padding:10px'>"
    page += "<input id='input' style='flex:1;padding:12px' "
    page += "placeholder='Type Agandi Oli otya Habari Hello'>"
    page += "<button onclick='sendMsg()'>Send</button>"
    page += "</div>"
    page += "<div style='text-align:center'>"
    page += "<button onclick='showPay()'>Pay 500</button> "
    page += "<button onclick='newChat()'>New Chat</button> "
    page += "<button onclick='showHistory()'>My Chats</button>"
    page += "</div>"
    page += "<div id='payBox' style='display:none;text-align:center'>"
    page += "<p>Choose plan</p>"
    page += "<input id='voucher' placeholder='Voucher code'>"
    page += "<button onclick='checkVoucher()'>Unlock</button>"
    page += "</div>"
    page += "<script>"
    page += "let cid = localStorage.getItem('julius_id') || 'CUST-1000';"
    page += "localStorage.setItem('julius_id', cid);"
    page += "function showMsg(w,t){"
    page += "let c=document.getElementById('chat');"
    page += "let d=document.createElement('div');"
    page += "d.className='msg '+w; d.textContent=t;"
    page += "c.appendChild(d); c.scrollTop=c.scrollHeight;}"
    page += "async function sendMsg(){"
    page += "let i=document.getElementById('input');"
    page += "let txt=i.value.trim(); if(!txt) return;"
    page += "showMsg('user',txt); i.value='';"
    page += "showMsg('ai','Thinking...');"
    page += "let r=await fetch('/api/chat',{method:'POST',"
    page += "headers:{'Content-Type':'application/json'},"
    page += "body:JSON.stringify({text:txt,customer_id:cid})});"
    page += "let j=await r.json();"
    page += "document.querySelectorAll('.ai').forEach(e=>{"
    page += "if(e.textContent=='Thinking...') e.remove();});"
    page += "showMsg('ai',j.reply);}"
    page += "function newChat(){document.getElementById('chat').innerHTML='';}"
    page += "function showPay(){document.getElementById('payBox').style.display='block';}"
    page += "function showHistory(){alert('History saved in Python');}"
    page += "async function checkVoucher(){"
    page += "let code=document.getElementById('voucher').value;"
    page += "let r=await fetch('/api/pay',{method:'POST',"
    page += "headers:{'Content-Type':'application/json'},"
    page += "body:JSON.stringify({code:code})});"
    page += "let j=await r.json(); alert(j.thank_you || 'Wrong code');}"
    page += "showMsg('ai','Agandi I am JULIUS What is your name');"
    page += "</script></body></html>"
    return page

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

# PYTHON - CHAT API - ALL LOGIC HERE
@app.route("/api/chat", methods=["POST"])
def api_chat():
    d = request.get_json() or {}
    text = d.get("text", "").strip()
    cid = d.get("customer_id", "CUST-0000")
    if not text:
        return jsonify({"error": "Empty"}), 400
    # Python decides language
    lang = detect_language(text)
    # Python decides greeting or brain
    reply = ask_groq(text, lang, cid)
    # Python saves chat
    chats = load_json(CHATS_FILE, {})
    if cid not in chats:
        chats[cid] = []
    chats[cid].append({"who": "user", "text": text})
    chats[cid].append({"who": "ai", "text": reply})
    save_json(CHATS_FILE, chats)
    # Python saves customer
    customers = load_json(CUSTOMERS_FILE, [])
    found = None
    for c in customers:
        if c["id"] == cid:
            found = c
            break
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not found:
        customers.append({"id": cid, "firstSeen": now, "lastSeen": now, "lang": lang, "chats": 1})
    else:
        found["lastSeen"] = now
        found["lang"] = lang
        found["chats"] = found.get("chats", 0) + 1
    save_json(CUSTOMERS_FILE, customers)
    return jsonify({"reply": reply, "lang": lang})

# PYTHON - TRANSLATE API
@app.route("/api/translate", methods=["POST"])
def api_translate():
    d = request.get_json() or {}
    scanned = d.get("text", "")
    to_lang = d.get("to", "rukiga")
    result = translate_text(scanned, to_lang)
    return jsonify({"translated": result, "to": to_lang})

# PYTHON - PAY API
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

# PYTHON - ADMIN API - OWNER ONLY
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
    if action == "chats":
        chats = load_json(CHATS_FILE, {})
        cid = d.get("customer_id")
        if cid:
            return jsonify({"chats": chats.get(cid, [])})
        return jsonify({"chats": chats})
    return jsonify({"ok": True})

# PYTHON - SCAN API - SCAN TEXT COMES FROM PHONE, PYTHON TRANSLATES
@app.route("/api/scan", methods=["POST"])
def api_scan():
    d = request.get_json() or {}
    scanned = d.get("text", "")
    to_lang = d.get("to", "rukiga")
    result = translate_text(scanned, to_lang)
    return jsonify({"translated": result})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
