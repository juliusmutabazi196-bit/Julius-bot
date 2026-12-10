import os, json, requests
from flask import Flask, request, jsonify
from datetime import datetime
app = Flask(__name__)
K = os.environ.get("GROQ_API_KEY", "")
M = "MUTABAZI196"
V = {"MUTABAZI196": 3650, "JULIUS-500": 1, "JULIUS-2500": 7, "JULIUS-5000": 30, "FRIENDS-10000": 30}
CF = "/tmp/c.json"
UF = "/tmp/u.json"
MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
FREE_LIMIT = 10
def load(p, d):
    try:
        if os.path.exists(p):
            return json.load(open(p))
    except:
        pass
    return d
def save(p, d):
    try:
        json.dump(d, open(p, "w"))
    except:
        pass
def lang(t):
    t = t.lower()
    if any(w in t for w in ["oraire", "osiibire", "webare", "agandi", "ruhanga", "indikuringi"]):
        return "rukiga"
    if any(w in t for w in ["oli otya", "gyebale", "katonda"]):
        return "luganda"
    if any(w in t for w in ["habari", "asante", "karibu"]):
        return "swahili"
    return "english"
def greet(t, lg, cid):
    t = t.lower()
    us = load(UF, [])
    nm = ""
    for c in us:
        if c["id"] == cid:
            nm = " " + c.get("name", "")
    if lg == "rukiga":
        if "agandi" in t:
            return "Agandi" + nm + " Nimarungi Oraire ota"
        if "oraire" in t:
            return "Ndaire gye" + nm + " Nawe oraire ota"
        if "webare" in t:
            return "Webare kusiima" + nm
        return None
    if lg == "english":
        if "how are you" in t:
            return "I am fine" + nm + " How are you"
        if "hello" in t or t == "hi":
            return "Hello" + nm + " I am Julius"
        if "my name is" in t:
            nn = t.replace("my name is", "").strip().title()
            for c in us:
                if c["id"] == cid:
                    c["name"] = nn
            save(UF, us)
            return "Nice to meet you " + nn
        return None
    if lg == "luganda" and "oli otya" in t:
        return "Bulungi" + nm + " Nawe oli otya"
    if lg == "swahili" and "habari" in t:
        return "Nzuri sana" + nm + " Nawe habari"
    return None
def prompt(lg):
    if lg == "rukiga":
        return "You are JULIUS teacher in Kabale. Reply ONLY in Rukiga Baibuli spelling. Never Luganda. Explain school step by step. Maths step, Science example, Bible verse."
    if lg == "luganda":
        return "You are JULIUS teacher. Reply ONLY in Luganda. Explain school step by step."
    if lg == "swahili":
        return "You are JULIUS teacher. Reply ONLY in Swahili. Explain school step by step."
    return "You are JULIUS teacher in Kabale. Reply in simple English. Teach Maths Science Bible. Explain step by step. Maths Step 1 Step 2 Answer. Science What Where Why Example. Photosynthesis sunlight leaves water carbon dioxide oxygen glucose equation."
def brain(txt, lg, cid):
    g = greet(txt, lg, cid)
    if g:
        return g
    if not K:
        return "Owner has not added GROQ_API_KEY in Render"
    hs = load(CF, {}).get(cid, [])[-6:]
    ms = [{"role": "system", "content": prompt(lg)}]
    for h in hs:
        ms.append({"role": "user" if h["who"] == "user" else "assistant", "content": h["text"]})
    ms.append({"role": "user", "content": txt})
    hd = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
    for model_name in MODELS:
        try:
            pl = {"model": model_name, "messages": ms, "temperature": 0.7, "max_tokens": 500}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hd, json=pl, timeout=30)
            j = r.json()
            print("TRY", model_name, j)
            if "choices" in j:
                return j["choices"][0]["message"]["content"]
            print("Model failed", model_name, j.get("error"))
            continue
        except Exception as e:
            print("Model crash", model_name, e)
            continue
    return "All Groq models failed. Check GROQ_API_KEY."
@app.route("/")
def home():
    p = "<!DOCTYPE html><html><head><meta charset='UTF-8'>"
    p += "<title>JULIUS AI</title></head><body>"
    p += "<h2>JULIUS AI</h2><div id='c'></div>"
    p += "<input id='i' placeholder='Type Agandi'>"
    p += "<button onclick='s()'>Send</button>"
    p += "<div><input id='v' placeholder='Voucher code'>"
    p += "<button onclick='pay()'>Pay Unlock</button></div>"
    p += "<script>let cid=localStorage.getItem('j')||'C1';"
    p += "localStorage.setItem('j',cid);"
    p += "function m(w,t){let c=document.getElementById('c');"
    p += "let d=document.createElement('div');d.textContent=t;"
    p += "c.appendChild(d);}"
    p += "async function s(){let i=document.getElementById('i');"
    p += "let t=i.value.trim();if(!t)return;m('u',t);i.value='';"
    p += "m('a','Thinking...');"
    p += "let r=await fetch('/api/chat',{method:'POST',"
    p += "headers:{'Content-Type':'application/json'},"
    p += "body:JSON.stringify({text:t,customer_id:cid})});"
    p += "let j=await r.json();m('a',j.reply);}"
    p += "async function pay(){let v=document.getElementById('v').value;"
    p += "let r=await fetch('/api/pay',{method:'POST',"
    p += "headers:{'Content-Type':'application/json'},"
    p += "body:JSON.stringify({code:v,customer_id:cid})});"
    p += "let j=await r.json();alert(j.thank_you||'Wrong code');}"
    p += "m('a','Agandi I am JULIUS You have 10 FREE messages');</script></body></html>"
    return p
@app.route("/health")
def health():
    return jsonify({"status": "ok"})
@app.route("/api/check-key")
def check():
    if not K:
        return jsonify({"has_key": "NO"})
    for model_name in MODELS:
        try:
            hd = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
            pl = {"model": model_name, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hd, json=pl, timeout=15)
            j = r.json()
            if "choices" in j:
                return jsonify({"has_key": "YES", "test": "GROQ WORKING", "model": model_name})
        except:
            continue
    return jsonify({"has_key": "YES", "test": "GROQ FAILED"})
@app.route("/api/chat", methods=["POST"])
def chat():
    d = request.get_json() or {}
    txt = d.get("text", "").strip()
    cid = d.get("customer_id", "C1")
    if not txt:
        return jsonify({"error": "Empty"}), 400
    lg = lang(txt)
    ch = load(CF, {})
    user_chats = ch.get(cid, [])
    user_count = 0
    for m in user_chats:
        if m["who"] == "user":
            user_count += 1
    us = load(UF, [])
    paid = False
    for c in us:
        if c["id"] == cid and c.get("paid"):
            paid = True
    if user_count >= FREE_LIMIT and not paid:
        if lg == "rukiga":
            msg = "Webare munonga. Okozeze obusente bwawe obwokubanza 10. Reeba 500 za hati, nari 2500 za wiki. Senteza voucher code to continue."
        elif lg == "luganda":
            msg = "Webale nyo. Okozeze obubaka bwo obwereere 10. Sasula 500 olwaleero, oba 2500 olwa wiki. Senteza voucher code."
        else:
            msg = "Thank you. Your 10 FREE messages are finished. Pay 500 for today, or 2500 for week. Enter voucher code to continue."
        return jsonify({"reply": msg, "lang": lg, "need_pay": True})
    rp = brain(txt, lg, cid)
    if cid not in ch:
        ch[cid] = []
    ch[cid].append({"who": "user", "text": txt})
    ch[cid].append({"who": "ai", "text": rp})
    save(CF, ch)
    left = FREE_LIMIT - (user_count + 1)
    if left >= 0 and not paid:
        if lg == "rukiga":
            rp = rp + "\n\nObusente obwokubanza obusigaire: " + str(left)
        else:
            rp = rp + "\n\nFree left: " + str(left)
    return jsonify({"reply": rp, "lang": lg})
@app.route("/api/translate", methods=["POST"])
def translate():
    d = request.get_json() or {}
    txt = d.get("text", "")
    to = d.get("to", "rukiga")
    if not K:
        return jsonify({"translated": "Add GROQ_API_KEY"}), 200
    hd = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
    for model_name in MODELS:
        try:
            pl = {"model": model_name, "messages": [{"role": "system", "content": "Translate to " + to}, {"role": "user", "content": txt}], "temperature": 0.2, "max_tokens": 500}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hd, json=pl, timeout=25)
            j = r.json()
            if "choices" in j:
                return jsonify({"translated": j["choices"][0]["message"]["content"], "to": to})
        except:
            continue
    return jsonify({"translated": "Translate failed"}), 200
@app.route("/api/pay", methods=["POST"])
def pay():
    d = request.get_json() or {}
    code = d.get("code", "").strip().upper()
    cid = d.get("customer_id", "C1")
    if code not in V:
        return jsonify({"ok": False}), 400
    us = load(UF, [])
    found = False
    for c in us:
        if c["id"] == cid:
            c["paid"] = True
            found = True
    if not found:
        us.append({"id": cid, "paid": True, "name": ""})
    save(UF, us)
    return jsonify({"ok": True, "days": V[code], "thank_you": "Webare Oguze " + code + " You are unlocked"})
@app.route("/api/admin", methods=["POST"])
def admin():
    d = request.get_json() or {}
    if d.get("code", "") != M:
        return jsonify({"ok": False}), 403
    return jsonify({"ok": True, "customers": load(UF, [])})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))