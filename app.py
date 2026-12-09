# JULIUS AI - PYTHON - THINKING BRAIN - GROQ - V20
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

print(f"STARTING - GROQ KEY EXISTS? {bool(GROQ_KEY)} - Length: {len(GROQ_KEY) if GROQ_KEY else 0}")

users = {}
wrong_answers = []
broadcasts = []

def get_user(uid):
    if uid not in users:
        users[uid] = {"id": uid, "plan": "FREE_TRIAL", "messages": 0, "voice": "248", "lang": "auto", "history": [], "joined": datetime.now().isoformat(), "isBlocked": False}
    return users[uid]

def detect_lang(text: str):
    t = text.lower()
    if any(w in t for w in ["agandi","orikukora","nkukunda","gyenda","reka"]):
        return "nyn"
    if any(w in t for w in ["oli otya","gyebale","bulungi","sente","matoke","webale"]):
        return "lg"
    if any(w in t for w in ["habari","asante","karibu","pole"]):
        return "sw"
    return "en"

# ===== REAL THINKING BRAIN =====
def ask_ai(message, lang, history):
    # 1. TRY GROQ FIRST - REAL AI
    if GROQ_KEY:
        try:
            lang_name = {"nyn": "Runyankore/Rukiga", "lg": "Luganda", "sw": "Swahili"}.get(lang, "English")
            system = f"""You are Julius AI, helpful Ugandan AI for EVERYONE.
Reply in {lang_name}. If user speaks Rukiga, reply in Rukiga. If Luganda, Luganda.
Rules:
- If user asks CALCULATION, DO it with steps. Example 25*12 = 300. Never say "tell me more".
- If user asks SCIENCE TOPIC LIGHT, EXPLAIN it fully: What is light, sources, shadows, reflection, examples in Uganda.
- If user asks for TOPICS, LIST them.
- If user asks for SCHOOL, TEACH it.
- Be short, clear, warm, Ugandan examples.
- Never say "Tell me more - what's your goal, where are you". ALWAYS answer first.
- You are Julius AI, not ChatGPT."""
            r = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "system", "content": system}] + history[-8:] + [{"role": "user", "content": message}],
                    "temperature": 0.6, "max_tokens": 1000
                }, timeout=25
            )
            j = r.json()
            print("GROQ RESPONSE:", str(j)[:500])
            if "choices" in j:
                return j["choices"][0]["message"]["content"]
            else:
                print("GROQ ERROR:", j)
                return f"Groq error: {j}. Check your GROQ_API_KEY in Render."
        except Exception as e:
            print("GROQ FAIL:", e)
            return f"Groq failed: {e}. Check key."

    # 2. FALLBACK - If no key, still calculate, don't say "tell me more"
    m = re.search(r'(\d+)\s*([\+\-\*x\/])\s*(\d+)', message.replace(',', ''))
    if m:
        a = float(m.group(1)); op = m.group(2); b = float(m.group(3))
        if op in ('x','*'): res = a*b; op_show = "x"
        elif op == '+': res = a+b; op_show = "+"
        elif op == '-': res = a-b; op_show = "-"
        else: res = a/b if b!=0 else 0; op_show = "/"
        return f"Here: {int(a)} {op_show} {int(b)} = {int(res) if res==int(res) else res}\nStep: {int(a)} {op_show} {int(b)} = {int(res) if res==int(res) else res}"
    if "light" in message.lower() and "science" in message.lower():
        return "Science Topic: Light\n\nLight is energy that helps us see. Sources: Sun, Torch, Candle, Lamp.\nIt travels in straight line. It forms shadows. It reflects in mirror.\nExample: When you stand in sun in Kabale, you see your shadow.\nWant more about light?"
    return f"I got: '{message}'. No GROQ_API_KEY found in Render. Add GROQ_API_KEY in Environment and redeploy."

def handle_master(body: str):
    parts = body.strip().split()
    cmd = parts[1].upper() if len(parts) > 1 else ""
    target = parts[2] if len(parts) > 2 else ""
    if cmd == "FREE" and target:
        u = get_user(target); u["plan"] = "FREE_MONTH"; return f"✅ FREE granted to {target}"
    if cmd in ("BROADCAST", "ALL"):
        bmsg = " ".join(parts[2:])
        broadcasts.append({"msg": bmsg, "time": datetime.now().isoformat()})
        return f"✅ Broadcast to {len(users)} customers: {bmsg}"
    if cmd == "CHECK" and target:
        u = users.get(target)
        return f"User {target}: {u}" if u else "No user"
    return f"👑 MASTER {MASTER}\nFREE / BROADCAST / CHECK"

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
    if message.strip().upper().startswith(MASTER):
        return jsonify({"reply": handle_master(message)})
    final_lang = lang if lang and lang != "auto" else detect_lang(message)
    user["lang"] = final_lang
    if voice_choice:
        user["voice"] = voice_choice
    user["history"].append({"role": "user", "content": message})
    user["messages"] += 1
    # THIS LINE IS THE FIX - Uses ask_ai (Groq), NOT old dumb one
    reply = ask_ai(message, final_lang, user["history"])
    user["history"].append({"role": "assistant", "content": reply})
    return jsonify({"reply": reply, "lang": final_lang, "voice": user["voice"]})

@app.route("/speak", methods=["POST","OPTIONS"])
def speak():
    if request.method == "OPTIONS":
        return jsonify({"ok": True})
    data = request.get_json() or {}
    text = data.get("text", ""); lang = data.get("lang", "en"); voice_choice = data.get("voiceChoice", "248")
    voice_id = voice_choice
    if not voice_id or voice_id == "auto":
        voice_id = "243" if lang == "nyn" else "245" if lang == "sw" else "248"
    if not SUNBIRD_KEY:
        return jsonify({"fallback": True, "voiceId": voice_id})
    try:
        r = requests.post("https://api.sunbird.ai/tts", headers={"Authorization": f"Bearer {SUNBIRD_KEY}", "Content-Type": "application/json"}, json={"text": text, "voice_id": voice_id}, timeout=30)
        if r.status_code != 200:
            return jsonify({"fallback": True, "voiceId": voice_id})
        tmp = "/tmp/julius_voice.mp3"; open(tmp, "wb").write(r.content)
        return send_file(tmp, mimetype="audio/mpeg")
    except Exception as e:
        return jsonify({"fallback": True, "voiceId": voice_id})

@app.route("/scan", methods=["POST"])
def scan():
    if "file" not in request.files:
        return jsonify({"reply": "No file"})
    f = request.files["file"]
    return jsonify({"reply": f"I received: {f.filename}. What should I do? 1) Translate 2) Explain 3) Summarize."})

@app.route("/wrong", methods=["POST"])
def wrong():
    data = request.get_json() or {}
    wrong_answers.append(data)
    return jsonify({"reply": "Thank you! I learned."})

FRONTEND_HTML = """
<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Julius AI</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:system-ui,Arial;background:#f2f4f7}.top{background:#075E54;color:#fff;padding:14px 16px;display:flex;gap:12px}.avatar{width:44px;height:44px;border-radius:50%;background:#fff;color:#075E54;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800}.top h1{margin:0;font-size:18px}.wrap{max-width:720px;margin:0 auto;padding:12px 12px 120px}.card{background:#fff;border-radius:16px;padding:14px;margin-bottom:12px}.card h2{margin:0 0 6px}label{font-size:13px;font-weight:600;display:block;margin-top:10px}select{width:100%;padding:11px;border:1px solid #ddd;border-radius:10px;margin-top:4px}.chat{background:#fff;border-radius:16px;padding:12px;min-height:260px}.msg{padding:10px 12px;border-radius:14px;margin:8px 0;max-width:88%;font-size:14px;white-space:pre-wrap}.me{background:#dcf8c6;margin-left:auto}.ai{background:#f1f1f1}.chips{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:12px 0}.chips button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer}.controls{display:flex;gap:8px;flex-wrap:wrap}.controls button{border:1px solid #ddd;background:#fff;padding:8px 12px;border-radius:999px;cursor:pointer}.controls button.active{background:#075E54;color:#fff}.bottom{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid #eee;padding:10px}.bottom-inner{max-width:720px;margin:0 auto;display:flex;gap:8px}.bottom input{flex:1;padding:12px;border:1px solid #ddd;border-radius:999px}.icon{width:44px;height:44px;border-radius:50%;border:none;cursor:pointer;background:#eee}.send{background:#075E54;color:#fff}.wrong{width:100%;margin-top:8px;background:#fff3cd;border:1px solid #ffe69c;padding:9px;border-radius:10px;cursor:pointer}.test{width:100%;margin-top:10px;background:#e7f6ff;border:1px solid #b8e0ff;padding:11px;border-radius:10px;cursor:pointer;font-weight:700}.status{font-size:12px;color:#666;margin-top:6px;text-align:center}</style></head><body>
<div class="top"><div class="avatar">J</div><div><h1>Julius AI 🤖</h1><p>Ask anything • Thinking Brain ON</p></div></div>
<div class="wrap"><div class="card"><h2>👋 Muraho! Agandi! Hello!</h2><p>I can help with <b>anything</b> — business, school, farming, health, translation, writing, maths.</p>
<label>🌍 Language:</label><select id="lang" onchange="saveChoice()"><option value="auto">🌍 Auto - Detect</option><option value="en">English</option><option value="lg">Luganda</option><option value="nyn">Runyankore / Rukiga</option><option value="sw">Swahili</option></select>
<label>🎙️ Choose Your Voice:</label><select id="voiceChoice" onchange="saveChoice()"><option value="248">👩 Female - Luganda</option><option value="243">👩 Female - Rukiga</option><option value="245">👩 Female - Swahili</option><option value="244">👨 Male - Rukiga</option><option value="249">👨 Male - Luganda</option><option value="auto">🤖 Auto</option></select>
<button class="test" onclick="testVoice()">🔊 TEST VOICE</button><div class="status" id="status">Ready.</div></div>
<div class="chat" id="chat"><div class="msg ai">Hello! I am Julius AI. Ask me anything. 😊 Try: 25*12 or Science topic light</div></div>
<div class="chips"><button onclick="quick('Translate this for me')">🌍 Translate</button><button onclick="quick('Explain this simply')">💡 Explain</button><button onclick="quick('Help me with business')">💼 Business</button><button onclick="quick('Help me with school')">📚 School</button><button onclick="quick('Help me with farming')">🌾 Farming</button><button onclick="quick('Help me with health')">🏥 Health</button></div>
<div class="controls"><button id="voiceBtn" class="active" onclick="toggleVoice()">🔊 Voice: ON</button><button onclick="stopVoice()">⏹️ Stop</button><button onclick="document.getElementById('file').click()">📄 Scan Document</button><input type="file" id="file" hidden accept="image/*,.pdf" onchange="scanDoc(this)"></div>
<button class="wrong" onclick="wrongAnswer()">⚠️ This Answer Was Wrong</button></div>
<div class="bottom"><div class="bottom-inner"><button class="icon" onclick="startMic()">🎤</button><input id="input" placeholder="Type or speak..." onkeypress="if(event.key==='Enter') sendMsg()"><button class="icon send" onclick="sendMsg()">➤</button></div></div>
<script>
let voiceOn=true,lastQ='',lastA='';
function saveChoice(){localStorage.setItem('myVoice',document.getElementById('voiceChoice').value);localStorage.setItem('myLang',document.getElementById('lang').value);}
function toggleVoice(){voiceOn=!voiceOn;document.getElementById('voiceBtn').textContent=voiceOn?'🔊 Voice: ON':'🔇 Voice: OFF';}
function stopVoice(){if(window.currentAudio)window.currentAudio.pause();if('speechSynthesis' in window)speechSynthesis.cancel();}
async function speak(text){if(!voiceOn)return;stopVoice();let voiceChoice=document.getElementById('voiceChoice').value;let lang=document.getElementById('lang').value;try{let res=await fetch('/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,lang,voiceChoice})});let ct=res.headers.get('Content-Type')||'';if(ct.includes('audio')){let blob=await res.blob();let url=URL.createObjectURL(blob);window.currentAudio=new Audio(url);window.currentAudio.play();return;}let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);}catch(e){let u=new SpeechSynthesisUtterance(text);speechSynthesis.speak(u);}}
function testVoice(){let lang=document.getElementById('lang').value;let s=lang==='nyn'?'Agandi! Ndi Julius AI.':lang==='lg'?'Oli otya! Nze Julius AI.':'Hello! I am Julius AI.';speak(s);}
function quick(t){document.getElementById('input').value=t;sendMsg();}
async function sendMsg(){let inp=document.getElementById('input');let text=inp.value.trim();if(!text)return;let chat=document.getElementById('chat');chat.innerHTML+='<div class="msg me">'+text+'</div>';inp.value='';lastQ=text;let lang=document.getElementById('lang').value;let voiceChoice=document.getElementById('voiceChoice').value;let userId=localStorage.getItem('uid')||('web-'+Date.now());localStorage.setItem('uid',userId);try{let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,lang,userId,voiceChoice})});let data=await res.json();lastA=data.reply;chat.innerHTML+='<div class="msg ai">'+data.reply+'</div>';speak(data.reply);}catch(e){chat.innerHTML+='<div class="msg ai">Network error.</div>';}}
function startMic(){let Rec=window.SpeechRecognition||window.webkitSpeechRecognition;if(!Rec){alert('Mic not supported');return;}let rec=new Rec();rec.lang='en-US';rec.onresult=e=>{document.getElementById('input').value=e.results[0][0].transcript;sendMsg();};rec.start();}
async function scanDoc(input){if(!input.files[0])return;let fd=new FormData();fd.append('file',input.files[0]);fd.append('lang',document.getElementById('lang').value);let res=await fetch('/scan',{method:'POST',body:fd});let data=await res.json();document.getElementById('chat').innerHTML+='<div class="msg ai">'+data.reply+'</div>';}
async function wrongAnswer(){let correct=prompt('What is correct?');if(!correct)return;await fetch('/wrong',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:lastQ,correct})});}
window.onload=()=>{let v=localStorage.getItem('myVoice');if(v)document.getElementById('voiceChoice').value=v;let l=localStorage.getItem('myLang');if(l)document.getElementById('lang').value=l;}
</script></body></html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
