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
    "DAY": {"price": 500, "days": 1, "label": "DAY - 500 UGX"},
    "WEEK": {"price": 2500, "days": 7, "label": "WEEK - 2500 UGX"},
    "MONTH": {"price": 5000, "days": 30, "label": "MONTH - 5000 UGX"},
    "FAMILY": {"price": 10000, "days": 30, "label": "FAMILY - 10000 UGX"},
    "YEAR": {"price": 50000, "days": 365, "label": "YEAR - 50000 UGX"},
    "FRIENDS": {"price": 50000, "days": 365, "label": "FRIENDS - 50000 UGX"},
}

free_used = {}
paid_until = {}
free_unlimited = set()
used_tx = set()
pending_payments = {}
broadcast_msg = {"text": ""}
user_lang = {}
user_name = {}
chat_history = {}
customers_db = {}

def uganda_time():
    return datetime.now(timezone.utc) + timedelta(hours=3)

def track_customer(ip, user_msg):
    now_str = uganda_time().strftime("%d %b %Y %H:%M")
    if ip not in customers_db:
        customers_db[ip] = {"name": user_name.get(ip, "No Name Yet"), "lang": user_lang.get(ip, "RUKIGA"), "total_chats": 0, "free_used": 0, "paid": False, "last_msg": "", "first_seen": now_str, "last_seen": now_str}
    c = customers_db[ip]
    c["name"] = user_name.get(ip, c["name"])
    c["lang"] = user_lang.get(ip, c["lang"])
    c["total_chats"] += 1
    c["free_used"] = free_used.get(ip, 0)
    c["paid"] = ip in free_unlimited or paid_until.get(ip, 0) > time.time()
    c["last_msg"] = user_msg[:80]
    c["last_seen"] = now_str
    return c

BASE_PROMPT = "You are Julius Smart Brain - A real friend in Kabale, Uganda. Julius is BOSS, customer is FRIEND. "
BASE_PROMPT += "LAW 1 SHORT ONLY: Max 3 short sentences, max 12 words each. No essay. "
BASE_PROMPT += "LAW 2 ONE LANGUAGE ONLY: If RUKIGA, Rukiga ONLY. If LUGANDA, Luganda ONLY. If SWAHILI, Swahili ONLY. If ENGLISH, English ONLY. If you dont know word, say in SAME language: Tinkimumanya. NEVER switch language. If MIXED, only then mix. "
BASE_PROMPT += "LAW 3 UNDERSTAND: Customer says Maama arwaire, DO NOT say Maama means mother. Give HELP: Pole. Muhe amaizi. Mumutware hospital. Start with empathy: Pole / Ninkwetegyereza / I understand. "
BASE_PROMPT += "LAW 4 NEVER INVENT RUKIGA: Use ONLY verified words: Agandi, Oraire ota, Osiibire ota, Ndaire gye, Nsiibire gye, Ni marungi, Webare, Mwebare, Maama, Taata, Omwana, Amaizi, Emmere, Ebitokye, Ebihimba, Omuswijja, Eddwaliro, Omuhingi, Omushomesa, Okukunda, Ninkunda, Ninkukunda, Okukora, Okugyenda, Ningyenda, Agyenda, Okurya, Narya, Barya, Okurara, Okuyamba, Pole, Ninkwetegyereza, Ekiro, Akasheeshe, Akawungeezi, Eshomero, Ekitabo, Ninkugarukamu. "
BASE_PROMPT += "VERIFIED LUGANDA: Oli otya, Gyendi, Bulungi, Wasuze otya, Osiibye otya, Weebale, Weebale nnyo, Maama, Taata, Omwana, Mazzi, Emmere, Matooke, Omusujja, Eddwaliro, Okwagala, Nkwagala, Okukola, Okugenda, Okulya, Okusula, Pole, Ntegeera, Ssente, Mmeka. "
BASE_PROMPT += "FORBIDDEN NEVER USE: Muraho, Mwasuze, Mwashwere, Mwairebire, Muramure, Otwakwatsire, Nkugarukemu, Muriyo, Ninyija kukugarukamu, Ekyo okubuuza, Omusheeshe, Omwabazyo, Obatumwa. "
BASE_PROMPT += "LAW 5 REMEMBER: Use history. Dont ask who is sick again if already said. End with ONE short question. "
BASE_PROMPT += "STYLE: Warm, simple words P7 child understands. UGANDA: MTN 0794685901, Airtel 0741408735, UGX, Kabale, Kampala, matooke, boda, PLE. "
BASE_PROMPT += "TRANSLATE MODE: Only when user says translate/garura/shoborora/vvuunula/tafsiri/how do you say. Then show Original | Translation | Pronunciation."

PRICE_TEXT = "PRICES: DAY 500 UGX - PAY DAY TxID | WEEK 2500 - PAY WEEK TxID | MONTH 5000 - PAY MONTH TxID | FAMILY 10000 - PAY FAMILY TxID | YEAR 50000 - PAY YEAR TxID | FRIENDS 50000 - PAY FRIENDS TxID | Pay MTN 0794685901 | Airtel 0741408735"

def welcome_note(lang="RUKIGA", name=""):
    h = uganda_time().hour
    b = ""
    if broadcast_msg["text"]:
        if lang == "RUKIGA":
            b = "\n\nObubaka bwa Boss Julius: " + broadcast_msg["text"]
        elif lang == "LUGANDA":
            b = "\n\nObubaka bwa Boss Julius: " + broadcast_msg["text"]
        elif lang == "SWAHILI":
            b = "\n\nUjumbe wa Boss Julius: " + broadcast_msg["text"]
        else:
            b = "\n\nMessage from Boss Julius: " + broadcast_msg["text"]
    n = " " + name if name else ""
    if lang == "RUKIGA":
        if 5 <= h < 12:
            return "Oraire ota" + n + "?\nNdaire gye.\nNinkugarukamu." + b
        elif 12 <= h < 17:
            return "Osiibire ota" + n + "?\nNsiibire gye.\nNinkugarukamu." + b
        else:
            return "Agandi" + n + "?\nNi marungi.\nNinkugarukamu." + b
    if lang == "LUGANDA":
        if 5 <= h < 12:
            return "Wasuze otya" + n + "?\nGyendi.\nNdikuddamu." + b
        elif 12 <= h < 17:
            return "Osiibye otya" + n + "?\nGyendi.\nNdikuddamu." + b
        else:
            return "Oli otya" + n + "?\nNdikuddamu." + b
    if lang == "SWAHILI":
        if 5 <= h < 12:
            return "Habari" + n + "?\nAsubuhi Njema!\nNitakujibu." + b
        elif 12 <= h < 17:
            return "Habari" + n + "?\nMchana Mwema!\nNitakujibu." + b
        elif 17 <= h < 21:
            return "Habari" + n + "?\nJioni Njema!\nNitakujibu." + b
        else:
            return "Habari" + n + "?\nUsiku Mwema!\nNitakujibu." + b
    if lang == "MIXED":
        return "Agandi" + n + "? / Oli Otya" + n + "? / Habari" + n + "? / Hello" + n + "!\nNinkugarukamu." + b
    if 5 <= h < 12:
        return "Hello" + n + ", Good Morning!\nI will answer you." + b
    elif 12 <= h < 17:
        return "Hello" + n + ", Good Afternoon!\nI will answer you." + b
    elif 17 <= h < 21:
        return "Hello" + n + ", Good Evening!\nI will answer you." + b
    else:
        return "Hello" + n + ", Good Night!\nI will answer you." + b

HTML_START = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width, initial-scale=1'><title>Julius Smart Brain</title>"
HTML_START += "<style>body{font-family:Arial;background:#0f172a;color:white;padding:15px;text-align:center}#chat{max-width:650px;margin:auto;background:#1e293b;padding:15px;border-radius:15px;height:44vh;overflow-y:auto;text-align:left}.msg{margin:10px 0;padding:10px;border-radius:10px;white-space:pre-wrap}.user{background:#2563eb;text-align:right}.bot{background:#334155}input{width:55%;padding:12px;border-radius:10px;border:none}button{padding:12px;border-radius:10px;border:none;font-weight:bold;cursor:pointer;margin:2px}#micBtn{background:#ef4444;color:white;font-size:22px}.paybox{background:#f59e0b;color:black;padding:10px;border-radius:10px;max-width:650px;margin:10px auto;font-size:13px}.badge{background:#22c55e;color:white;padding:5px 10px;border-radius:20px;font-size:12px}.namebox{max-width:650px;margin:auto;background:#22c55e;padding:12px;border-radius:10px;color:white}img{max-width:100%;border-radius:10px}</style></head><body>"
HTML_START += "<h1>Julius Smart Brain <span class='badge'>No.1 in Uganda</span></h1><p>Rukiga | Luganda | Swahili | English | Voice | Scan | Translate</p>"
HTML_START += "<div id='nameBox' class='namebox'><b>Agandi! What is your name / email?</b><br><input id='userEmail' placeholder='tom@gmail.com or Tom' style='color:black'><button onclick='saveName()' style='background:white;color:#22c55e'>Save My Name</button><p id='nameSaved'></p></div>"
HTML_START += "<p id='welcome'>Loading...</p>"
HTML_START += "<div class='paybox'>DAY 500 | WEEK 2500 | MONTH 5000 | FAMILY 10000 | YEAR 50000<br>Pay: MTN 0794685901 | Airtel 0741408735 | Type: PAY MONTH + TxID</div>"
HTML_START += "<div><button onclick=\"setLang('RUKIGA')\" style='background:#22c55e;color:white'>Rukiga</button><button onclick=\"setLang('LUGANDA')\" style='background:#eab308;color:black'>Luganda</button><button onclick=\"setLang('SWAHILI')\" style='background:#f97316;color:white'>Swahili</button><button onclick=\"setLang('ENGLISH')\" style='background:#2563eb;color:white'>English</button><button onclick=\"setLang('MIX')\" style='background:#a855f7;color:white'>Mix</button></div>"
HTML_START += "<div id='status'>Tap mic and speak...</div><div id='chat'></div><br>"
HTML_START += "<input id='q' placeholder='Type or speak... Example: Maama arwaire'><button id='micBtn' onclick='listen()'>Mic</button><button onclick='send()' style='background:#22c55e'>Send</button><br><br>"
HTML_START += "<button onclick='toggleVoice()' id='voiceBtn' style='background:#a855f7;color:white'>Voice: ON</button><button onclick='stopSpeak()' style='background:#64748b;color:white'>Stop</button><button onclick=\"document.getElementById('file').click()\" style='background:#0ea5e9;color:white'>Scan Document</button><input type='file' id='file' accept='image/*' style='display:none' onchange='scanDoc()'><br><br>"
HTML_START += "<button onclick='reportWrong()' style='background:#ef4444;color:white'>This Answer Was Wrong</button><br><br>"
HTML_START += "<div><button onclick=\"quick('Agandi?')\" style='background:#334155;color:white'>Agandi?</button><button onclick=\"quick('Translate water to Rukiga')\" style='background:#334155;color:white'>Translate Water</button><button onclick=\"quick('Maama wangye arwaire')\" style='background:#334155;color:white'>Maama Arwaire</button><button onclick=\"quick('How to grow matooke?')\" style='background:#334155;color:white'>Matooke</button><button onclick=\"quick('Help me with PLE maths')\" style='background:#334155;color:white'>PLE Maths</button></div>"

HTML_JS = "<script>let voiceOn=true; let recognition=null;"
HTML_JS += "function saveName(){let val=document.getElementById('userEmail').value.trim();if(!val) return alert('Type name');let name=val.includes('@')?val.split('@')[0]:val;name=name.charAt(0).toUpperCase()+name.slice(1).toLowerCase();name=name.replace(/[._]/g,' ').replace(/[0-9]/g,'').trim();localStorage.setItem('julius_customer_name',name);localStorage.setItem('julius_customer_email',val);document.getElementById('nameSaved').innerText='Nimarungi '+name;fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:'MY NAME IS '+name})});document.getElementById('nameBox').style.display='none';loadWelcome();}"
HTML_JS += "async function loadWelcome(){let lang=localStorage.getItem('julius_lang')||'RUKIGA';let name=localStorage.getItem('julius_customer_name')||'';let r=await fetch('/welcome?lang='+lang+'&name='+encodeURIComponent(name));let d=await r.json();document.getElementById('welcome').innerText=d.welcome;document.getElementById('chat').innerHTML='<div class=\"msg bot\">'+d.welcome+'</div>';speak(d.welcome);let saved=localStorage.getItem('julius_customer_name');if(saved) document.getElementById('nameBox').style.display='none';}loadWelcome();"
HTML_JS += "async function setLang(l){localStorage.setItem('julius_lang',l==='MIX'?'MIXED':l);let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:l})});let d=await r.json();document.getElementById('chat').innerHTML+='<div class=\"msg bot\">'+d.reply+'</div>';speak(d.reply);loadWelcome();}"
HTML_JS += "function quick(t){document.getElementById('q').value=t;send();}function toggleVoice(){voiceOn=!voiceOn;document.getElementById('voiceBtn').innerText=voiceOn?'Voice: ON':'Voice: OFF';if(!voiceOn) stopSpeak();}function speak(t){if(!voiceOn) return;window.speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(t.substring(0,500));u.lang='en-UG';u.rate=0.9;window.speechSynthesis.speak(u);}function stopSpeak(){window.speechSynthesis.cancel();}"
HTML_JS += "function listen(){let SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert('Use Chrome');return;}if(recognition){recognition.stop();return;}recognition=new SR();recognition.lang='en-UG';let btn=document.getElementById('micBtn');btn.classList.add('listening');document.getElementById('status').innerText='Listening...';recognition.onresult=function(e){document.getElementById('q').value=e.results[0][0].transcript;send();};recognition.onerror=function(){document.getElementById('status').innerText='Did not hear. Try again.';btn.classList.remove('listening');recognition=null;};recognition.onend=function(){btn.classList.remove('listening');recognition=null;};recognition.start();}"
HTML_JS += "async function send(){let q=document.getElementById('q').value;if(!q) return;let chat=document.getElementById('chat');chat.innerHTML+='<div class=\"msg user\">'+q+'</div>';document.getElementById('q').value='';document.getElementById('status').innerText='Thinking...';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});let d=await r.json();chat.innerHTML+='<div class=\"msg bot\">'+d.reply+'</div>';chat.scrollTop=chat.scrollHeight;document.getElementById('status').innerText='Tap mic and speak...';speak(d.reply);}"
HTML_JS += "async function scanDoc(){let f=document.getElementById('file').files[0];if(!f) return;let reader=new FileReader();reader.onload=async function(){let chat=document.getElementById('chat');chat.innerHTML+='<div class=\"msg user\">Scanning...</div><div class=\"msg user\"><img src=\"'+reader.result+'\"></div>';let r=await fetch('/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({image:reader.result})});let d=await r.json();chat.innerHTML+='<div class=\"msg bot\">'+d.reply+'</div>';chat.scrollTop=chat.scrollHeight;speak(d.reply);};reader.readAsDataURL(f);}"
HTML_JS += "async function reportWrong(){let last=document.querySelectorAll('.msg.bot');let bad=last[last.length-1]?last[last.length-1].innerText:'unknown';await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:'CUSTOMER SAID WRONG ANSWER: '+bad})});alert('Nimarungi! Boss will fix it');}"
HTML_JS += "document.getElementById('q').addEventListener('keypress',function(e){if(e.key==='Enter') send();});</script></body></html>"

HTML = HTML_START + HTML_JS

def get_ip():
    return request.headers.get("X-Forwarded-For", request.remote_addr).split(",")[0].strip()

def detect_lang(text):
    t = text.lower()
    if any(w in t for w in ["agandi", "oraire", "osiibire", "nimarungi", "webare", "arwaire", "omuswijja", "ninkunda"]):
        return "RUKIGA"
    if any(w in t for w in ["oli otya", "ssente", "mirembe", "mukwano", "mulwadde", "weebale"]):
        return "LUGANDA"
    if any(w in t for w in ["habari", "karibu", "asante", "sawa"]):
        return "SWAHILI"
    if any(w in t for w in ["hello", "how are you", "what is", "please", "thank you"]):
        return "ENGLISH"
    return None

def get_intent(user_msg):
    t = user_msg.lower()
    if any(w in t for w in ["arwaire", "mulwadde", "sick", "fever", "omuswijja", "pain"]):
        return "HEALTH_SICK"
    if any(w in t for w in ["enjara", "enjala", "hungry", "food", "emmere", "matooke"]):
        return "FOOD"
    if any(w in t for w in ["ssente", "money", "price", "mmeka", "pay"]):
        return "MONEY"
    if any(w in t for w in ["shomero", "essomero", "school", "study", "exam", "ple", "maths"]):
        return "SCHOOL"
    if any(w in t for w in ["musiri", "garden", "farm", "kuhinga", "rain", "enjura"]):
        return "FARMING"
    if any(w in t for w in ["agandi", "oraire", "osiibire", "oli otya", "hello", "habari"]):
        return "GREETING"
    return "GENERAL"

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/welcome")
def welcome():
    lang = request.args.get("lang", "RUKIGA").upper()
    name = request.args.get("name", "").strip()
    return jsonify({"welcome": welcome_note(lang, name)})

@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json() or {}
    img = data.get("image", "")
    if not img:
        return jsonify({"reply": "No document found."})
    lang = user_lang.get(get_ip(), "RUKIGA")
    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": "Bearer " + str(GROQ_API_KEY), "Content-Type": "application/json"}, json={"model": VISION_MODEL, "messages": [{"role": "user", "content": [{"type": "text", "text": "Read this document. LANGUAGE_MODE is " + lang + ". Answer in " + lang + " ONLY, max 3 short sentences. Use ONLY verified words. Do NOT invent."}, {"type": "image_url", "image_url": {"url": img}}]}], "temperature": 0.3, "max_tokens": 300}, timeout=45)
        j = res.json()
        if "choices" in j:
            return jsonify({"reply": j["choices"][0]["message"]["content"]})
        return jsonify({"reply": "Scan failed"})
    except Exception as e:
        return jsonify({"reply": "Scan error: " + str(e)})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_msg = (data.get("message", "") or "").strip()
    ip = get_ip()
    now = time.time()
    upper = user_msg.upper().strip()
    track_customer(ip, user_msg)
    if upper.startswith("CUSTOMER SAID WRONG ANSWER"):
        return jsonify({"reply": "Nimarungi! I will learn. Boss Julius will fix me."})
    if upper.startswith("MY NAME IS "):
        name = user_msg[11:].strip()
        name = name.split("@")[0].replace(".", " ").replace("_", " ").title()
        user_name[ip] = name
        if ip in customers_db:
            customers_db[ip]["name"] = name
        lang = user_lang.get(ip, "RUKIGA")
        if lang == "RUKIGA":
            return jsonify({"reply": "Nimarungi " + name + "! Oraire ota " + name + "?"})
        elif lang == "LUGANDA":
            return jsonify({"reply": "Gyebale " + name + "! Oli Otya " + name + "?"})
        elif lang == "SWAHILI":
            return jsonify({"reply": "Karibu " + name + "! Habari " + name + "?"})
        else:
            return jsonify({"reply": "Nice to meet you " + name + "! Hello " + name + "!"})
    if upper in ["ENGLISH", "RUKIGA", "RUNYANKORE", "LUGANDA", "SWAHILI", "MIX", "MIXED", "MIX ALL"]:
        if upper in ["MIX", "MIXED", "MIX ALL"]:
            user_lang[ip] = "MIXED"
            return jsonify({"reply": "Okay, MIX mode ON. Type ENGLISH or RUKIGA to lock again."})
        lang = "RUKIGA" if upper == "RUNYANKORE" else upper
        user_lang[ip] = lang
        msgs = {"ENGLISH": "Done. English ONLY now.", "RUKIGA": "Nimarungi. Ninkugarukamu.", "LUGANDA": "Gyebale. Ndikuddamu.", "SWAHILI": "Karibu. Nitakujibu."}
        return jsonify({"reply": msgs[lang]})
    if upper == MASTER + " FREE":
        free_unlimited.add(ip)
        return jsonify({"reply": "MASTER UNLOCKED! Boss, unlimited FREE forever."})
    if upper == MASTER + " GRANT 24H":
        paid_until[ip] = now + 24*3600
        return jsonify({"reply": "MASTER GRANTED! 24H unlimited."})
    if upper == MASTER + " LOCK":
        free_unlimited.discard(ip)
        paid_until.pop(ip, None)
        free_used[ip] = FREE_LIMIT
        return jsonify({"reply": "MASTER LOCKED!"})
    if upper == MASTER + " STATUS":
        return jsonify({"reply": "STATUS: Free " + str(free_used.get(ip, 0)) + "/" + str(FREE_LIMIT) + " | Lang " + user_lang.get(ip, "RUKIGA") + " | Name " + user_name.get(ip, "?") + " | Customers " + str(len(customers_db))})
    if upper == MASTER + " RESET":
        free_used.clear()
        paid_until.clear()
        used_tx.clear()
        pending_payments.clear()
        chat_history.clear()
        return jsonify({"reply": "MASTER RESET DONE!"})
    if upper == MASTER + " PRICE":
        return jsonify({"reply": PRICE_TEXT})
    if upper == MASTER + " CUSTOMERS":
        if not customers_db:
            return jsonify({"reply": "No customers yet."})
        txt = "YOUR CUSTOMERS: " + str(len(customers_db)) + " Total\n\n"
        for i, (cip, c) in enumerate(list(customers_db.items())[-20:], 1):
            status = "PAID" if c["paid"] else "FREE " + str(c["free_used"]) + "/" + str(FREE_LIMIT)
            txt += str(i) + ". " + c["name"] + " | " + c["lang"] + " | " + status + " | Chats: " + str(c["total_chats"]) + "\n   Last: " + c["last_msg"] + "\n   Seen: " + c["last_seen"] + "\n\n"
        return jsonify({"reply": txt})
    if upper == MASTER + " CUSTOMERS ALL":
        if not customers_db:
            return jsonify({"reply": "No customers yet."})
        txt = "ALL CUSTOMERS: " + str(len(customers_db)) + "\n\n"
        for i, (cip, c) in enumerate(customers_db.items(), 1):
            status = "PAID" if c["paid"] else "FREE"
            txt += str(i) + ". " + c["name"] + " | " + c["lang"] + " | " + status + " | Chats " + str(c["total_chats"]) + "\n"
        return jsonify({"reply": txt})
    if upper == MASTER + " CUSTOMERS PAID":
        paid_list = {k: v for k, v in customers_db.items() if v["paid"]}
        if not paid_list:
            return jsonify({"reply": "No PAID customers yet."})
        txt = "PAID CUSTOMERS: " + str(len(paid_list)) + "\n\n"
        for i, (cip, c) in enumerate(paid_list.items(), 1):
            txt += str(i) + ". " + c["name"] + " | " + c["lang"] + " | Chats " + str(c["total_chats"]) + " | Last: " + c["last_msg"] + "\n"
        return jsonify({"reply": txt})
    if upper == MASTER + " CUSTOMERS TODAY":
        today = uganda_time().strftime("%d %b %Y")
        today_list = {k: v for k, v in customers_db.items() if today in v["last_seen"]}
        if not today_list:
            return jsonify({"reply": "No customers TODAY yet."})
        txt = "TODAY: " + str(len(today_list)) + " customers\n\n"
        for i, (cip, c) in enumerate(today_list.items(), 1):
            txt += str(i) + ". " + c["name"] + " | " + c["lang"] + " | Chats " + str(c["total_chats"]) + "\n"
        return jsonify({"reply": txt})
    if upper == MASTER + " CUSTOMERS CLEAR":
        customers_db.clear()
        return jsonify({"reply": "Customer list cleared."})
    if upper == MASTER + " PENDING":
        if not pending_payments:
            return jsonify({"reply": "No pending payments."})
        txt = "PENDING PAYMENTS:\n"
        for tx, p in pending_payments.items():
            txt += "Tx " + tx + " | Plan " + p["plan"] + " | Name " + p["name"] + " | Approve: " + MASTER + " APPROVE " + tx + "\n"
        return jsonify({"reply": txt})
    if upper.startswith(MASTER + " APPROVE "):
        tx = upper.split()[-1]
        if tx not in pending_payments:
            return jsonify({"reply": "Tx not found. Type " + MASTER + " PENDING"})
        p = pending_payments.pop(tx)
        used_tx.add(tx)
        paid_until[p["ip"]] = now + PLANS[p["plan"]]["days"]*24*3600
        if p["ip"] in customers_db:
            customers_db[p["ip"]]["paid"] = True
        return jsonify({"reply": "APPROVED! Tx " + tx + " | Plan " + p["plan"] + " | Customer " + p["name"]})
    if upper.startswith(MASTER + " BROADCAST "):
        msg = user_msg[len(MASTER)+11:].strip()
        broadcast_msg["text"] = msg
        return jsonify({"reply": "BROADCAST SENT: " + msg})
    if upper == MASTER + " CLEAR BROADCAST":
        broadcast_msg["text"] = ""
        return jsonify({"reply": "Broadcast cleared."})
    if upper.startswith("PAY "):
        parts = upper.split()
        if len(parts) < 3:
            return jsonify({"reply": "Type: PAY + PLAN + TxID Example: PAY MONTH 123456"})
        plan = parts[1]
        tx = parts[2]
        if plan not in PLANS:
            return jsonify({"reply": "Wrong plan. Use: DAY WEEK MONTH FAMILY YEAR FRIENDS"})
        if tx in used_tx:
            return jsonify({"reply": "This TxID was already used!"})
        if tx in pending_payments:
            return jsonify({"reply": "Your payment is waiting for Boss approval."})
        pending_payments[tx] = {"plan": plan, "ip": ip, "name": user_name.get(ip, "Customer"), "time": now}
        return jsonify({"reply": "Payment received! Tx " + tx + " | Plan " + PLANS[plan]["label"] + " | Waiting for Boss to approve."})
    is_paid = ip in free_unlimited or paid_until.get(ip, 0) > now
    if not is_paid:
        used = free_used.get(ip, 0)
        if used >= FREE_LIMIT:
            return jsonify({"reply": "FREE TRIAL FINISHED!\n\n" + PRICE_TEXT})
        free_used[ip] = used + 1
    if ip not in user_lang:
        detected = detect_lang(user_msg)
        if detected:
            user_lang[ip] = detected
    lang = user_lang.get(ip, "RUKIGA")
    intent = get_intent(user_msg)
    is_translate = any(w in upper for w in ["TRANSLATE", "GARURA", "SHOBORORA", "VVUUNULA", "TAFSIRI", "HOW DO YOU SAY"])
    if ip not in chat_history:
        chat_history[ip] = []
    chat_history[ip].append({"role": "user", "content": user_msg})
    chat_history[ip] = chat_history[ip][-10:]
    lang_instruction = "LANGUAGE_MODE is " + lang + ". USER NAME is " + user_name.get(ip, "Friend") + ". INTENT is " + intent + ". Answer in " + lang + " ONLY. Max 3 short sentences. "
    if is_translate:
        lang_instruction += "TRANSLATE MODE ON: Show Original | Translation | Pronunciation."
    else:
        lang_instruction += "Do NOT translate, do NOT mix. Understand MEANING, give HELP."
    if not GROQ_API_KEY:
        return jsonify({"reply": "Brain resting: GROQ_API_KEY missing."})
    try:
        messages = [{"role": "system", "content": BASE_PROMPT + " " + lang_instruction}]
        messages += chat_history[ip]
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": "Bearer " + str(GROQ_API_KEY), "Content-Type": "application/json"}, json={"model": MODEL, "messages": messages, "temperature": 0.3, "max_tokens": 200}, timeout=30)
        j = res.json()
        if "choices" in j:
            ai_reply = j["choices"][0]["message"]["content"]
            chat_history[ip].append({"role": "assistant", "content": ai_reply})
            chat_history[ip] = chat_history[ip][-10:]
            left = "Unlimited" if is_paid else str(FREE_LIMIT - free_used.get(ip, 0)) + " free left"
            return jsonify({"reply": ai_reply + "\n\n[" + left + "]"})
        return jsonify({"reply": "Groq said: " + str(j)})
    except Exception as e:
        return jsonify({"reply": "Sorry: " + str(e)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
