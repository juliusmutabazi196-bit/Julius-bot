import os
import requests
from flask import Flask
from flask import request
from flask import jsonify
from flask import send_file
from dictionary import get_pron

app = Flask(__name__)

PAID = set()
CHATS = {}
HISTORY = {}
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")

def smart_brain(msg, phone):
    hist = HISTORY.get(phone, [])[-6:]
    hist.append({"role": "user", "content": msg})
    system = (
      "You are Julius, warm expert Rukiga "
      "teacher from Kabale. "
      "RULES: "
      "1. ALWAYS give Rukiga + pronunciation. "
      "Example: Agandi (a-ga-ndi). "
      "2. Every Rukiga word needs pronunciation. "
      "3. Explain culture. "
      "4. Be warm like grandmother. "
      "5. Never say you are AI. You are Julius. "
      "6. Keep answers short."
    )
    if not GROQ_KEY:
        return "Add GROQ_API_KEY in Render."
    try:
        r = requests.post(
          "https://api.groq.com/openai/v1/chat/completions",
          headers={
            "Authorization": "Bearer " + GROQ_KEY,
            "Content-Type": "application/json"
          },
          json={
            "model": "llama-3.1-8b-instant",
            "messages": [
              {"role": "system", "content": system}
            ] + hist,
            "temperature": 0.7,
            "max_tokens": 500
          },
          timeout=25
        )
        ans = r.json()["choices"][0]["message"]["content"]
        hist.append({"role": "assistant", "content": ans})
        HISTORY[phone] = hist
        return ans
    except:
        return "Sorry, brain resting. Try again."

def master(msg, phone):
    m = msg.upper()
    if "JULIUS 1999 STATUS" in m:
        return (
          "MASTER STATUS:\n"
          + "Paid: " + str(len(PAID)) + "\n"
          + "Chats: " + str(len(CHATS)) + "\n"
          + "Brain: SMART + PRON ON"
        )
    if "JULIUS 1999 ADD" in m:
        num = msg.split()[-1]
        PAID.add(num)
        return "Added " + num
    if "JULIUS 1999 REMOVE" in m:
        num = msg.split()[-1]
        PAID.discard(num)
        return "Removed " + num
    if "JULIUS 1999 CLEAR" in m:
        HISTORY.clear()
        return "Memory cleared"
    return None

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    msg = data.get("message", "")
    phone = data.get("phone", "web")
    r = master(msg, phone)
    if r is not None:
        return jsonify({"reply": r})
    CHATS[phone] = CHATS.get(phone, 0) + 1
    if phone not in PAID and CHATS[phone] > 5:
        return jsonify({
          "reply": "Free limit done! Pay 5000 UGX."
        })
    ans = smart_brain(msg, phone)
    return jsonify({"reply": ans})

@app.route("/pron", methods=["POST"])
def pron_route():
    data = request.get_json(force=True)
    word = data.get("word", "")
    return jsonify({
      "word": word,
      "pron": get_pron(word)
    })

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        return request.args.get("hub.challenge", "")
    return "ok"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
