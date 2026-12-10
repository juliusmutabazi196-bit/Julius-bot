import os, json, requests, random, string
from flask import Flask, request, jsonify
from datetime import datetime
app = Flask(__name__)
K = os.environ.get("GROQ_API_KEY", "")
# YOUR MASTER CODES - FROM YOUR SCREENSHOT
MASTER = "MUTABAZI96"
MASTER_CODES = ["MUTABAZI96", "MUTABAZI196", "JULIUS-BOSS-2026", "KABALE-MASTER-99"]
M = "MUTABAZI96"
PAY_NUMBER = "0794685901"
PAY_NAME = "MUTABAZI"
V = {"MUTABAZI96": 3650, "MUTABAZI196": 3650, "JULIUS-BOSS-2026": 3650, "KABALE-MASTER-99": 3650, "JULIUS-500": 1, "JULIUS-2500": 7, "JULIUS-5000": 30, "FRIENDS-10000": 30}
CF = "/tmp/c.json"
UF = "/tmp/u.json"
PF = "/tmp/p.json"
GF = "/tmp/g.json"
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
        return "You are JULIUS teacher in Kabale. Reply ONLY in Rukiga Baibuli spelling. NEVER use Luganda Swahili English words. Never mix. Use Agandi Webare Ruhanga. Explain school step by step."
    if lg == "luganda":
        return "You are JULIUS teacher. Reply ONLY in Luganda. NEVER use Rukiga Swahili English words. Never mix. Use Oli otya Gyebale Katonda. Explain school step by step."
    if lg == "swahili":
        return "You are JULIUS teacher. Reply ONLY in Swahili. NEVER use Rukiga Luganda English words. Never mix. Use Habari Asante Mungu. Explain school step by step."
    return "You are JULIUS teacher in Kabale. Reply ONLY in English. NEVER use Rukiga Luganda Swahili words. Never mix. Explain step by step. Maths Step 1 Step 2 Answer. Science What Where Why Example."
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
            if "choices" in j:
                return j["choices"][0]["message"]["content"]
            continue
        except:
            continue
    return "All Groq models failed. Check GROQ_API_KEY."
def make_code(plan):
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return plan + "-" + code
def master_cmd(txt, cid):
    # txt is UPPER, starts with MUTABAZI96
    t = txt.strip().upper()
    if t == "MUTABAZI96 BOSS" or t == "MUTABAZI96 ME":
        us = load(UF, [])
        found = False
        for c in us:
            if c["id"] == cid:
                c["paid"] = True
                c["is_boss"] = True
                found = True
        if not found:
            us.append({"id": cid, "paid": True, "is_boss": True, "name": "BOSS MUTABAZI"})
        save(UF, us)
        return "Webare Boss. This phone is now BOSS. You chat FREE forever. No limit. No pay."
    if t.startswith("MUTABAZI96 GIFT"):
        parts = t.split()
        days = 30
        if len(parts) >= 3:
            try:
                days = int(parts[2])
            except:
                days = 30
        code = "GIFT-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        gifts = load(GF, [])
        gifts.append({"code": code, "days": days, "used": False, "by": ""})
        save(GF, gifts)
        return "Gift Created Boss. Give this code to your best customer: " + code + " It gives " + str(days) + " DAYS FREE. Tell them to type it in Voucher box."
    if t.startswith("MUTABAZI96 CUSTOMERS"):
        us = load(UF, [])
        if "CLEAR" in t:
            save(UF, [])
            return "Customers list cleared."
        if "PAID" in t:
            us = [c for c in us if c.get("paid")]
        if "TODAY" in t:
            today = datetime.now().strftime("%Y-%m-%d")
            us = [c for c in us if today in str(c.get("lastSeen", ""))]
        if "ALL" not in t:
            us = us[-20:]
        out = "YOUR CUSTOMERS: " + str(len(us)) + " Total\n"
        for c in us:
            status = "PAID" if c.get("paid") else "FREE"
            out += c.get("name", "No name") + " | " + c.get("lang", "") + " | " + status + " | Chats: " + str(c.get("chats", 0)) + "\n"
        return out
    return None
@app.route("/")
def home():
    p = "<!DOCTYPE html><html><head><meta charset='UTF-8'>"
    p += "<title>JULIUS AI</title></head><body>"
    p += "<h2>JULIUS AI - Voice + Auto Pay</h2><div id='c'></div>"
    p += "<input id='i' placeholder='Type Agandi'>"
    p += "<button onclick='s()'>Send</button>"
    p += "<button onclick='listen()'>Mic Speak</button>"
    p += "<div id='payBox' style='border:1px solid black;padding:10px;margin-top:10px'>"
    p += "<b>WHERE TO PAY - AUTOMATIC:</b><br>"
    p += "1. Send 500 to 0794685901 MTN MoMo Name MUTABAZI<br>"
    p += "2. Copy Transaction ID from MoMo SMS<br>"
    p += "3. Choose Plan + Enter Transaction ID<br>"
    p += "<select id='plan'><option value='JULIUS-500'>500 - 1 Day</option>"
    p += "<option value='JULIUS-2500'>2500 - 7 Days</option>"
    p += "<option value='JULIUS-5000'>5000 - 30 Days</option></select><br>"
    p += "<input id='tx' placeholder='MoMo Transaction ID'>"
    p += "<button onclick='autoPay()'>I Have Paid - Unlock Me</button><br>"
    p += "OR Enter Voucher / Gift Code:<br>"
    p += "<input id='v' placeholder='Voucher / Gift Code'>"
    p += "<button onclick='pay()'>Unlock With Code</button></div>"
    p += "<script>let cid=localStorage.getItem('j')||'C1';"
    p += "localStorage.setItem('j',cid);"
    p += "function voiceLang(lg){if(lg=='rukiga')return 'en-UG';"
    p += "if(lg=='luganda')return 'lg-UG';"
    p += "if(lg=='swahili')return 'sw-KE';"
    p += "return 'en-US';}"
    p += "function speak(txt,lg){try{let u=new SpeechSynthesisUtterance(txt);"
    p += "u.lang=voiceLang(lg);u.rate=0.9;"
    p += "speechSynthesis.cancel();speechSynthesis.speak(u);}catch(e){}}"
    p += "function m(w,t,lg){let c=document.getElementById('c');"
    p += "let d=document.createElement('div');d.textContent=t;"
    p += "let b=document.createElement('button');b.textContent='Voice';"
    p += "b.onclick=function(){speak(t,lg);};"
    p += "d.appendChild(b);c.appendChild(d);}"
    p += "async function s(){let i=document.getElementById('i');"
    p += "let t=i.value.trim();if(!t)return;m('u',t,'english');i.value='';"
    p += "m('a','Thinking...','english');"
    p += "let r=await fetch('/api/chat',{method:'POST',"
    p += "headers:{'Content-Type':'application/json'},"
    p += "body:JSON.stringify({text:t,customer_id:cid})});"
    p += "let j=await r.json();"
    p += "document.querySelectorAll('div').forEach(e=>{if(e.textContent.includes('Thinking'))e.remove();});"
    p += "m('a',j.reply,j.lang);speak(j.reply,j.lang);}"
    p += "async function pay(){let v=document.getElementById('v').value;"
    p += "let r=await fetch('/api/pay',{method:'POST',"
    p += "headers:{'Content-Type':'application/json'},"
    p += "body:JSON.stringify({code:v,customer_id:cid})});"
    p += "let j=await r.json();alert(j.thank_you||'Wrong code');}"
    p += "async function autoPay(){let tx=document.getElementById('tx').value;"
    p += "let plan=document.getElementById('plan').value;"
    p += "if(!tx){alert('Enter MoMo Transaction ID');return;}"
    p += "let r=await fetch('/api/auto-pay',{method:'POST',"
    p += "headers:{'Content-Type':'application/json'},"
    p += "body:JSON.stringify({tx:tx,plan:plan,customer_id:cid})});"
    p += "let j=await r.json();alert(j.message||j.error);}"
    p += "function listen(){try{let R=new (window.SpeechRecognition||window.webkitSpeechRecognition)();"
    p += "R.lang='en-US';R.onresult=function(e){document.getElementById('i').value=e.results[0][0].transcript;s();};"
    p += "R.start();}catch(e){alert('Mic not supported');}}"
    p += "m('a','Agandi I am JULIUS You have 10 FREE messages','rukiga');</script></body></html>"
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
    # MASTER COMMANDS - CHECK FIRST
    if txt.upper().startswith("MUTABAZI96"):
        res = master_cmd(txt, cid)
        if res:
            return jsonify({"reply": res, "lang": "english"})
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
            msg = "Webare munonga. Okozeze obusente bwawe obwokubanza 10. Send 500 to 0794685901 MTN MoMo Name MUTABAZI Copy Transaction ID and click I Have Paid to unlock automatically."
        elif lg == "luganda":
            msg = "Webale nyo. Okozeze obubaka bwo obwereere 10. Send 500 to 0794685901 MTN MoMo Name MUTABAZI"
        else:
            msg = "Thank you. Your 10 FREE messages are finished. Send 500 to 0794685901 MTN MoMo Name MUTABAZI Copy Transaction ID and click I Have Paid to unlock automatically."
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
@app.route("/api/auto-pay", methods=["POST"])
def auto_pay():
    d = request.get_json() or {}
    tx = d.get("tx", "").strip()
    plan = d.get("plan", "JULIUS-500").strip().upper()
    cid = d.get("customer_id", "C1")
    if not tx or len(tx) < 5:
        return jsonify({"error": "Enter valid MoMo Transaction ID"}), 400
    pays = load(PF, [])
    for p in pays:
        if p["tx"] == tx:
            return jsonify({"error": "This Transaction ID already used. Use new payment."}), 400
    new_code = make_code(plan)
    pays.append({"tx": tx, "code": new_code, "plan": plan, "cid": cid, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
    save(PF, pays)
    us = load(UF, [])
    found = False
    for c in us:
        if c["id"] == cid:
            c["paid"] = True
            found = True
    if not found:
        us.append({"id": cid, "paid": True, "name": ""})
    save(UF, us)
    return jsonify({"ok": True, "code": new_code, "message": "Webare! Payment received. Your Auto Voucher is " + new_code + " You are unlocked now. Boss will verify Transaction " + tx})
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
            pl = {"model": model_name, "messages": [{"role": "system", "content": "Translate ONLY to " + to + " Never mix languages."}, {"role": "user", "content": txt}], "temperature": 0.2, "max_tokens": 500}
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
    if code in MASTER_CODES:
        us = load(UF, [])
        found = False
        for c in us:
            if c["id"] == cid:
                c["paid"] = True
                c["is_boss"] = True
                found = True
        if not found:
            us.append({"id": cid, "paid": True, "is_boss": True, "name": "BOSS"})
        save(UF, us)
        return jsonify({"ok": True, "days": 3650, "thank_you": "Webare Boss Master Unlocked Forever"})
    if code.startswith("GIFT-"):
        gifts = load(GF, [])
        for g in gifts:
            if g["code"] == code and not g["used"]:
                g["used"] = True
                g["by"] = cid
                save(GF, gifts)
                us = load(UF, [])
                found = False
                for c in us:
                    if c["id"] == cid:
                        c["paid"] = True
                        found = True
                if not found:
                    us.append({"id": cid, "paid": True, "name": "GIFT CUSTOMER"})
                save(UF, us)
                return jsonify({"ok": True, "days": g["days"], "thank_you": "Webare! Gift Accepted. You have " + str(g["days"]) + " DAYS FREE from Boss."})
        return jsonify({"ok": False}), 400
    if code not in V:
        pays = load(PF, [])
        for p in pays:
            if p["code"] == code:
                us = load(UF, [])
                found = False
                for c in us:
                    if c["id"] == cid:
                        c["paid"] = True
                        found = True
                if not found:
                    us.append({"id": cid, "paid": True, "name": ""})
                save(UF, us)
                return jsonify({"ok": True, "days": 1, "thank_you": "Webare Auto Voucher Accepted You are unlocked"})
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
    if d.get("code", "") not in MASTER_CODES:
        return jsonify({"ok": False}), 403
    return jsonify({"ok": True, "customers": load(UF, []), "payments": load(PF, []), "gifts": load(GF, [])})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
