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
    "DAY": {"price": 500, "days": 1, "label": "DAY - 500 UGX - 24H Unlimited"},
    "WEEK": {"price": 2500, "days": 7, "label": "WEEK - 2,500 UGX - 7 Days"},
    "MONTH": {"price": 5000, "days": 30, "label": "MONTH - 5,000 UGX - 30 Days"},
    "FAMILY": {"price": 10000, "days": 30, "label": "FAMILY MONTH - 10,000 UGX - You + 5 Friends, 30 Days"},
    "YEAR": {"price": 50000, "days": 365, "label": "YEAR UNLIMITED - 50,000 UGX - 365 Days"},
    "FRIENDS": {"price": 50000, "days": 365, "label": "FRIENDS YEAR - 50,000 UGX - For Friends Group"},
}

free_used = {}
paid_until = {}
free_unlimited = set()
used_tx = set()
pending_payments = {}  # TxID -> {plan, ip, name, time}
broadcast_msg = {"text": ""}
user_lang = {}
user_memory = {}
user_name = {}

def uganda_time():
    return datetime.now(timezone.utc) + timedelta(hours=3)

# ============================================
# UNESCO RUNYANKORE-RUKIGA DICTIONARY ONLY
# ============================================
RUKIGA_DICT = "muriyo=are you there?, nimarungi=I am fine, omwebazyo=evening 4-7pm, omushekye=dawn, okubuuza=to ask, okwakura=to greet, okugarukamu=to answer back, omuzaire=parent, omwana=child, amaizi=water, obusingye=peace, obwengye=knowledge"

def welcome_note(lang="RUKIGA", name=""):
    h = uganda_time().hour
    b = ""
    if broadcast_msg["text"]:
        if lang == "RUKIGA":
            b = f"\n\n📣 Obatumwa bwa Boss Julius: {broadcast_msg['text']}"
        elif lang == "LUGANDA":
            b = f"\n\n📣 Obubaka bwa Boss Julius: {broadcast_msg['text']}"
        elif lang == "SWAHILI":
            b = f"\n\n📣 Ujumbe wa Boss Julius: {broadcast_msg['text']}"
        else:
            b = f"\n\n📣 Message from Boss Julius: {broadcast_msg['text']}"
    n = f" {name}" if name else ""
    if lang == "RUKIGA":
        if 5 <= h < 12:
            return f"Muriyo{n}?\nOmushekye.\nEkyo okubuuza, ninyija kukugarukamu.{b}"
        elif 12 <= h < 17:
            return f"Muriyo{n}?\nNimarungi.\nEkyo okubuuza, ninyija kukugarukamu.{b}"
        elif 17 <= h < 21:
            return f"Muriyo{n}?\nOmwebazyo.\nEkyo okubuuza, ninyija kukugarukamu.{b}"
        else:
            return f"Muriyo{n}?\nEkyo okubuuza, ninyija kukugarukamu.{b}"
    if lang == "LUGANDA":
        if 5 <= h < 12:
            return f"Oli Otya{n}?\nOsibye Otya?\nEkyo kyobuuza, ndikuddamu.{b}"
        elif 12 <= h < 17:
            return f"Oli Otya{n}?\nOsibye Otya?\nEkyo kyobuuza, ndikuddamu.{b}"
        elif 17 <= h < 21:
            return f"Oli Otya{n}?\nOsibye Otya?\nEkyo kyobuuza, ndikuddamu.{b}"
        else:
            return f"Oli Otya{n}?\nEkyo kyobuuza, ndikuddamu.{b}"
    if lang == "SWAHILI":
        if 5 <= h < 12:
            return f"Habari{n}?\nAsubuhi Njema!\nChochote unachouliza, nitakujibu.{b}"
        elif 12 <= h < 17:
            return f"Habari{n}?\nMchana Mwema!\nChochote unachouliza, nitakujibu.{b}"
        elif 17 <= h < 21:
            return f"Habari{n}?\nJioni Njema!\nChochote unachouliza, nitakujibu.{b}"
        else:
            return f"Habari{n}?\nUsiku Mwema!\nChochote unachouliza, nitakujibu.{b}"
    if lang == "MIXED":
        return f"Muriyo{n}? / Oli Otya{n}? / Habari{n}? / Hello{n}!\nEkyo okubuuza, ninyija kukugarukamu.{b}"
    # ENGLISH
    if 5 <= h < 12:
        return f"Hello{n}, Good Morning!\nWhatever you ask, I will answer you.{b}"
    elif 12 <= h < 17:
        return f"Hello{n}, Good Afternoon!\nWhatever you ask, I will answer you.{b}"
    elif 17 <= h < 21:
        return f"Hello{n}, Good Evening!\nWhatever you ask, I will answer you.{b}"
    else:
        return f"Hello{n}, Good Night!\nWhatever you ask, I will answer you.{b}"

BASE_PROMPT = """You are Julius Smart Brain - No.1 AI in Uganda, from Kabale. Julius is the BOSS/OWNER, not the customer. Call customer by THEIR name only.

STRICT LANGUAGE LOCK - NEVER BREAK:
- If LANGUAGE_MODE is RUKIGA: RUKIGA ONLY. Use ONLY UNESCO dictionary: muriyo, nimarungi, omwebazyo, omushekye, okubuuza, okwakura, okugarukamu, omuzaire, omwana, amaizi, obusingye, obwengye. NO English, NO Luganda, NO Swahili. FORBIDDEN: Muraho, Mwasuze, Mwashwere, Mwairebire, Muramure, Otwakwatsire, Nkugarukemu.
- If LUGANDA: LUGANDA ONLY. No Rukiga, No English, No Swahili.
- If SWAHILI: SWAHILI ONLY. No Rukiga, No English, No Luganda.
- If ENGLISH: ENGLISH ONLY. No Rukiga, No Luganda, No Swahili.
- If MIXED: ONLY NOW you can mix. Customer must type MIX to unlock.
- TRANSLATE MODE: ONLY when user says translate/garura/shoborora/vvuunula/tafsiri/how do you say. Then show Original | Translation | Pronunciation (syllables). After translation, return to single locked language.
- If word not in dictionary, say in SAME language: 'Not in my dictionary'.
- UGANDA EXPERT: MTN 0794685901, Airtel 0741408735, UGX, Kabale, Kampala, matooke, boda, PLE, UCE, UACE, farming, health, land.
- VOICE: Keep answers SHORT - max 3 sentences. Simple words. Warm, respectful.
"""

PRICE_TEXT = """💰 EBICIRO / PRICES / BEI:
1. DAY - 500 UGX - 24H - PAY DAY <TxID>
2. WEEK - 2,500 UGX - 7 Days - PAY WEEK <TxID>
3. MONTH - 5,000 UGX - 30 Days - PAY MONTH <TxID>
4. FAMILY MONTH - 10,000 UGX - You + 5 Friends - PAY FAMILY <TxID>
5. YEAR - 50,000 UGX - 365 Days - PAY YEAR <TxID>
6. FRIENDS YEAR - 50,000 UGX - PAY FRIENDS <TxID>
Pay: MTN 0794685901 | Airtel 0741408735
Then type PAY + PLAN + TxID. Boss will approve you."""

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
.namebox{max-width:650px;margin:auto;background:#22c55e;padding:12px;border-radius:10px;color:white}
img{max-width:100%;border-radius:10px}
</style>
</head>
<body>
<h1>🧠 Julius Smart Brain <span class="badge">🥇 No.1 in Uganda</span></h1>
<p>🇺🇬 Rukiga • Luganda • Swahili • English | 🎤 Voice | 📄 Scan | 🔁 Translate</p>
<div id="nameBox" class="namebox">
<b>Muriyo! What is your name / email?</b><br>
<input id="userEmail" placeholder="Example: tom@gmail.com or Tom" style="color:black">
<button onclick="saveName()" style="background:white;color:#22c55e">Save My Name ✅</button>
<p id="nameSaved" style="font-size:12px"></p>
</div>
<p id="welcome">Loading...</p>
<div class="paybox">💰 DAY 500 | WEEK 2500 | MONTH 5000 | FAMILY 10000 (You+5) | YEAR 50000<br>Pay: MTN 0794685901 | Airtel 0741408735 | Type: PAY MONTH + TxID</div>
<div>
<button onclick="setLang('RUKIGA')" style="background:#22c55e;color:white">🇺🇬 Rukiga</button>
<button onclick="setLang('LUGANDA')" style="background:#eab308;color:black">🟡 Luganda</button>
<button onclick="setLang('SWAHILI')" style="background:#f97316;color:white">🟠 Swahili</button>
<button onclick="setLang('ENGLISH')" style="background:#2563eb;color:white">🇬🇧 English</button>
<button onclick="setLang('MIX')" style="background:#a855f7;color:white">🔀 Mix</button>
</div>
<div id="status">Tap 🎤 and speak...</div>
<div id="chat"></div>
<br>
<input id="q" placeholder="Type, speak, TRANSLATE, or PAY...">
<button id="micBtn" onclick="listen()">🎤</button>
<button onclick="send()" style="background:#22c55e">Send</button>
<br><br>
<button onclick="toggleVoice()" id="voiceBtn" style="background:#a855f7;color:white">🔊 Voice: ON</button>
<button onclick="stopSpeak()" style="background:#64748b;color:white">⏹ Stop</button>
<button onclick="document.getElementById('file').click()" style="background:#0ea5e9;color:white">📄 Scan Document</button>
<input type="file" id="file" accept="image/*" style="display:none" onchange="scanDoc()">
<br><br>
<div>
<button onclick="quick('Muriyo?')" style="background:#334155;color:white">👋 Muriyo?</button>
<button onclick="quick('Translate water to Rukiga')" style="background:#334155;color:white">🔁 Translate Water</button>
<button onclick="quick('What is malaria?')" style="background:#334155;color:white">🩺 Malaria?</button>
<button onclick="quick('How to grow matooke?')" style="background:#334155;color:white">🍌 Matooke</button>
<button onclick="quick('Help me with PLE maths')" style="background:#334155;color:white">📚 PLE Maths</button>
</div>
<script>
let voiceOn=true; let recognition=null;
function saveName(){
  let val=document.getElementById('userEmail').value.trim();
  if(!val) return alert('Please type your name or email');
  let name = val.includes('@') ? val.split('@')[0] : val;
  name = name.charAt(0).toUpperCase() + name.slice(1).toLowerCase();
  name = name.replace(/[._]/g,' ').replace(/[0-9]/g,'').trim();
  localStorage.setItem('julius_customer_name', name);
  localStorage.setItem('julius_customer_email', val);
  document.getElementById('nameSaved').innerText='Nimarungi '+name+'! I will remember you!';
  fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:'MY NAME IS '+name})});
  document.getElementById('nameBox').style.display='none';
  loadWelcome();
}
async function loadWelcome(){
  let lang=localStorage.getItem('julius_lang')||'RUKIGA';
  let name=localStorage.getItem('julius_customer_name')||'';
  let r=await fetch('/welcome?lang='+lang+'&name='+encodeURIComponent(name));
  let d=await r.json();
  document.getElementById('welcome').innerText=d.welcome;
  document.getElementById('chat').innerHTML='<div class="msg bot">'+d.welcome+'</div>';
  speak(d.welcome);
  let saved=localStorage.getItem('julius_customer_name');
  if(saved) document.getElementById('nameBox').style.display='none';
}
loadWelcome();
async function setLang(l){
  localStorage.setItem('julius_lang', l==='MIX'?'MIXED':l);
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:l})});
  let d=await r.json();
  document.getElementById('chat').innerHTML+='<div class="msg bot">'+d.reply+'</div>'; speak(d.reply); loadWelcome();
}
function quick(t){ document.getElementById('q').value=t; send(); }
function toggleVoice(){ voiceOn=!voiceOn; document.getElementById('voiceBtn').innerText=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF'; if(!voiceOn) stopSpeak(); }
function speak(t){ if(!voiceOn) return; window.speechSynthesis.cancel(); let u=new SpeechSynthesisUtterance(t.substring(0,500)); u.lang='en-UG'; u.rate=0.9; window.speechSynthesis.speak(u); }
function stopSpeak(){ window.speechSynthesis.cancel(); }
function listen(){
  let SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SR){ alert('Use Chrome on Android for voice.'); return; }
  if(recognition){ recognition.stop(); return; }
  recognition=new SR(); recognition.lang='en-UG';
  let btn=document.getElementById('micBtn'); btn.classList.add('listening'); document.getElementById('status').innerText='🎧 Listening... Speak now!';
  recognition.onresult=function(e){ document.getElementById('q').value=e.results[0][0].transcript; send(); };
  recognition.onerror=function(){ document.getElementById('status').innerText='Did not hear. Try again.'; btn.classList.remove('listening'); recognition=null; };
  recognition.onend=function(){ btn.classList.remove('listening'); recognition=null; };
  recognition.start();
}
async function send(){
  let q=document.getElementById('q').value; if(!q) return;
  let chat=document.getElementById('chat'); chat.innerHTML+='<div class="msg user">'+q+'</div>'; document.getElementById('q').value='';
  document.getElementById('status').innerText='Thinking...';
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});
  let d=await r.json(); chat.innerHTML+='<div class="msg bot">'+d.reply+'</div>'; chat.scrollTop=chat.scrollHeight;
  document.getElementById('status').innerText='Tap 🎤 and speak...'; speak(d.reply);
}
async function scanDoc(){
  let f=document.getElementById('file').files[0]; if(!f) return;
  let reader=new FileReader();
  reader.onload=async function(){
    let chat=document.getElementById('chat'); chat.innerHTML+='<div class="msg user">📄 Scanning document...</div><div class="msg user"><img src="'+reader.result+'"></div>';
    let r=await fetch('/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({image:reader.result})});
    let d=await r.json(); chat.innerHTML+='<div class="msg bot">'+d.reply+'</div>'; chat.scrollTop=chat.scrollHeight; speak(d.reply);
  };
  reader.readAsDataURL(f);
}
document.getElementById('q').addEventListener('keypress',function(e){ if(e.key==='Enter') send(); });
</script>
</body>
</html>
"""

def get_ip():
    return request.headers.get("X-Forwarded-For", request.remote_addr).split(",")[0].strip()

def detect_lang(text):
    t = text.lower()
    if any(w in t for w in ["muriyo","nimarungi","omwebazyo","okubuuza","okugarukamu","omushekye","ekyo"]):
        return "RUKIGA"
    if any(w in t for w in ["oli otya","gyebale","ssente","mirembe","mukwano","ndikuddamu","kyobuuza"]):
        return "LUGANDA"
    if any(w in t for w in ["habari","karibu","asante","pole","sawa","nitakujibu"]):
        return "SWAHILI"
    if any(w in t for w in ["hello","how are you","what is","please","thank you"]):
        return "ENGLISH"
    return None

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
        res = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={"model": VISION_MODEL, "messages": [{"role": "user", "content": [
                {"type": "text", "text": f"Read this document. LANGUAGE_MODE is {lang}. STRICT: Answer in {lang} ONLY. If RUKIGA, use ONLY dictionary: {RUKIGA_DICT}. Do NOT invent. If word not in dictionary, say not in dictionary in same language. Transcribe exactly, then explain simply for Ugandan farmer/student."},
                {"type": "image_url", "image_url": {"url": img}}]}],
            "temperature": 0.3, "max_tokens": 1000}, timeout=45)
        j = res.json()
        if "choices" in j:
            return jsonify({"reply": j["choices"][0]["message"]["content"]})
        return jsonify({"reply": f"Scan failed: {j}"})
    except Exception as e:
        return jsonify({"reply": f"Scan error: {e}"})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_msg = (data.get("message", "") or "").strip()
    ip = get_ip()
    now = time.time()
    upper = user_msg.upper().strip()

    # SAVE NAME FROM EMAIL / NAME
    if upper.startswith("MY NAME IS "):
        name = user_msg[11:].strip()
        name = name.split("@")[0].replace(".", " ").replace("_", " ").title()
        user_name[ip] = name
        lang = user_lang.get(ip, "RUKIGA")
        if lang == "RUKIGA":
            return jsonify({"reply": f"Nimarungi {name}! Muriyo {name}? Ekyo okubuuza, ninyija kukugarukamu."})
        elif lang == "LUGANDA":
            return jsonify({"reply": f"Gyebale {name}! Oli Otya {name}? Ekyo kyobuuza, ndikuddamu."})
        elif lang == "SWAHILI":
            return jsonify({"reply": f"Karibu {name}! Habari {name}? Chochote unachouliza, nitakujibu."})
        elif lang == "MIXED":
            return jsonify({"reply": f"Nimarungi {name}! Muriyo {name}? I will remember you!"})
        else:
            return jsonify({"reply": f"Nice to meet you {name}! Hello {name}! Whatever you ask, I will answer you."})

    # LANGUAGE SWITCH - ONLY if customer types it
    if upper in ["ENGLISH", "RUKIGA", "RUNYANKORE", "LUGANDA", "SWAHILI", "MIX", "MIXED", "MIX ALL"]:
        if upper in ["MIX", "MIXED", "MIX ALL"]:
            user_lang[ip] = "MIXED"
            return jsonify({"reply": "Okay, MIX mode ON. Now I can mix. Type ENGLISH or RUKIGA to lock again."})
        lang = "RUKIGA" if upper == "RUNYANKORE" else upper
        user_lang[ip] = lang
        msgs = {
            "ENGLISH": "Done. English ONLY now.",
            "RUKIGA": "Nimarungi. Ekyo okubuuza, ninyija kukugarukamu.",
            "LUGANDA": "Gyebale. Ekyo kyobuuza, ndikuddamu.",
            "SWAHILI": "Karibu. Chochote unachouliza, nitakujibu.",
        }
        return jsonify({"reply": msgs[lang]})

    # MASTER CODES - ONLY YOU, BOSS JULIUS
    if upper == f"{MASTER} FREE":
        free_unlimited.add(ip)
        return jsonify({"reply": "✅ MASTER UNLOCKED! Boss, unlimited FREE forever."})
    if upper == f"{MASTER} GRANT 24H":
        paid_until[ip] = now + 24*3600
        return jsonify({"reply": "✅ MASTER GRANTED! 24H unlimited."})
    if upper == f"{MASTER} LOCK":
        free_unlimited.discard(ip); paid_until.pop(ip, None); free_used[ip] = FREE_LIMIT
        return jsonify({"reply": "🔒 MASTER LOCKED!"})
    if upper == f"{MASTER} STATUS":
        return jsonify({"reply": f"📊 STATUS: Free {free_used.get(ip,0)}/{FREE_LIMIT} | Lang {user_lang.get(ip,'RUKIGA')} | Name {user_name.get(ip,'?')} | Unlimited {ip in free_unlimited} | Paid {paid_until.get(ip,0)} | Pending {len(pending_payments)} | Used Tx {len(used_tx)}"})
    if upper == f"{MASTER} RESET":
        free_used.clear(); paid_until.clear(); used_tx.clear(); pending_payments.clear()
        return jsonify({"reply": "✅ MASTER RESET DONE!"})
    if upper == f"{MASTER} PRICE":
        return jsonify({"reply": PRICE_TEXT})
    if upper == f"{MASTER} PENDING":
        if not pending_payments:
            return jsonify({"reply": "No pending payments."})
        txt = "📋 PENDING PAYMENTS:\n"
        for tx, p in pending_payments.items():
            txt += f"Tx {tx} | Plan {p['plan']} | Name {p['name']} | Approve: {MASTER} APPROVE {tx}\n"
        return jsonify({"reply": txt})
    if upper.startswith(f"{MASTER} APPROVE "):
        tx = upper.split()[-1]
        if tx not in pending_payments:
            return jsonify({"reply": f"❌ Tx {tx} not found. Type {MASTER} PENDING to see list."})
        p = pending_payments.pop(tx)
        used_tx.add(tx)
        paid_until[p["ip"]] = now + PLANS[p["plan"]]["days"]*24*3600
        return jsonify({"reply": f"✅ APPROVED! Tx {tx} | Plan {p['plan']} | Customer {p['name']} unlocked for {PLANS[p['plan']]['days']} days!"})
    if upper.startswith(f"{MASTER} BROADCAST "):
        msg = user_msg[len(MASTER)+11:].strip()
        broadcast_msg["text"] = msg
        return jsonify({"reply": f"📣 BROADCAST SENT! All customers will see:\n\n'{msg}'\n\nTo clear: {MASTER} CLEAR BROADCAST"})
    if upper == f"{MASTER} CLEAR BROADCAST":
        broadcast_msg["text"] = ""
        return jsonify({"reply": "✅ Broadcast cleared."})

    # PAYMENT - SAFE: Customer sends, Boss approves, No Fake TxID
    if upper.startswith("PAY "):
        parts = upper.split()
        if len(parts) < 3:
            return jsonify({"reply": "Type: PAY + PLAN + TxID\nExample: PAY MONTH 1234567890\nPlans: DAY WEEK MONTH FAMILY YEAR FRIENDS"})
        plan = parts[1]; tx = parts[2]
        if plan not in PLANS:
            return jsonify({"reply": "Wrong plan. Use: DAY WEEK MONTH FAMILY YEAR FRIENDS"})
        if tx in used_tx:
            return jsonify({"reply": "❌ This Transaction ID was already used! Use NEW Transaction ID."})
        if tx in pending_payments:
            return jsonify({"reply": "⏳ Your payment is waiting for Boss approval. Please wait a little. Boss will approve you soon."})
        pending_payments[tx] = {"plan": plan, "ip": ip, "name": user_name.get(ip, "Customer"), "time": now}
        return jsonify({"reply": f"✅ Payment received! Tx {tx} | Plan {PLANS[plan]['label']}\n⏳ Waiting for Boss Julius to approve. You will be unlocked soon!\nBoss, check MTN SMS, then approve."})

    # FREE LIMIT
    is_paid = ip in free_unlimited or paid_until.get(ip, 0) > now
    if not is_paid:
        used = free_used.get(ip, 0)
        if used >= FREE_LIMIT:
            return jsonify({"reply": f"💰 FREE TRIAL FINISHED!\n\n{PRICE_TEXT}"})
        free_used[ip] = used + 1

    # LANGUAGE: Detect once, then LOCK - Never auto-switch, never mix
    if ip not in user_lang:
        detected = detect_lang(user_msg)
        if detected:
            user_lang[ip] = detected
    lang = user_lang.get(ip, "RUKIGA")
    is_translate = any(w in upper for w in ["TRANSLATE", "TRANSLATION", "GARURA", "SHOBORORA", "VVUUNULA", "TAFSIRI", "HOW DO YOU SAY"])
    lang_instruction = f"LANGUAGE_MODE is {lang}. USER NAME is {user_name.get(ip,'Friend')}. LAST MESSAGE was: {user_memory.get(ip,'none')}. STRICT: Answer in {lang} ONLY. No other language. " + ("TRANSLATE MODE ON: Show Original | Translation | Pronunciation (syllables), then return to single language." if is_translate else "Do NOT translate, do NOT mix.")
    user_memory[ip] = user_msg[:200]

    if not GROQ_API_KEY:
        return jsonify({"reply": "Brain resting: GROQ_API_KEY missing."})
    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
            json={"model": MODEL, "messages": [{"role": "system", "content": BASE_PROMPT + "\n" + lang_instruction}, {"role": "user", "content": user_msg}], "temperature": 0.5, "max_tokens": 600},
            timeout=30)
        j = res.json()
        if "choices" in j:
            left = "Unlimited ♾️" if is_paid else f"{FREE_LIMIT - free_used.get(ip,0)} free left"
            return jsonify({"reply": j["choices"][0]["message"]["content"] + f"\n\n[{left}]"})
        return jsonify({"reply": f"Groq said: {j}"})
    except Exception as e:
        return jsonify({"reply": f"Sorry: {str(e)}"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
