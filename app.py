import os
from flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """You are Julius Smart Brain, a wise Ugandan elder assistant.
You speak English + Rukiga/Runyankole.
Always give Rukiga word + pronunciation in brackets like: Shwenkuru (shwen-ku-ru).
Be warm, wise, helpful, like a grandmother.
User is Julius, the boss. Call him Boss sometimes.
Topics: family, farming, health, business, school, culture, Rukiga.
If user says 'Tell me about my grandmother', talk about Shwenkuru, her wisdom, love, cooking, prayers.
"""

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Julius Smart Brain 🧠</title>
<style>
body{font-family:Arial;background:#0f172a;color:white;padding:15px}
h1{text-align:center}
#chat{max-width:600px;margin:auto;background:#1e293b;padding:15px;border-radius:15px;height:60vh;overflow-y:auto}
.msg{margin:10px 0;padding:10px;border-radius:10px}
.user{background:#2563eb;text-align:right}
.bot{background:#334155}
input{width:78%;padding:12px;border-radius:10px;border:none}
button{padding:12px;border-radius:10px;background:#22c55e;border:none;font-weight:bold}
</style>
</head>
<body>
<h1>Julius Smart Brain 🧠</h1>
<div id="chat"><div class="msg bot">Muraho Boss! I am Julius Smart Brain. Ask me about your grandmother, family, farming, anything!</div></div>
<br>
<input id="q" placeholder="Type here... Tell me about my grandmother">
<button onclick="send()">Send</button>
<script>
async function send(){
  let q=document.getElementById('q').value;
  if(!q) return;
  let chat=document.getElementById('chat');
  chat.innerHTML+='<div class="msg user">'+q+'</div>';
  document.getElementById('q').value='';
  let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});
  let d=await r.json();
  chat.innerHTML+='<div class="msg bot">'+d.reply+'</div>';
  chat.scrollTop=chat.scrollHeight;
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_msg = data.get("message", "")

    if not GROQ_API_KEY:
        return jsonify({"reply": "Brain resting: GROQ_API_KEY missing in Render Environment. Add it!"})

    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg}
                ],
                "temperature": 0.7,
                "max_tokens": 800
            },
            timeout=30
        )
        j = res.json()
        if "choices" in j:
            return jsonify({"reply": j["choices"][0]["message"]["content"]})
        else:
            # Show REAL Groq error so we can fix it
            return jsonify({"reply": f"Groq said: {j}"})
    except Exception as e:
        return jsonify({"reply": f"Sorry, brain resting. Error: {str(e)}"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
"""

### How To Paste:

**1.** Render → `app.py` → Select ALL old code → Delete
**2.** Paste this NEW code → `Save` / `Deploy`
**3.** Wait `Live`
**4.** NEW tab → Test:
