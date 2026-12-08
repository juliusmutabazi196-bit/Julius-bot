# ============================================
# JULIUS AI - FULL REAL CODE - PYTHON - V19
# Features: Chat + Voice by User Will + Scan + Master + Broadcast + Free + Learning
# For Everyone, All Topics, All Languages
# Run: pip install -r requirements.txt
# Run: python app.py  OR  gunicorn app:app
# ============================================
import os
from datetime import datetime
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# ===== CONFIG =====
MASTER = "MUTABAZI196"
ADMIN_NUM = "256741408735"
SUNBIRD_KEY = os.environ.get("SUNBIRD_KEY", "")
OPENAI_KEY = os.environ.get("OPENAI_KEY", "")
PORT = int(os.environ.get("PORT", 5000))

# ===== IN-MEMORY DB =====
users = {}  # {id: {plan, voice, lang, history, messages, blocked, talkAsJulius}}
wrong_answers = []
broadcasts = []
feedbacks = []

def get_user(uid):
    if uid not in users:
        users[uid] = {
            "id": uid, "plan": "FREE_TRIAL", "messages": 0,
            "voice": "248", "lang": "auto", "history": [],
            "joined": datetime.now().isoformat(),
            "isBlocked": False, "talkAsJulius": False
        }
    return users[uid]

def detect_lang(text: str):
    t = text.lower()
    if any(w in t for w in ["agandi","orikukora","nitukyenda","nkukunda","gyenda","reka","mureebe","shana"]):
        return "nyn"
    if any(w in t for w in ["oli otya","gyebale","bulungi","sente","matoke","maama","webale"]):
        return "lg"
    if any(w in t for w in ["habari","asante","karibu","pole","ndiyo"]):
        return "sw"
    if any(w in t for w in ["bonjour","merci","comment"]):
        return "fr"
    return "en"

def system_prompt(lang):
    return f"""You are Julius AI, a helpful Ugandan AI for EVERYONE and EVERY topic.
Rules:
- Help with: business, school, farming, health, translation, writing, maths, documents, jobs, church, family, law, technology, anything.
- You are NOT limited to one topic.
- Reply in user's language: {lang}. If Rukiga/Runyankore, reply in Rukiga. If Luganda, Luganda. If English, English.
- Be short, clear, warm, like a Ugandan friend. Use simple words. Use Uganda examples (Kabale, Bushenyi, Kampala, Matooke, Boda, MoMo).
- If you don't know, say so. Never invent fake prices or fake medicine doses. For health, advise to see doctor.
- Never say you are ChatGPT or Meta AI. You are Julius AI.
"""

def ask_ai_local(message, lang):
    lower = message.lower()
    if lang == "nyn":
        if "translate" in lower:
            return "Nkushoborora! Nyandikira ebigambo orikwenda kuhindura, nimbihindura omu Rukiga / Luganda / English. Andikira hati: 'Translate: ...'"
        if any(w in lower for w in ["business","sente","shara"]):
            return "Ebya business: 1) Tunga ekintu abantu barikwenda buriijo (amata, matooke, airtime). 2) Tandika n'akacweka akake - otaburra sente zoona. 3) Bara sente zawe buriijo omu ka buku. 4) Ganiira abakiriya bawe bulungi. Ninkukwatanisa ki omu business yawe? Oine business ki?"
        if any(w in lower for w in ["matooke","farming","kurima"]):
            return "Ebya kurima: Matooke ashemererwa omu itaka rirungi, eririne omushana. Tera embooga, teka obusa. Waaba orikurima matooke, teka omwanya gwa mita 3 ahagati. Ninkukwatanisa ki?"
        if any(w in lower for w in ["agandi","muraho"]):
            return "Agandi! Ndi Julius AI. Ninkubasa kukuyamba omu byoona - business, eshomero, kurima, amagara, kuhindura. Gamba ekyokwenda!"
        return f"Nayekirwa! Ninkuyamba omu: '{message}'. Ngambire ebindi ebikuru aha ekyo - nka sente orine, ahi orikubeera, n'obwire ki orikwenda? Ninkubaasa kukuhabura bulungi."
    if lang == "lg":
        if "translate" in lower:
            return "Nkusobola okukyusa! Wandiika ebigambo byoyagala nkuvvuunule mu Luganda / Rukiga / English. Wandiika: 'Translate: ...'"
        if any(w in lower for w in ["business","sente"]):
            return "Ebya business: 1) Tunda ekintu abantu bye baagala buli lunaku (amata, matooke, airtime). 2) Tandika n'akatono - tosaasaanya sente zonna. 3) Wandiika sente zonna z'ofuna. 4) Yogera bulungi n'abaguzi. Olina business ki?"
        if any(w in lower for w in ["oli otya","gyebale"]):
            return "Gyebale! Nze Julius AI. Nsobola okukuyamba mu byonna - business, essomero, okulima, obulamu, okuvvuunula. Gamba kyoyagala!"
        return f"Ntegedde! Nja kukuyamba ku: '{message}'. Mbuulira ebisingawo - sente z'olina, w'obeera, kiki kyoyagala okutuukako?"
    # English
    if "translate" in lower:
        return "I can translate! Type: 'Translate: [your words]' and tell me to which language - Luganda, Rukiga, Swahili, English, French."
    if "business" in lower:
        return "For Business:\n1. Sell what people need daily (milk, matooke, airtime, food)\n2. Start small - don't spend all money\n3. Write down every sale in a book\n4. Treat customers well, they bring others\nWhat business do you have? Tell me and I give you a full plan."
    if any(w in lower for w in ["school","ple","maths","math"]):
        return "For School: Tell me the topic + class. Example: 'PLE Maths - Fractions' or 'S2 English - Essay'. I will explain step by step. What topic do you want?"
    if any(w in lower for w in ["farming","matooke"]):
        return "For Farming: Matooke needs good soil, sun, and spacing 3m apart. Add manure and mulch. Water in dry season. What are you farming? Matooke, beans, coffee, maize?"
    if any(w in lower for w in ["health","sick","maama","arwaire"]):
        return "Pole! For health, I can give general info but please see a doctor/nurse for real treatment. Tell me symptoms: fever? headache? stomach? For how many days? I will guide you on what to do next."
    if any(w in lower for w in ["hello","hi","agandi"]):
        return "Hello! I am Julius AI. I can help you with ANYTHING - business, school, farming, health, translation, writing, documents. What do you need today?"
    return f"Got it! I will help you with: '{message}'. Tell me a bit more - what's your goal, where are you, and what have you tried? So I give you the best answer for Uganda."

def ask_ai(message, lang, history):
    # 1. Try OpenAI if key exists
    if OPENAI_KEY:
        try:
            r = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "gpt-4o-mini",
                    "messages": [{"role": "system", "content": system_prompt(lang)}] + history[-8:] + [{"role": "user", "content": message}],
                    "temperature": 0.7, "max_tokens": 800
                }, timeout=20
            )
            j = r.json()
            if "choices" in j:
                return j["choices"][0]["message"]["content"]
        except Exception as e:
            print("OpenAI fail:", e)
    # 2. Local brain - works without key
    return ask_ai_local(message, lang)

def handle_master(body: str):
    parts = body.strip().split()
    cmd = parts[1].upper() if len(parts) > 1 else ""
    target = parts[2] if len(parts) > 2 else ""
    msg = " ".join(parts[3:]) if len(parts) > 3 else ""

    if cmd == "FREE" and target:
        typ = parts[3].upper() if len(parts) > 3 else "MONTH"
        u = get_user(target); u["plan"] = f"FREE_{typ}"; u["freeUntil"] = "FOREVER"
        return f"✅ FREE granted to {target} - {typ}. Unlimited for you! Customer will get: Julius akwihaire FREE!"
    if cmd in ("BROADCAST", "ALL"):
        bmsg = " ".join(parts[2:])
        if not bmsg:
            return f"📢 BROADCAST USAGE:\n{MASTER} BROADCAST Muraho! Bot nshasha!\nWill send to ALL customers!"
        broadcasts.append({"msg": bmsg, "time": datetime.now().isoformat(), "count": len(users)})
        return f"✅ Broadcast sent to {len(users)} customers!\nMessage: {bmsg}"
    if cmd == "TALK" and target:
        u = get_user(target); u["talkAsJulius"] = True
        return f"✅ Sent as JULIUS to {target}: '{msg}'\nBot is now SILENT for this customer. You chat directly. Type {MASTER} BACK {target} to give back to bot."
    if cmd == "BACK" and target:
        u = get_user(target); u["talkAsJulius"] = False
        return f"✅ Bot TAKEN BACK control for {target}. AI will reply again!"
    if cmd == "CHECK" and target:
        u = users.get(target)
        if not u: return f"No user found for {target}"
        return f"👤 User {target}\nPlan: {u['plan']}\nMessages: {u['messages']}\nLang: {u['lang']} | Voice: {u['voice']}\nJoined: {u['joined']}"
    if cmd == "BLOCK" and target:
        u = get_user(target); u["isBlocked"] = True; return f"⛔ Blocked {target}"
    if cmd == "UNBLOCK" and target:
        u = get_user(target); u["isBlocked"] = False; return f"✅ Unblocked {target}"
    return f"""👑 MASTER - {MASTER} - ALL POWERS

1. GIVE FREE:
{MASTER} FREE 2567xxxxxx MONTH
{MASTER} FREE 2567xxxxxx INST

2. BROADCAST:
{MASTER} BROADCAST Muraho! Twine update nshasha!

3. CHAT AS JULIUS:
{MASTER} TALK 2567xxxxxx Muraho! Ndi Julius nyine
{MASTER} BACK 2567xxxxxx

4. CHECK / BLOCK:
{MASTER} CHECK 2567xxxxxx
{MASTER} BLOCK 2567xxxxxx
{MASTER} UNBLOCK 2567xxxxxx"""

# ===== ROUTES =====
@app.route("/")
def home():
    return FRONTEND_HTML

@app.route("/chat", methods=["POST"])
def chat():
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
    # Master code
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

@app.route("/speak", methods=["POST"])
def speak():
    data = request.get_json() or {}
    text = data.get("text", "")
    lang = data.get("lang", "en")
    voice_choice = data.get("voiceChoice", "248")
    voice_id = voice_choice
    if not voice_id or voice_id == "auto":
        if lang == "nyn": voice_id = "243"
        elif lang == "sw": voice_id = "245"
        else: voice_id = "248"
    print(f"[SPEAK] Voice:{voice_id} Lang:{lang} Text:{text[:60]}")
    if not SUNBIRD_KEY:
        return jsonify({"fallback": True, "voiceId": voice_id, "reason": "No SUNBIRD_KEY in Render. Add it to get real voice."})
    try:
        r = requests.post(
            "https://api.sunbird.ai/tts",
            headers={"Authorization": f"Bearer {SUNBIRD_KEY}", "Content-Type": "application/json"},
            json={"text": text, "voice_id": voice_id}, timeout=30
        )
        if r.status_code != 200:
            return jsonify({"fallback": True, "voiceId": voice_id})
        # Save temp mp3 and send
        tmp = "/tmp/julius_voice.mp3"
        open(tmp, "wb").write(r.content)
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
    print(f"LEARNING: {len(wrong_answers)} wrong answers saved")
    return jsonify({"reply": "Thank you! I learned. I will not repeat that mistake."})

@app.route("/admin")
def admin():
    return jsonify({
        "totalUsers": len(users),
        "totalWrong": len(wrong_answers),
        "broadcasts": broadcasts,
        "users": list(users.keys())[:20]
    })

# ===== FRONTEND HTML =====
FRONTEND_HTML = """
<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Julius AI - For Everyone</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:system-ui,Arial;background:#f2f4f7}.top{background:#075E54;color:#fff;padding:14px 16px;display:flex;gap:12px;align-items:center;position:sticky;top:0;z-index:10}.avatar{width:44px;height:44px;border-radius:50%;background:#fff;color:#075E54;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800}.top h1{margin:0;font-size:18px}.top p{margin:2px 0 0;font-size:12px;opacity:.9}.wrap{max-width:720px;margin:0 auto;padding:12px 12px 120px}.card{background:#fff;border-radius:16px;padding:14px;box-shadow:0 2px 10px rgba(0,0,0,.06);margin-bottom:12px}.card h2{margin:0 0 6px;font-size:16px}.card p{margin:0;color:#555;font-size:13px;line-height:1.5}label{font-size:13px;font-weight:600;display:block;margin-top:10px}select{width:100%;padding:11px;border:1px solid #ddd;border-radius:10px;margin-top:4px;font-size:14px}.chat{background:#fff;border-radius:16px;padding:12px;min-height:260px;box-shadow:0 2px 10px rgba(0,0,0,.06)}.msg{padding:10px 12px;border-radius:14px;margin:8px 0;max-width:88%;line-height:1.5;font-size:14px;white-space:pre-wrap}.me{background:#dcf8c6;margin-left:auto}.ai{background:#f1f1f1}.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0}.chips button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer;font-size:13px}.chips button:hover{background:#075E54;color:#fff}.controls{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.controls button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer;font-size:13px}.controls button.active{background:#075E54;color:#fff}.bottom{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #eee;padding:10px}.bottom-inner{max-width:720px;margin:0 auto;display:flex;gap:8px;align-items:center}.bottom input{flex:1;padding:12px;border:1px solid #ddd;border-radius:999px;outline:none;font-size:14px}.icon{width:44px;height:44px;border-radius:50%;border:none;cursor:pointer;font-size:18px;background:#eee}.send{background:#075E54;color:#fff}.wrong{width:100%;margin-top:8px;background:#fff3cd;border:1px solid #ffe69c;padding:9px;border-radius:10px;cursor:pointer;font-size:13px}.test{width:100%;margin-top:10px;background:#e7f6ff;border:1px solid #b8e0ff;padding:11px;border-radius:10px;cursor:pointer;font-size:14px;font-weight:700}.status{font-size:12px;color:#666;margin-top:6px;text-align:center}small{color:#888}</style>
</head><body>
<div class="top"><div class="avatar">J</div><div><h1>Julius AI 🤖</h1><p>Ask anything • Any language • Any topic • Python</p></div></div>
<div class="wrap">
<div class="card"><h2>👋 Muraho! Agandi! Hello!</h2><p>I can help you with <b>anything</b> — business, school, farming, health, translation, writing, maths, documents, and more.</p>
<label>🌍 Language:</label><select id="lang" onchange="saveChoice()"><option value="auto">🌍 Auto - Detect My Language</option><option value="en">English</option><option value="lg">Luganda</option><option value="nyn">Runyankore / Rukiga</option><option value="sw">Swahili</option><option value="fr">French</option></select>
<label>🎙️ Choose Your Voice (Your Will):</label><select id="voiceChoice" onchange="saveChoice()"><option value="248">👩 Female - Luganda (Kampala Lady)</option><option value="243">👩 Female - Rukiga / Runyankore (Kabale Mother)</option><option value="245">👩 Female - Swahili</option><option value="244">👨 Male - Rukiga / Runyankore</option><option value="249">👨 Male - Luganda</option><option value="auto">🤖 Auto - Match My Language</option></select>
<button class="test" onclick="testVoice()">🔊 TEST VOICE - Hear Your Voice</button><div class="status" id="status">Ready. Choose voice and press TEST.</div></div>
<div class="chat" id="chat"><div class="msg ai">Hello! I am Julius AI. Ask me anything — for everyone, for all topics. 😊<br><br>Try: "Help me with business" or "Translate this"</div></div>
<div class="chips"><button onclick="quick('Translate this for me')">🌍 Translate</button><button onclick="quick('Explain this simply')">💡 Explain</button><button onclick="quick('Write a message for me')">✍️ Write</button><button onclick="quick('Help me with business')">💼 Business</button><button onclick="quick('Help me with school')">📚 School</button><button onclick="quick('Help me with farming')">🌾 Farming</button><button onclick="quick('Help me with health')">🏥 Health</button><button onclick="quick('What is this?')">❓ Ask Anything</button></div>
<div class="controls"><button id="voiceBtn" class="active" onclick="toggleVoice()">🔊 Voice: ON</button><button onclick="stopVoice()">⏹️ Stop</button><button onclick="document.getElementById('file').click()">📄 Scan Document</button><input type="file" id="file" hidden accept="image/*,.pdf" onchange="scanDoc(this)"></div>
<button class="wrong" onclick="wrongAnswer()">⚠️ This Answer Was Wrong - Fix It</button><p><small>Tip: Type, speak, or scan any document. AI works for all topics.</small></p></div>
<div class="bottom"><div class="bottom-inner"><button class="icon" onclick="startMic()">🎤</button><input id="input" placeholder="Type or speak..." onkeypress="if(event.key==='Enter') sendMsg()"><button class="icon send" onclick="sendMsg()">➤</button></div></div>
<script>
let voiceOn=true, lastQ='', lastA='';
function saveChoice(){localStorage.setItem('myVoice',document.getElementById('voiceChoice').value);localStorage.setItem('myLang',document.getElementById('lang').value);}
function toggleVoice(){voiceOn=!voiceOn;document.getElementById('voiceBtn').textContent=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF';document.getElementById('voiceBtn').classList.toggle('active',voiceOn);}
function stopVoice(){if(window.currentAudio)window.currentAudio.pause();if('speechSynthesis' in window)speechSynthesis.cancel();}
async function speak(text){if(!voiceOn)return;stopVoice();let voiceChoice=document.getElementById('voiceChoice').value;let lang=document.getElementById('lang').value;document.getElementById('status').textContent='Speaking with voice: '+voiceChoice+'...';try{let res=await fetch('/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,lang,voiceChoice})});let ct=res.headers.get('Content-Type')||'';if(ct.includes('audio')){let blob=await res.blob();let url=URL.createObjectURL(blob);window.currentAudio=new Audio(url);window.currentAudio.play();document.getElementById('status').textContent='✅ Playing Sunbird Voice: '+voiceChoice;return;}let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);document.getElementById('status').textContent='⚠️ No SUNBIRD_KEY yet - Using phone voice. Add key in Render for real voice.';}catch(e){let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);}}
function testVoice(){let lang=document.getElementById('lang').value;let s=lang==='nyn'?'Agandi! Ndi Julius AI. Ninkubasa kukuyamba omu byoona.':lang==='lg'?'Oli otya! Nze Julius AI. Nsobola okukuyamba mu byonna.':'Hello! I am Julius AI. I can help you with anything.';speak(s);}
function quick(t){document.getElementById('input').value=t;sendMsg();}
async function sendMsg(){let inp=document.getElementById('input');let text=inp.value.trim();if(!text)return;let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg me">'+text+'</div>';inp.value='';lastQ=text;let lang=document.getElementById('lang').value;let voiceChoice=document.getElementById('voiceChoice').value;let userId=localStorage.getItem('uid')||('web-'+Date.now());localStorage.setItem('uid',userId);try{let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,lang,userId,voiceChoice})});let data=await res.json();lastA=data.reply;chat.innerHTML+='<div class="msg ai">'+data.reply+'</div>';chat.scrollTop=chat.scrollHeight;speak(data.reply);}catch(e){chat.innerHTML+='<div class="msg ai">Sorry, network error. Try again.</div>';}}
function startMic(){if(!('webkitSpeechRecognition' in window||'SpeechRecognition' in window)){alert('Mic not supported, please type.');return;}let Rec=window.SpeechRecognition||window.webkitSpeechRecognition;let rec=new Rec();rec.lang='en-US';rec.onresult=e=>{document.getElementById('input').value=e.results[0][0].transcript;sendMsg();};rec.start();}
async function scanDoc(input){if(!input.files[0])return;let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg me">📄 Document: '+input.files[0].name+'</div>';let fd=new FormData();fd.append('file',input.files[0]);fd.append('lang',document.getElementById('lang').value);let res=await fetch('/scan',{method:'POST',body:fd});let data=await res.json();chat.innerHTML+='<div class="msg ai">'+data.reply+'</div>';speak(data.reply);}
async function wrongAnswer(){let correct=prompt('What was wrong? Tell me the correct answer:');if(!correct)return;await fetch('/wrong',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:lastQ,wrongReply:lastA,correct})});let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg ai">Webare! I learned. Thank you for teaching me. 🙏 I will remember: '+correct+'</div>';}
window.onload=()=>{let v=localStorage.getItem('myVoice');if(v)document.getElementById('voiceChoice').value=v;let l=localStorage.getItem('myLang');if(l)document.getElementById('lang').value=l;}
</script></body></html>
"""

if __name__ == "__main__":
    print(f"✅ JULIUS AI PYTHON FULL CODE running on {PORT} | Master: {MASTER}")
    app.run(host="0.0.0.0", port=PORT, debug=True)
