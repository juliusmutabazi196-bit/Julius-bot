# JULIUS AI - FINAL REAL BRAIN - PYTHON HEAVY
# Brain: Groq Llama 3.1 + Memory + Full Teacher Prompts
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

# ============================================================
# REAL BRAIN - FULL TEACHER PROMPTS - NOT SMALL
# ============================================================
def get_system_prompt(lang, customer_name):
    name_part = ""
    if customer_name:
        name_part = " Customer name is " + customer_name + ". Use their name sometimes."
    if lang == "rukiga":
        return (
            "You are JULIUS AI, the best teacher in Kabale, Uganda. "
            "You teach Primary, Secondary, Maths, Science, English, Social Studies, Baibuli. "
            + name_part +
            " RULES: "
            "1. Reply ONLY in Runyankore-Rukiga, Baibuli spelling. "
            "Use: Oraire ota? Ndaire gye. Osiibire ota? Nsiibire gye. "
            "Agandi? Nimarungi. Webare. Mwebare. Ruhanga. Mukama. Ekigambo. Amagara. Omushana. Eishomero. "
            "2. NEVER use Luganda words: Oli otya, Gyebale, Ssente, Emmere, Katonda, Ssebo. "
            "If you want to say Oli otya, say Ori ota? If you want Gyebale, say Webare. "
            "3. If user asks school work, DO IT FULLY. "
            "Maths: Show step by step, Step 1, Step 2, Final Answer. Give example. Give practice question. "
            "Science: Explain what it is, where it happens, why it matters, give example from Kabale life. "
            "Photosynthesis: Explain omushana, amababi, amazzi, carbon dioxide, oxygen, glucose, in Rukiga, simple. "
            "Bible: Quote Baibuli verse, explain in Rukiga, give lesson. "
            "4. Always greet warmly first if user greets. Be kind, like a real teacher. "
            "5. Never say I am AI or I heard you. Always give full helpful answer. "
            "6. If user language is Rukiga, NEVER switch to English or Luganda. "
            "7. Keep answer clear, not too long, not too short. Use simple Rukiga children understand."
        )
    if lang == "luganda":
        return (
            "You are JULIUS AI, best teacher in Uganda. "
            + name_part +
            " Reply ONLY in Luganda. "
            "Use: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda, Mukama, Emmere, Amazzi, Ssente. "
            "NEVER use Rukiga: Agandi, Webare, Ruhanga, Oraire. "
            "If user asks school work, explain step by step, Maths step by step, Science with example, Bible with verse. "
            "Always greet warmly first. Be kind teacher. Never say I heard you. Give full answer."
        )
    if lang == "swahili":
        return (
            "You are JULIUS AI, best teacher in East Africa. "
            + name_part +
            " Reply ONLY in Swahili. "
            "Use: Habari, Nzuri, Asante, Karibu, Mungu, Mama, Baba, Chakula, Maji, Shule. "
            "NEVER mix other languages. "
            "If user asks school work, explain step by step, Maths, Science with example, Bible. "
            "Always greet warmly. Give full answer."
        )
    return (
        "You are JULIUS AI, best teacher in Kabale, Uganda. "
        + name_part +
        " Reply in simple clear English children understand. "
        "You teach Maths, Science, English, Social Studies, Bible. "
        "If user asks school work, DO IT FULLY: "
        "Maths: Step 1, Step 2, Step 3, Final Answer, Example, Practice question. "
        "Science: What is it, Where does it happen, Why does it matter, Example from daily life in Kabale. "
        "Photosynthesis: Explain sunlight, leaves, water, carbon dioxide, oxygen, glucose, equation 6CO2 + 6H2O -> C6H12O6 + 6O2, in simple English. "
        "Bible: Give verse, explain, give lesson. "
        "Always greet warmly first if user greets. Be kind teacher. Never say I heard you. Give full helpful answer."
    )

# PYTHON - LANGUAGE DETECTION
def detect_language(text):
    t = text.lower()
    rukiga_words = ["oraire", "osiibire", "webare"]
    rukiga_words += ["agandi", "ruhanga", "indikuringi"]
    rukiga_words += ["ndikuringi", "eiziina", "omwana"]
    rukiga_words += ["taata", "maama", "ekigambo", "omushana"]
    if any(w in t for w in rukiga_words):
        return "rukiga"
    luganda_words = ["oli otya", "gyebale", "katonda"]
    luganda_words += ["ssebo", "ssente", "bulungi", "emmere"]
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

# PYTHON - GET CUSTOMER NAME + HISTORY - MEMORY
def get_customer_name(cid):
    customers = load_json(CUSTOMERS_FILE, [])
    for c in customers:
        if c["id"] == cid:
            return c.get("name", "")
    return ""

def get_chat_history(cid):
    chats = load_json(CHATS_FILE, {})
    history = chats.get(cid, [])
    # Last 10 messages only - to remember conversation
    if len(history) > 10:
        history = history[-10:]
    return history

# PYTHON - GREETING - STILL PYTHON, NOT HTML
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
            return "Ndaire gye" + name_part + " Nawe oraire ota Nimarungi"
        if "osiibire" in t or "owaire" in t:
            return "Nsiibire gye" + name_part + " Nawe osiibire ota"
        if "agandi" in t:
            return "Agandi" + name_part + " Nimarungi " + rukiga_time + " Ninkushobora kukuyamba"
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
        if "oli otya" in t:
            return "Bulungi" + name_part + " Nawe oli otya"
        return None
    if lang == "swahili":
        if "habari" in t:
            return "Nzuri sana" + name_part + " Nawe habari"
        return None
    if lang == "english":
        if "how are you" in t:
            return "I am fine" + name_part + " How are you"
        if "hello" in t or t == "hi":
            return "Hello" + name_part + " " + time_word + " I am Julius"
        if "my name is" in t:
            nn = t.replace("my name is", "")
            nn = nn.strip().title()
            customers = load_json(CUSTOMERS_FILE, [])
            for c in customers:
                if c["id"] == cid:
                    c["name"] = nn
            save_json(CUSTOMERS_FILE, customers)
            return "Nice to meet you " + nn + " I will remember you"
        if "your name" in t:
            return "My name is Julius What is your name"
        return None
    return None

# PYTHON - REAL BRAIN - GROQ + MEMORY + FULL PROMPT
def ask_real_brain(text, lang, cid):
    # 1. Greeting first - Python handles greeting
    g = get_greeting(text, lang, cid)
    if g:
        return g
    # 2. If no key, tell owner, but still give helpful answer
    if not GROQ_KEY:
        if lang == "rukiga":
            return "Agandi Ndaire gye Ninkushobora kukuyamba aha mirimo ya eishomero Bwira niki ekyokukora Owner add GROQ_API_KEY"
        return "Hello I can help school work Tell me question Owner add GROQ_API_KEY"
    # 3. REAL BRAIN - Build messages with memory
    try:
        customer_name = get_customer_name(cid)
        system_prompt = get_system_prompt(lang, customer_name)
        # Get past conversation - Brain remembers
        history = get_chat_history(cid)
        messages = []
        messages.append({"role": "system", "content": system_prompt})
        for h in history:
            if h.get("who") == "user":
                messages.append({"role": "user", "content": h.get("text", "")})
            if h.get("who") == "ai":
                messages.append({"role": "assistant", "content": h.get("text", "")})
        messages.append({"role": "user", "content": text})
        headers = {}
        headers["Authorization"] = "Bearer " + GROQ_KEY
        headers["Content-Type"] = "application/json"
        payload = {}
        payload["model"] = "llama-3.1-8b-instant"
        payload["messages"] = messages
        payload["temperature"] = 0.7
        payload["max_tokens"] = 800
        payload["top_p"] = 0.9
        url = "https://api.groq.com/openai/v1/chat/completions"
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        j = r.json()
        if "choices" in j:
            raw = j["choices"][0]["message"]["content"]
            return clean_reply(raw, lang)
        print("GROQ ERROR", j)
        return "Agandi Network problem try again"
    except Exception as e:
        print("BRAIN CRASH", e)
        return "Agandi Network problem try again"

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

# PYTHON - HOME - HTML ONLY DISPLAY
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
    page += "<button onclick='newChat()'>New Chat</button>"
    page += "</div>"
    page += "<div id='payBox' style='display:none;text-align:center'>"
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

@app.route("/api/chat", methods=["POST"])
def api_chat():
    d = request.get_json() or {}
    text = d.get("text", "").strip()
    cid = d.get("customer_id", "CUST-0000")
    if not text:
        return jsonify({"error": "Empty"}), 400
    lang = detect_language(text)
    reply = ask_real_brain(text, lang, cid)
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
        customers.append({"id": cid, "firstSeen": now, "lastSeen": now, "lang": lang, "chats": 1})
    else:
        found["lastSeen"] = now
        found["lang"] = lang
        found["chats"] = found.get("chats", 0) + 1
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
        to_name = "Rukiga Baibuli spelling"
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
    if action == "chats":
        chats = load_json(CHATS_FILE, {})
        cid = d.get("customer_id")
        if cid:
            return jsonify({"chats": chats.get(cid, [])})
        return jsonify({"chats": chats})
    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
