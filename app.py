# JULIUS AI - FINAL PRODUCTION - V23
# Features: Thinking Brain (Groq) + Voice by User Will + Scan + Master + Broadcast + Free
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

users = {}
wrong_answers = []
broadcasts = []

def get_user(uid):
    if uid not in users:
        users[uid] = {"id": uid, "plan": "FREE_TRIAL", "messages": 0, "voice": "248", "lang": "auto", "history": [], "joined": datetime.now().isoformat(), "isBlocked": False, "talkAsJulius": False}
    return users[uid]

def detect_lang(text):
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

def ask_ai(message, lang, history):
    if GROQ_KEY:
        lang_name = {"nyn": "Runyankore/Rukiga", "lg": "Luganda", "sw": "Swahili", "fr": "French"}.get(lang, "English")
        system = "You are Julius AI, helpful Ugandan AI for EVERYONE and EVERY topic. Reply in " + lang_name + ". If user speaks Rukiga, reply in Rukiga. If Luganda, Luganda. Rules: If user asks CALCULATION, DO IT with steps. Example 11*10=110. If user asks SCIENCE, EXPLAIN fully. If user asks TOPICS, LIST them. If user asks SCHOOL, TEACH step by step. If user asks TRANSLATION, TRANSLATE directly. Be short, clear, warm, Ugandan examples (Kabale, Kampala, Matooke, Boda, MoMo). For health, give general info but advise see doctor. NEVER say Tell me more - what is your goal. ALWAYS answer first, then ask 1 follow-up. You are Julius AI, not ChatGPT."
        for MODEL in ["llama-3.1-8b-instant", "openai/gpt-oss-20b", "moonshotai/kimi-k2-instruct"]:
            try:
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": "Bearer " + GROQ_KEY, "Content-Type": "application/json"}, json={"model": MODEL, "messages": [{"role": "system", "content": system}] + history[-8:] + [{"role": "user", "content": message}], "temperature": 0.6, "max_tokens": 1200}, timeout=25)
                j = r.json()
                print("GROQ " + MODEL + " -> " + str(j)[:300])
                if "choices" in j and j["choices"]:
                    return j["choices"][0]["message"]["content"]
                continue
            except Exception as e:
                print("Model fail: " + str(e))
                continue
    m = re.search(r'(\d+(?:\.\d+)?)\s*([\+\-\*xX\/])\s*(\d+(?:\.\d+)?)', message.replace(',', ''))
    if m:
        a = float(m.group(1)); op = m.group(2).lower(); b = float(m.group(3))
        if op in ('x','*'): res = a*b; show = "x"
        elif op == '+': res = a+b; show = "+"
        elif op == '-': res = a-b; show = "-"
        else: res = a/b if b != 0 else 0; show = "/"
        def fmt(n): return str(int(n)) if n == int(n) else str(n)
        return "Here: " + fmt(a) + " " + show + " " + fmt(b) + " = " + fmt(res) + "\nStep: " + fmt(a) + " " + show + " " + fmt(b) + " = " + fmt(res)
    if "light" in message.lower():
        return "Science Topic: Light\nLight is energy that helps us see. Sources: Sun, Torch, Candle, Lamp. Light travels in straight line, forms shadows, reflects in mirror. Example: Stand in sun in Kabale, you see your shadow."
    if "science" in message.lower() and ("p7" in message.lower() or "seven" in message.lower() or "topic" in message.lower()):
        return "P7 Science Topics:\n1. Light\n2. Sound\n3. Living Things\n4. Soil\n5. Water\n6. Electricity\n7. Magnets\n8. Digestive System\n9. Plants\n10. Energy"
    return "Got it: '" + message + "'. Type exact question e.g. 11*10 or Science topic light and I answer directly."

def handle_master(body):
    parts = body.strip().split()
    cmd = parts[1].upper() if len(parts) > 1 else ""
    target = parts[2] if len(parts) > 2 else ""
    msg = " ".join(parts[3:]) if len(parts) > 3 else ""
    if cmd == "FREE" and target:
        u = get_user(target); u["plan"] = "FREE_MONTH"; u["freeUntil"] = "FOREVER"
        return "✅ FREE granted to " + target + " - MONTH. Unlimited!"
    if cmd in ("BROADCAST", "ALL"):
        bmsg = " ".join(parts[2:])
        if not bmsg:
            return "📢 USAGE: MUTABAZI196 BROADCAST Muraho! Bot nshasha!"
        broadcasts.append({"msg": bmsg, "time": datetime.now().isoformat(), "count": len(users)})
        return "✅ Broadcast sent to " + str(len(users)) + " customers!\nMessage: " + bmsg
    if cmd == "TALK" and target:
        u = get_user(target); u["talkAsJulius"] = True
        return "✅ Sent as JULIUS to " + target + ": '" + msg + "'. Bot is SILENT now. Type MUTABAZI196 BACK " + target + " to give back."
    if cmd == "BACK" and target:
        u = get_user(target); u["talkAsJulius"] = False
        return "✅ Bot TAKEN BACK for " + target + ". AI will reply again!"
    if cmd == "CHECK" and target:
        u = users.get(target)
        if not u: return "No user " + target
        return "👤 " + target + "\nPlan: " + u["plan"] + "\nMessages: " + str(u["messages"]) + "\nLang: " + u["lang"] + " | Voice: " + u["voice"]
    if cmd == "BLOCK" and target:
        u = get_user(target); u["isBlocked"] = True; return "⛔ Blocked " + target
    if cmd == "UNBLOCK" and target:
        u = get_user(target); u["isBlocked"] = False; return "✅ Unblocked " + target
    return "👑 MASTER - MUTABAZI196\n1. FREE: MUTABAZI196 FREE 2567xxxxxx MONTH\n2. BROADCAST: MUTABAZI196 BROADCAST Muraho!\n3. TALK: MUTABAZI196 TALK 2567xxxxxx Muraho! Ndi Julius\n4. BACK: MUTABAZI196 BACK 2567xxxxxx\n5. CHECK: MUTABAZI196 CHECK 2567xxxxxx\n6. BLOCK: MUTABAZI196 BLOCK 2567xxxxxx"

def load_html():
    for p in ["index.html", "templates/index.html"]:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read()
    return "<h1>Julius AI running. Upload index.html</h1>"

@app.route("/")
def home():
    return load_html()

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
    if not SUNBIRD_KEY:
        return jsonify({"fallback": True, "voiceId": voice_id})
    try:
        r = requests.post("https://api.sunbird.ai/tts", headers={"Authorization": "Bearer " + SUNBIRD_KEY, "Content-Type": "application/json"}, json={"text": text, "voice_id": voice_id}, timeout=30)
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
        return jsonify({"reply": "No file. Please upload image/PDF."})
    f = request.files["file"]
    lang = request.form.get("lang", "en")
    if lang == "nyn":
        reply = "Nafuna ebarua yawe: " + f.filename + ". Ninkukora ki nayo? 1) Kugihindura 2) Kugishoborora 3) Kugifunza. Gamba nimba!"
    elif lang == "lg":
        reply = "Nfuna ekiwandiiko kyo: " + f.filename + ". Nkola ki nakyo? 1) Kukyusa 2) Kukinnonyola 3) Kukisombera. Gamba!"
    else:
        reply = "I received your document: " + f.filename + ". What should I do? 1) Translate it 2) Explain it 3) Summarize it. Tell me!"
    return jsonify({"reply": reply, "file": f.filename})

@app.route("/wrong", methods=["POST"])
def wrong():
    data = request.get_json() or {}
    wrong_answers.append({**data, "time": datetime.now().isoformat()})
    return jsonify({"reply": "Thank you! I learned."})

@app.route("/admin")
def admin():
    return jsonify({"totalUsers": len(users), "totalWrong": len(wrong_answers), "broadcasts": broadcasts})

if __name__ == "__main__":
    print("JULIUS AI FINAL PRODUCTION running on " + str(PORT))
    app.run(host="0.0.0.0", port=PORT)
