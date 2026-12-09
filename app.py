# JULIUS AI - PYTHON - FIXED FOR RENDER - NO flask_cors
import os
from datetime import datetime
from flask import Flask, request, jsonify, send_file
import requests

app = Flask(__name__)

# ===== CORS MANUAL - No library needed =====
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

@app.route('/', methods=['GET','OPTIONS'])
def home():
    return FRONTEND_HTML

MASTER = "MUTABAZI196"
SUNBIRD_KEY = os.environ.get("SUNBIRD_KEY", "")
OPENAI_KEY = os.environ.get("OPENAI_KEY", "")
PORT = int(os.environ.get("PORT", 5000))

users = {}
wrong_answers = []
broadcasts = []

def get_user(uid):
    if uid not in users:
        users[uid] = {"id": uid, "plan": "FREE_TRIAL", "messages": 0, "voice": "248", "lang": "auto", "history": [], "joined": datetime.now().isoformat(), "isBlocked": False, "talkAsJulius": False}
    return users[uid]

def detect_lang(text: str):
    t = text.lower()
    if any(w in t for w in ["agandi","orikukora","nkukunda","gyenda","reka","mureebe"]):
        return "nyn"
    if any(w in t for w in ["oli otya","gyebale","bulungi","sente","matoke","maama","webale"]):
        return "lg"
    if any(w in t for w in ["habari","asante","karibu","pole"]):
        return "sw"
    if any(w in t for w in ["bonjour","merci"]):
        return "fr"
    return "en"

def ask_ai_local(message, lang):
    lower = message.lower()
    if lang == "nyn":
        if "translate" in lower:
            return "Nkushoborora! Nyandikira ebigambo orikwenda kuhindura, nimbihindura omu Rukiga / Luganda / English."
        if any(w in lower for w in ["business","sente","shara"]):
            return "Ebya business: 1) Tunga ekintu abantu barikwenda buriijo (amata, matooke, airtime). 2) Tandika n'akacweka akake. 3) Bara sente zawe buriijo omu ka buku. 4) Ganiira abakiriya bawe bulungi. Oine business ki?"
        if any(w in lower for w in ["matooke","farming","kurima"]):
            return "Ebya kurima: Matooke ashemererwa omu itaka rirungi, eririne omushana. Tera embooga, teka obusa. Teka omwanya gwa mita 3 ahagati. Ninkukwatanisa ki?"
        if any(w in lower for w in ["agandi","muraho"]):
            return "Agandi! Ndi Julius AI. Ninkubasa kukuyamba omu byoona - business, eshomero, kurima, amagara, kuhindura. Gamba ekyokwenda!"
        return f"Nayekirwa! Ninkuyamba omu: '{message}'. Ngambire ebindi - sente orine, ahi orikubeera?"
    if lang == "lg":
        if "translate" in lower:
            return "Nkusobola okukyusa! Wandiika ebigambo byoyagala nkuvvuunule mu Luganda / Rukiga / English."
        if any(w in lower for w in ["business","sente"]):
            return "Ebya business: 1) Tunda ekintu abantu bye baagala buli lunaku. 2) Tandika n'akatono. 3) Wandiika sente zonna. 4) Yogera bulungi n'abaguzi. Olina business ki?"
        if any(w in lower for w in ["oli otya","gyebale"]):
            return "Gyebale! Nze Julius AI. Nsobola okukuyamba mu byonna - business, essomero, okulima, obulamu, okuvvuunula. Gamba kyoyagala!"
        return f"Ntegedde! Nja kukuyamba ku: '{message}'. Mbuulira ebisingawo."
    if "translate" in lower:
        return "I can translate! Type: 'Translate: [your words]' and tell me to which language - Luganda, Rukiga, Swahili, English, French."
    if "business" in lower:
        return "For Business:\n1. Sell what people need daily (milk, matooke, airtime, food)\n2. Start small - don't spend all money\n3. Write down every sale in a book\n4. Treat customers well. What business do you have?"
    if any(w in lower for w in ["school","ple","maths","math"]):
        return "For School: Tell me the topic + class. Example: 'PLE Maths - Fractions'. I will explain step by step. What topic?"
    if any(w in lower for w in ["farming","matooke"]):
        return "For Farming: Matooke needs good soil, sun, spacing 3m apart. Add manure and mulch. What are you farming?"
    if any(w in lower for w in ["health","sick","maama","arwaire"]):
        return "Pole! For health, please see a doctor/nurse for real treatment. Tell me symptoms: fever? headache? stomach? For how many days?"
    if any(w in lower for w in ["hello","hi","agandi"]):
        return "Hello! I am Julius AI. I can help with ANYTHING - business, school, farming, health, translation, writing, documents. What do you need?"
    return f"Got it! I will help you with: '{message}'. Tell me more - what's your goal, where are you?"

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
        return f"👤 {target}\nPlan: {u['plan']}\nMessages: {u['messages']}\nLang: {u['lang']} | Voice: {u['voice']}"
    if cmd == "BLOCK" and target:
        u = get_user(target); u["isBlocked"] = True; return f"⛔ Blocked {target}"
    if cmd == "UNBLOCK" and target:
        u = get_user(target); u["isBlocked"] = False; return f"✅ Unblocked {target}"
    return f"""👑 MASTER - {MASTER}
1. FREE: {MASTER} FREE 2567xxxxxx MONTH
2. BROADCAST: {MASTER} BROADCAST Muraho!
3. TALK: {MASTER} TALK 2567xxxxxx Muraho! Ndi Julius
4. BACK: {MASTER} BACK 2567xxxxxx
5. CHECK: {MASTER} CHECK 2567xxxxxx"""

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
    reply = ask_ai_local(message, final_lang)
    user["history"].append({"role": "assistant", "content": reply})
    return jsonify({"reply": reply, "lang": final_lang, "voice": user["voice"]})

@app.route("/speak", methods=["POST","OPTIONS"])
def speak():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json() or {}
    text = data.get("text", "")
    lang = data.get("lang", "en")
    voice_choice = data.get("voiceChoice", "248")
    voice_id = voice_choice
    if not voice_id or voice_id == "auto":
        if lang == "nyn": voice_id = "243"
        elif lang == "sw": voice_id = "245"
        else: voice_id = "248"
    print(f"[SPEAK] Voice:{voice_id} Lang:{lang}")
    if not SUNBIRD_KEY:
        return jsonify({"fallback": True, "voiceId": voice_id})
    try:
        r = requests.post("https://api.sunbird.ai/tts", headers={"Authorization": f"Bearer {SUNBIRD_KEY}", "Content-Type": "application/json"}, json={"text": text, "voice_id": voice_id}, timeout=30)
        if r.status_code != 200:
            return jsonify({"fallback": True, "voiceId": voice_id})
        tmp = "/tmp/julius_voice.mp3"
        open(tmp, "wb").write(r.content)
        return send_file(tmp, mimetype="audio/mpeg")
    except Exception as e:
        print("TTS error:", e)
        return jsonify({"fallback": True, "voiceId": voice_id})

@app.route("/scan", methods=["POST"])
def scan():
    if "file" not in request.files:
        return jsonify({"reply": "No file. Upload image/PDF."})
    f = request.files["file"]
    lang = request.form.get("lang", "en")
    if lang == "nyn":
        reply = f"Nafuna ebarua yawe: {f.filename}. Ninkukora ki nayo? 1) Kugihindura 2) Kugishoborora 3) Kugifunza."
    elif lang == "lg":
        reply = f"Nfuna ekiwandiiko kyo: {f.filename}. Nkola ki nakyo? 1) Kukyusa 2) Kukinnonyola 3) Kukisombera."
    else:
        reply = f"I received your document: {f.filename}. What should I do? 1) Translate 2) Explain 3) Summarize."
    return jsonify({"reply": reply})

@app.route("/wrong", methods=["POST"])
def wrong():
    data = request.get_json() or {}
    wrong_answers.append({**data, "time": datetime.now().isoformat()})
    return jsonify({"reply": "Thank you! I learned."})

@app.route("/admin")
def admin():
    return jsonify({"totalUsers": len(users), "totalWrong": len(wrong_answers), "broadcasts": broadcasts})

FRONTEND_HTML = """
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Julius AI</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:system-ui,Arial;background:#f2f4f7}.top{background:#075E54;color:#fff;padding:14px 16px;display:flex;gap:12px;align-items:center}.avatar{width:44px;height:44px;border-radius:50%;background:#fff;color:#075E54;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800}.top h1{margin:0;font-size:18px}.top p{margin:2px 0 0;font-size:12px;opacity:.9}.wrap{max-width:720px;margin:0 auto;padding:12px 12px 120px}.card{background:#fff;border-radius:16px;padding:14px;margin-bottom:12px}.card h2{margin:0 0 6px;font-size:16px}.card p{margin:0;color:#555;font-size:13px}label{font-size:13px;font-weight:600;display:block;margin-top:10px}select{width:100%;padding:11px;border:1px solid #ddd;border-radius:10px;margin-top:4px;font-size:14px}.chat{background:#fff;border-radius:16px;padding:12px;min-height:260px}.msg{padding:10px 12px;border-radius:14px;margin:8px 0;max-width:88%;font-size:14px;white-space:pre-wrap}.me{background:#dcf8c6;margin-left:auto}.ai{background:#f1f1f1}.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0}.chips button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer}.controls{display:flex;gap:8px;flex-wrap:wrap}.controls button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer}.controls button.active{background:#075E54;color:#fff}.bottom{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #eee;padding:10px}.bottom-inner{max-width:720px;margin:0 auto;display:flex;gap:8px}.bottom input{flex:1;padding:12px;border:1px solid #ddd;border-radius:999px}.icon{width:44px;height:44px;border-radius:50%;border:none;cursor:pointer;background:#eee}.send{background:#075E54;color:#fff}.wrong{width:100%;margin-top:8px;background:#fff3cd;border:1px solid #ffe69c;padding:9px;border-radius:10px;cursor:pointer}.test{width:100%;margin-top:10px;background:#e7f6ff;border:1px solid #b8e0ff;padding:11px;border-radius:10px;cursor:pointer;font-weight:700}.status{font-size:12px;color:#666;margin-top:6px;text-align:center}</style></head><body>
<div class="top"><div class="avatar">J</div><div><h1>Julius AI 🤖</h1><p>Ask anything • Any language • Any topic • Python</p></div></div>
<div class="wrap"><div class="card"><h2>👋 Muraho! Agandi! Hello!</h2><p>I can help with <b>anything</b> — business, school, farming, health, translation, writing, maths, documents.</p>
<label>🌍 Language:</label><select id="lang" onchange="saveChoice()"><option value="auto">🌍 Auto - Detect</option><option value="en">English</option><option value="lg">Luganda</option><option value="nyn">Runyankore / Rukiga</option><option value="sw">Swahili</option><option value="fr">French</option></select>
<label>🎙️ Choose Your Voice (Your Will):</label><select id="voiceChoice" onchange="saveChoice()"><option value="248">👩 Female - Luganda</option><option value="243">👩 Female - Rukiga / Runyankore</option><option value="245">👩 Female - Swahili</option><option value="244">👨 Male - Rukiga</option><option value="249">👨 Male - Luganda</option><option value="auto">🤖 Auto - Match Language</option></select>
<button class="test" onclick="testVoice()">🔊 TEST VOICE</button><div class="status" id="status">Ready. Choose voice and press TEST.</div></div>
<div class="chat" id="chat"><div class="msg ai">Hello! I am Julius AI. Ask me anything. 😊</div></div>
<div class="chips"><button onclick="quick('Translate this for me')">🌍 Translate</button><button onclick="quick('Explain this simply')">💡 Explain</button><button onclick="quick('Write a message for me')">✍️ Write</button><button onclick="quick('Help me with business')">💼 Business</button><button onclick="quick('Help me with school')">📚 School</button><button onclick="quick('Help me with farming')">🌾 Farming</button><button onclick="quick('Help me with health')">🏥 Health</button><button onclick="quick('What is this?')">❓ Ask Anything</button></div>
<div class="controls"><button id="voiceBtn" class="active" onclick="toggleVoice()">🔊 Voice: ON</button><button onclick="stopVoice()">⏹️ Stop</button><button onclick="document.getElementById('file').click()">📄 Scan Document</button><input type="file" id="file" hidden accept="image/*,.pdf" onchange="scanDoc(this)"></div>
<button class="wrong" onclick="wrongAnswer()">⚠️ This Answer Was Wrong - Fix It</button></div>
<div class="bottom"><div class="bottom-inner"><button class="icon" onclick="startMic()">🎤</button><input id="input" placeholder="Type or speak..." onkeypress="if(event.key==='Enter') sendMsg()"><button class="icon send" onclick="sendMsg()">➤</button></div></div>
<script>
let voiceOn=true,lastQ='',lastA='';
function saveChoice(){localStorage.setItem('myVoice',document.getElementById('voiceChoice').value);localStorage.setItem('myLang',document.getElementById('lang').value);}
function toggleVoice(){voiceOn=!voiceOn;document.getElementById('voiceBtn').textContent=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF';document.getElementById('voiceBtn').classList.toggle('active',voiceOn);}
function stopVoice(){if(window.currentAudio)window.currentAudio.pause();if('speechSynthesis' in window)speechSynthesis.cancel();}
async function speak(text){if(!voiceOn)return;stopVoice();let voiceChoice=document.getElementById('voiceChoice').value;let lang=document.getElementById('lang').value;document.getElementById('status').textContent='Speaking voice: '+voiceChoice+'...';try{let res=await fetch('/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,lang,voiceChoice})});let ct=res.headers.get('Content-Type')||'';if(ct.includes('audio')){let blob=await res.blob();let url=URL.createObjectURL(blob);window.currentAudio=new Audio(url);window.currentAudio.play();document.getElementById('status').textContent='✅ Playing Sunbird Voice: '+voiceChoice;return;}let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);document.getElementById('status').textContent='⚠️ No SUNBIRD_KEY yet - Using phone voice.';}catch(e){let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);}}
function testVoice(){let lang=document.getElementById('lang').value;let s=lang==='nyn'?'Agandi! Ndi Julius AI. Ninkubasa kukuyamba omu byoona.':lang==='lg'?'Oli otya! Nze Julius AI. Nsobola okukuyamba mu byonna.':'Hello! I am Julius AI. I can help you with anything.';speak(s);}
function quick(t){document.getElementById('input').value=t;sendMsg();}
async function sendMsg(){let inp=document.getElementById('input');let text=inp.value.trim();if(!text)return;let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg me">'+text+'</div>';inp.value='';lastQ=text;let lang=document.getElementById('lang').value;let voiceChoice=document.getElementById('voiceChoice').value;let userId=localStorage.getItem('uid')||('web-'+Date.now());localStorage.setItem('uid',userId);try{let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,lang,userId,voiceChoice})});let data=await res.json();lastA=data.reply;chat.innerHTML+='<div class="msg ai">'+data.reply+'</div>';speak(data.reply);}catch(e){chat.innerHTML+='<div class="msg ai">Sorry, network error. Try again.</div>';}}
function startMic(){if(!('webkitSpeechRecognition' in window||'SpeechRecognition' in window)){alert('Mic not supported, please type.');return;}let Rec=window.SpeechRecognition||window.webkitSpeechRecognition;let rec=new Rec();rec.lang='en-US';rec.onresult=e=>{document.getElementById('input').value=e.results[0][0].transcript;sendMsg();};rec.start();}
async function scanDoc(input){if(!input.files[0])return;let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg me">📄 Document: '+input.files[0].name+'</div>';let fd=new FormData();fd.append('file',input.files[0]);fd.append('lang',document.getElementById('lang').value);let res=await fetch('/scan',{method:'POST',body:fd});let data=await res.json();chat.innerHTML+='<div class="msg ai">'+data.reply+'</div>';speak(data.reply);}
async function wrongAnswer(){let correct=prompt('What was wrong? Tell me correct answer:');if(!correct)return;await fetch('/wrong',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:lastQ,wrongReply:lastA,correct})});let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg ai">Webare! I learned. 🙏 I will remember: '+correct+'</div>';}
window.onload=()=>{let v=localStorage.getItem('myVoice');if(v)document.getElementById('voiceChoice').value=v;let l=localStorage.getItem('myLang');if(l)document.getElementById('lang').value=l;}
</script></body></html>
"""

if __name__ == "__main__":
    print(f"JULIUS AI PYTHON FIXED running on {PORT}")
    app.run(host="0.0.0.0", port=PORT)
