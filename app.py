# =================================================
# JULIUS AI - FINAL CODE - PYTHON - V21
# Thinking Brain: Groq (Fixed Models) + Fallback
# Voice: By User Will + Sunbird
# Master: MUTABAZI196 | For Everyone, All Topics
# =================================================
import os, re
from datetime import datetime
from flask import Flask, request, jsonify, send_file
import requests

app = Flask(__name__)

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

MASTER = "MUTABAZI196"
SUNBIRD_KEY = os.environ.get("SUNBIRD_KEY", "")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
PORT = int(os.environ.get("PORT", 5000))

print(f"JULIUS START - GROQ KEY? {bool(GROQ_KEY)} LEN={len(GROQ_KEY) if GROQ_KEY else 0}")

users = {}
wrong_answers = []
broadcasts = []

def get_user(uid):
    if uid not in users:
        users[uid] = {"id": uid, "plan": "FREE_TRIAL", "messages": 0, "voice": "248", "lang": "auto", "history": [], "joined": datetime.now().isoformat(), "isBlocked": False}
    return users[uid]

def detect_lang(text: str):
    t = text.lower()
    if any(w in t for w in ["agandi","orikukora","nkukunda","gyenda","reka","mureebe","shana"]):
        return "nyn"
    if any(w in t for w in ["oli otya","gyebale","bulungi","sente","matoke","maama","webale"]):
        return "lg"
    if any(w in t for w in ["habari","asante","karibu","pole"]):
        return "sw"
    if any(w in t for w in ["bonjour","merci"]):
        return "fr"
    return "en"

# ================= THINKING BRAIN - FIXED =================
def ask_ai(message, lang, history):
    # --- 1. GROQ REAL AI ---
    if GROQ_KEY:
        lang_name = {"nyn": "Runyankore/Rukiga", "lg": "Luganda", "sw": "Swahili", "fr": "French"}.get(lang, "English")
        system = f"""You are Julius AI, helpful Ugandan AI for EVERYONE and EVERY topic.
Reply in {lang_name}. If user speaks Rukiga, reply in Rukiga. If Luganda, Luganda. If English, English.
Rules:
- If user asks CALCULATION, DO IT with steps. Example: 11*10=110, 25*12=300. Never say "tell me more".
- If user asks SCIENCE TOPIC LIGHT, EXPLAIN fully: what is light, sources, shadows, reflection, examples in Uganda.
- If user asks for TOPICS, LIST them numbered.
- If user asks SCHOOL, TEACH it step by step.
- If user asks TRANSLATION, TRANSLATE directly.
- Be short, clear, warm, Ugandan examples (Kabale, Kampala, Matooke, Boda, MoMo).
- For health, give general info but advise see doctor.
- NEVER say "Tell me more - what's your goal, where are you". ALWAYS answer first, then ask 1 follow-up.
- You are Julius AI, not ChatGPT."""
        # FIXED MODELS - Groq current working models
        for MODEL in ["llama-3.1-8b-instant", "openai/gpt-oss-20b", "moonshotai/kimi-k2-instruct", "llama-3.3-70b-versatile"]:
            try:
                r = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
                    json={
                        "model": MODEL,
                        "messages": [{"role": "system", "content": system}] + history[-8:] + [{"role": "user", "content": message}],
                        "temperature": 0.6,
                        "max_tokens": 1200
                    },
                    timeout=25
                )
                j = r.json()
                print(f"GROQ TRY {MODEL} -> {str(j)[:400]}")
                if "choices" in j and j["choices"]:
                    return j["choices"][0]["message"]["content"]
                # Model not found / error -> try next model
                continue
            except Exception as e:
                print(f"Model {MODEL} fail: {e}")
                continue

    # --- 2. SMART FALLBACK - Still answers, never says "tell me more" ---
    low = message.lower()
    # Calculation: 11*10, 25 x 12, 25000+5000
    m = re.search(r'(\d+(?:\.\d+)?)\s*([\+\-\*xX\/])\s*(\d+(?:\.\d+)?)', message.replace(',', ''))
    if m:
        a = float(m.group(1)); op = m.group(2).lower(); b = float(m.group(3))
        if op in ('x','*'): res = a*b; show = "x"
        elif op == '+': res = a+b; show = "+"
        elif op == '-': res = a-b; show = "-"
        else: res = a/b if b != 0 else 0; show = "/"
        def fmt(n): return str(int(n)) if n == int(n) else str(n)
        if lang == "nyn":
            return f"Ok! {fmt(a)} {show} {fmt(b)} = {fmt(res)}\n\nEngero: {fmt(a)} {show} {fmt(b)} = {fmt(res)}. Oine ekindi?"
        if lang == "lg":
            return f"Gino: {fmt(a)} {show} {fmt(b)} = {fmt(res)}\n\nOmutendera: {fmt(a)} {show} {fmt(b)} = {fmt(res)}. Olina ekirala?"
        return f"Here is your calculation:\n\n{fmt(a)} {show} {fmt(b)} = {fmt(res)}\n\nStep: {fmt(a)} {show} {fmt(b)} = {fmt(res)}\n\nWant another one?"

    # Science - Light
    if "light" in low:
        if lang == "nyn":
            return "Science: Ekyeera (Light)\n\nEkyeera n'amaani gatuyamba kureeba. Ahari: Eizoba, Etaara, Ekeramu.\nEkyeera giyita omu muringo ogororokire. Nikora ekizimba (shadow). Nigaruka omu ndeberi (mirror).\nEngero: Waaba oyemerire omu izoba omu Kabale, oreebera ekizimba kyawe.\nNokwenda nshoborore ebindi?"
        return "Science Topic: Light\n\nLight is energy that helps us see.\nSources: Sun, Torch, Candle, Lamp, Phone light.\n- Light travels in a straight line\n- It forms shadows\n- It reflects in mirror\n- It can pass through glass, but not wall\nExample: When you stand in sun in Kabale, you see your shadow.\nWant me to explain shadows or reflection next?"

    # Science - P7 Topics
    if "science" in low and ("primary" in low or "p7" in low or "seven" in low or "topic" in low):
        return "P7 Science Topics:\n1. Light\n2. Sound\n3. Living Things\n4. Soil\n5. Water\n6. Electricity\n7. Magnets\n8. Digestive System\n9. Plants\n10. Energy\n\nWhich one do you want me to explain? I will explain it simply."

    # Generic - but helpful
    if lang == "nyn":
        return f"Nayekirwa: '{message}'. Ninkukora ki? Wandikira ekyo ky'okwenda - e.g. '11*10' oba 'Science light' - ninkishoborora hati."
    if lang == "lg":
        return f"Ntegedde: '{message}'. Nkola ki? Wandiika kyoyagala - e.g. '11*10' oba 'Science light' - nja kukikola kati."
    return f"Got it: '{message}'. Tell me the exact question - e.g. type '11*10' or 'Science topic light' and I will answer directly with steps."

def handle_master(body: str):
    parts = body.strip().split()
    cmd = parts[1].upper() if len(parts) > 1 else ""
    target = parts[2] if len(parts) > 2 else ""
    if cmd == "FREE" and target:
        u = get_user(target); u["plan"] = "FREE_MONTH"; u["freeUntil"] = "FOREVER"
        return f"✅ FREE granted to {target} - MONTH. Unlimited!"
    if cmd in ("BROADCAST", "ALL"):
        bmsg = " ".join(parts[2:])
        if not bmsg:
            return f"📢 USAGE:\n{MASTER} BROADCAST Muraho! Bot nshasha!"
        broadcasts.append({"msg": bmsg, "time": datetime.now().isoformat(), "count": len(users)})
        return f"✅ Broadcast sent to {len(users)} customers!\nMessage: {bmsg}"
    if cmd == "TALK" and target:
        u = get_user(target); u["talkAsJulius"] = True
        return f"✅ Sent as JULIUS to {target}. Bot is SILENT now. Type {MASTER} BACK {target} to give back."
    if cmd == "BACK" and target:
        u = get_user(target); u["talkAsJulius"] = False
        return f"✅ Bot TAKEN BACK for {target}. AI will reply again!"
    if cmd == "CHECK" and target:
        u = users.get(target)
        if not u: return f"No user {target}"
        return f"👤 {target}\nPlan: {u['plan']}\nMessages: {u['messages']}\nLang: {u['lang']} | Voice: {u['voice']}\nJoined: {u['joined']}"
    if cmd == "BLOCK" and target:
        u = get_user(target); u["isBlocked"] = True; return f"⛔ Blocked {target}"
    if cmd == "UNBLOCK" and target:
        u = get_user(target); u["isBlocked"] = False; return f"✅ Unblocked {target}"
    return f"""👑 MASTER - {MASTER} - ALL POWERS
1. GIVE FREE: {MASTER} FREE 2567xxxxxx MONTH
2. BROADCAST: {MASTER} BROADCAST Muraho! Twine update nshasha!
3. TALK AS JULIUS: {MASTER} TALK 2567xxxxxx Muraho! Ndi Julius nyine
4. BACK: {MASTER} BACK 2567xxxxxx
5. CHECK: {MASTER} CHECK 2567xxxxxx
6. BLOCK: {MASTER} BLOCK 2567xxxxxx"""

@app.route("/")
def home():
    return FRONTEND_HTML

@app.route("/chat", methods=["POST","OPTIONS"])
def chat():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    lang = data.get("lang", "auto")
    user_id = data.get("userId", "web-user")
    voice_choice = data.get("voiceChoice")
    if not message:
        return jsonify({"error": "No message"})
    user = get_user(user_id)
    if user["isBlocked"]:
        return jsonify({"reply": "You are blocked. Contact Julius."})
    if message.strip().upper().startswith(MASTER):
        return jsonify({"reply": handle_master(message)})
    final_lang = lang if lang and lang != "auto" else detect_lang(message)
    user["lang"] = final_lang
    if voice_choice:
        user["voice"] = voice_choice
    user["history"].append({"role": "user", "content": message})
    user["messages"] += 1
    reply = ask_ai(message, final_lang, user["history"])
    user["history"].append({"role": "assistant", "content": reply})
    if len(user["history"]) > 20:
        user["history"] = user["history"][-20:]
    return jsonify({"reply": reply, "lang": final_lang, "voice": user["voice"], "messages": user["messages"]})

@app.route("/speak", methods=["POST","OPTIONS"])
def speak():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json() or {}
    text = data.get("text", ""); lang = data.get("lang", "en"); voice_choice = data.get("voiceChoice", "248")
    voice_id = voice_choice
    if not voice_id or voice_id == "auto":
        voice_id = "243" if lang == "nyn" else "245" if lang == "sw" else "248"
    print(f"[SPEAK] Voice:{voice_id} Lang:{lang}")
    if not SUNBIRD_KEY:
        return jsonify({"fallback": True, "voiceId": voice_id})
    try:
        r = requests.post("https://api.sunbird.ai/tts", headers={"Authorization": f"Bearer {SUNBIRD_KEY}", "Content-Type": "application/json"}, json={"text": text, "voice_id": voice_id}, timeout=30)
        if r.status_code != 200:
            return jsonify({"fallback": True, "voiceId": voice_id})
        tmp = "/tmp/julius_voice.mp3"; open(tmp, "wb").write(r.content)
        return send_file(tmp, mimetype="audio/mpeg")
    except Exception as e:
        print("TTS error:", e)
        return jsonify({"fallback": True, "voiceId": voice_id})

@app.route("/scan", methods=["POST"])
def scan():
    if "file" not in request.files:
        return jsonify({"reply": "No file. Please upload image/PDF."})
    f = request.files["file"]
    lang = request.form.get("lang", "en")
    if lang == "nyn":
        reply = f"Nafuna ebarua yawe: {f.filename}. Ninkukora ki nayo? 1) Kugihindura 2) Kugishoborora 3) Kugifunza. Gamba nimba!"
    elif lang == "lg":
        reply = f"Nfuna ekiwandiiko kyo: {f.filename}. Nkola ki nakyo? 1) Kukyusa 2) Kukinnonyola 3) Kukisombera. Gamba!"
    else:
        reply = f"I received your document: {f.filename}. What should I do? 1) Translate it 2) Explain it 3) Summarize it. Tell me!"
    return jsonify({"reply": reply, "file": f.filename})

@app.route("/wrong", methods=["POST"])
def wrong():
    data = request.get_json() or {}
    wrong_answers.append({**data, "time": datetime.now().isoformat()})
    print(f"LEARNING: {len(wrong_answers)} wrong answers")
    return jsonify({"reply": "Thank you! I learned."})

@app.route("/admin")
def admin():
    return jsonify({"totalUsers": len(users), "totalWrong": len(wrong_answers), "broadcasts": broadcasts, "users": list(users.keys())[:20]})

FRONTEND_HTML = """
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Julius AI - For Everyone</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:system-ui,Arial;background:#f2f4f7}.top{background:#075E54;color:#fff;padding:14px 16px;display:flex;gap:12px;align-items:center;position:sticky;top:0}.avatar{width:44px;height:44px;border-radius:50%;background:#fff;color:#075E54;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800}.top h1{margin:0;font-size:18px}.top p{margin:2px 0 0;font-size:12px;opacity:.9}.wrap{max-width:720px;margin:0 auto;padding:12px 12px 120px}.card{background:#fff;border-radius:16px;padding:14px;margin-bottom:12px}.card h2{margin:0 0 6px;font-size:16px}.card p{margin:0;color:#555;font-size:13px;line-height:1.5}label{font-size:13px;font-weight:600;display:block;margin-top:10px}select{width:100%;padding:11px;border:1px solid #ddd;border-radius:10px;margin-top:4px;font-size:14px}.chat{background:#fff;border-radius:16px;padding:12px;min-height:260px}.msg{padding:10px 12px;border-radius:14px;margin:8px 0;max-width:88%;line-height:1.5;font-size:14px;white-space:pre-wrap}.me{background:#dcf8c6;margin-left:auto}.ai{background:#f1f1f1}.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0}.chips button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer;font-size:13px}.controls{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.controls button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer;font-size:13px}.controls button.active{background:#075E54;color:#fff}.bottom{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #eee;padding:10px}.bottom-inner{max-width:720px;margin:0 auto;display:flex;gap:8px;align-items:center}.bottom input{flex:1;padding:12px;border:1px solid #ddd;border-radius:999px;outline:none;font-size:14px}.icon{width:44px;height:44px;border-radius:50%;border:none;cursor:pointer;font-size:18px;background:#eee}.send{background:#075E54;color:#fff}.wrong{width:100%;margin-top:8px;background:#fff3cd;border:1px solid #ffe69c;padding:9px;border-radius:10px;cursor:pointer;font-size:13px}.test{width:100%;margin-top:10px;background:#e7f6ff;border:1px solid #b8e0ff;padding:11px;border-radius:10px;cursor:pointer;font-size:14px;font-weight:700}.status{font-size:12px;color:#666;margin-top:6px;text-align:center}small{color:#888}</style>
</head><body>
<div class="top"><div class="avatar">J</div><div><h1>Julius AI 🤖</h1><p>Ask anything • Any language • Any topic • Thinking Brain ON</p></div></div>
<div class="wrap">
<div class="card"><h2>👋 Muraho! Agandi! Hello!</h2><p>I can help you with <b>anything</b> — business, school, farming, health, translation, writing, maths, documents.</p>
<label>🌍 Language:</label><select id="lang" onchange="saveChoice()"><option value="auto">🌍 Auto - Detect My Language</option><option value="en">English</option><option value="lg">Luganda</option><option value="nyn">Runyankore / Rukiga</option><option value="sw">Swahili</option><option value="fr">French</option></select>
<label>🎙️ Choose Your Voice (Your Will):</label><select id="voiceChoice" onchange="saveChoice()"><option value="248">👩 Female - Luganda (Kampala Lady)</option><option value="243">👩 Female - Rukiga / Runyankore (Kabale Mother)</option><option value="245">👩 Female - Swahili</option><option value="244">👨 Male - Rukiga / Runyankore</option><option value="249">👨 Male - Luganda</option><option value="auto">🤖 Auto - Match My Language</option></select>
<button class="test" onclick="testVoice()">🔊 TEST VOICE - Hear Your Voice</button><div class="status" id="status">Ready.</div></div>
<div class="chat" id="chat"><div class="msg ai">Hello! I am Julius AI. Ask me anything — for everyone, for all topics. 😊<br><br>Try: "11*10" or "Science topic light"</div></div>
<div class="chips"><button onclick="quick('Translate this for me')">🌍 Translate</button><button onclick="quick('Explain this simply')">💡 Explain</button><button onclick="quick('Write a message for me')">✍️ Write</button><button onclick="quick('Help me with business')">💼 Business</button><button onclick="quick('Help me with school')">📚 School</button><button onclick="quick('Help me with farming')">🌾 Farming</button><button onclick="quick('Help me with health')">🏥 Health</button><button onclick="quick('What is this?')">❓ Ask Anything</button></div>
<div class="controls"><button id="voiceBtn" class="active" onclick="toggleVoice()">🔊 Voice: ON</button><button onclick="stopVoice()">⏹️ Stop</button><button onclick="document.getElementById('file').click()">📄 Scan Document</button><input type="file" id="file" hidden accept="image/*,.pdf" onchange="scanDoc(this)"></div>
<button class="wrong" onclick="wrongAnswer()">⚠️ This Answer Was Wrong - Fix It</button><p><small>Tip: Type, speak, or scan any document. AI works for all topics.</small></p></div>
<div class="bottom"><div class="bottom-inner"><button class="icon" onclick="startMic()">🎤</button><input id="input" placeholder="Type or speak..." onkeypress="if(event.key==='Enter') sendMsg()"><button class="icon send" onclick="sendMsg()">➤</button></div></div>
<script>
let voiceOn=true, lastQ='', lastA='';
function saveChoice(){localStorage.setItem('myVoice',document.getElementById('voiceChoice').value);localStorage.setItem('myLang',document.getElementById('lang').value);}
function toggleVoice(){voiceOn=!voiceOn;document.getElementById('voiceBtn').textContent=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF';document.getElementById('voiceBtn').classList.toggle('active',voiceOn);}
function stopVoice(){if(window.currentAudio)window.currentAudio.pause();if('speechSynthesis' in window)speechSynthesis.cancel();}
async function speak(text){if(!voiceOn)return;stopVoice();let voiceChoice=document.getElementById('voiceChoice').value;let lang=document.getElementById('lang').value;document.getElementById('status').textContent='Speaking voice: '+voiceChoice+'...';try{let res=await fetch('/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
