import os, json, requests, random, string
from flask import Flask, request, jsonify
from datetime import datetime
app = Flask(__name__)
K = os.environ.get("GROQ_API_KEY", "")
# === JULIUS - PUT YOUR MASTER CODES BACK HERE - SAME AS BEFORE ===
MASTER = "YOUR_MASTER_CODE_HERE"
MASTER_CODES = ["YOUR_MASTER_CODE_1", "YOUR_MASTER_CODE_2", "YOUR_MASTER_CODE_3", "YOUR_MASTER_CODE_4"]
M = "YOUR_MASTER_CODE_HERE"
PAY_NUMBER = "0794685901"
PAY_NAME = "MUTABAZI"
V = {"YOUR_CODE_500": 1, "YOUR_CODE_2500": 7, "YOUR_CODE_5000": 30, "FRIENDS-10000": 30}
# === FIXED - NO MORE /tmp - Files now survive restart like Tracker ===
CF = "c.json"
UF = "u.json"
PF = "p.json"
GF = "g.json"
MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
FREE_LIMIT = 10
BACKUP_USERS = []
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
    # Also keep backup in memory so /tmp delete never loses customers
    if p == UF and isinstance(d, list):
        global BACKUP_USERS
        BACKUP_USERS = d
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
        return "You are JULIUS teacher in Kabale. Reply ONLY in Rukiga Baibuli spelling. NEVER use Luganda Swahili English words. Never mix. Use Agandi Webare Ruhanga. Explain school step by step. Be smart, think deeply, give full answer."
    if lg == "luganda":
        return "You are JULIUS teacher. Reply ONLY in Luganda. NEVER use Rukiga Swahili English words. Never mix. Use Oli otya Gyebale Katonda. Explain school step by step. Be smart, think deeply, give full answer."
    if lg == "swahili":
        return "You are JULIUS teacher. Reply ONLY in Swahili. NEVER use Rukiga Luganda English words. Never mix. Use Habari Asante Mungu. Explain school step by step. Be smart, think deeply, give full answer."
    return "You are JULIUS teacher in Kabale. Reply ONLY in English. NEVER use Rukiga Luganda Swahili words. Never mix. Explain step by step. Think deeply. Maths Step 1 Step 2 Answer. Science What Where Why Example. Give full smart answer, not short."
def brain(txt, lg, cid):
    g = greet(txt, lg, cid)
    if g:
        return g
    if not K:
        return "Owner has not added GROQ_API_KEY in Render. Go to Render - Environment - Add GROQ_API_KEY"
    hs = load(CF, {}).get(cid, [])[-8:]
    ms = [{"role": "system", "content": prompt(lg)}]
    for h in hs:
        ms.append({"role": "user" if h["who"] == "user" else "assistant", "content": h["text"]})
    ms.append({"role": "user", "content": txt})
    hd = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
    for model_name in MODELS:
        try:
            pl = {"model": model_name, "messages": ms, "temperature": 0.7, "max_tokens": 700}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hd, json=pl, timeout=40)
            j = r.json()
            if "choices" in j:
                return j["choices"][0]["message"]["content"]
            continue
        except:
            continue
    return "Julius failed to think. Check GROQ_API_KEY in Render. Key may be wrong or expired."
def make_code(plan):
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return plan + "-" + code
def master_cmd(txt, cid):
    t = txt.strip().upper()
    if t == MASTER + " BOSS" or t == MASTER + " ME":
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
    if t.startswith(MASTER + " GIFT"):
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
        return "Gift Created Boss. Give this code to your best customer: " + code + " It gives " + str(days) + " DAYS FREE."
    if t.startswith(MASTER + " CUSTOMERS"):
        us = load(UF, [])
        if "CLEAR" in t:
            save(UF, [])
            return "Customers list cleared."
        if "PAID" in t:
            us = [c for c in us if c.get("paid")]
        if "ALL" not in t:
            us = us[-20:]
        out = "YOUR CUSTOMERS: " + str(len(us)) + " Total\n"
        for c in us:
            status = "PAID" if c.get("paid") else "FREE"
            out += c.get("name", "No name") + " | " + status + " | Chats: " + str(c.get("chats", 0)) + "\n"
        return out
    return None
@app.route("/")
def home():
    p = "<!DOCTYPE html><html><head><meta charset='UTF-8'>"
    p += "<meta name='viewport' content='width=device-width,initial-scale=1'>"
    p += "<title>Julius Chat Bot</title>"
    p += "<style>*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#e8eef5}"
    p += ".header{position:fixed;top:0;left:0;right:0;background:#0f172a;color:white;display:flex;align-items:center;padding:12px 14px;gap:12px;z-index:10;box-shadow:0 4px 15px rgba(0,0,0,0.3)}"
    p += ".av{width:46px;height:46px;background:linear-gradient(135deg,#6366f1,#22d3ee);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:bold}"
    p += ".header h1{margin:0;font-size:18px}.header p{margin:2px 0 0;font-size:12px;color:#a5f3fc}.online{color:#22c55e;font-size:12px}"
    p += ".wrap{padding:78px 10px 150px 10px;max-width:600px;margin:0 auto}"
    p += ".row{display:flex;gap:8px;margin:10px 0;align-items:flex-end}"
    p += ".row.user{justify-content:flex-end}.row.ai{justify-content:flex-start}"
    p += ".mini{width:32px;height:32px;min-width:32px;background:linear-gradient(135deg,#6366f1,#22d3ee);border-radius:50%;display:flex;align-items:center;justify-content:center;color:white;font-weight:bold;font-size:14px}"
    p += ".bubble{max-width:82%;padding:12px 14px;border-radius:18px;font-size:15px;line-height:1.55;white-space:pre-wrap}"
    p += ".user .bubble{background:#6366f1;color:white;border-bottom-right-radius:4px}"
    p += ".ai .bubble{background:white;color:#111;box-shadow:0 2px 10px rgba(0,0,0,0.1);border-bottom-left-radius:4px}"
    p += ".voice{margin-top:8px;background:#eef2ff;border:none;padding:6px 12px;border-radius:20px;cursor:pointer;font-size:12px}"
    p += ".chips{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.chip{background:white;border:1px solid #ddd;padding:7px 12px;border-radius:20px;cursor:pointer;font-size:13px}"
    p += ".think{display:flex;gap:4px;align-items:center}.dot{width:8px;height:8px;background:#6366f1;border-radius:50%;animation:b 1s infinite}.dot:nth-child(2){animation-delay:0.2s}.dot:nth-child(3){animation-delay:0.4s}"
    p += "@keyframes b{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
    p += ".bottom{position:fixed;bottom:0;left:0;right:0;background:white;padding:10px;border-top:1px solid #ddd;z-index:10}"
    p += ".inrow{display:flex;gap:8px;max-width:600px;margin:0 auto}#i{flex:1;padding:13px;border-radius:25px;border:1px solid #ddd;outline:none}"
    p += ".send{background:#6366f1;color:white;border:none;padding:13px 18px;border-radius:50%;cursor:pointer;font-size:16px}"
    p += ".pay{background:white;margin:12px 0;padding:14px;border-radius:16px;box-shadow:0 2px 10px rgba(0,0,0,0.08)}"
    p += ".pay input,.pay select{width:100%;padding:11px;margin:6px 0;border-radius:10px;border:1px solid #ddd}"
    p += ".payBtn{width:100%;padding:12px;border:none;border-radius:12px;background:#6366f1;color:white;font-weight:bold;cursor:pointer}"
    p += "</style></head><body>"
    p += "<div class='header'><div class='av'>J</div><div><h1>Julius Chat Bot</h1><p>Smart Teacher - Kabale</p><span class='online'>● Online - Replies instantly</span></div></div>"
    p += "<div class='wrap'><div id='c'></div>"
    p += "<div class='chips'><button class='chip' onclick=\"quick('Teach me Maths step by step')\">Maths</button>"
    p += "<button class='chip' onclick=\"quick('Teach me Science')\">Science</button>"
    p += "<button class='chip' onclick=\"quick('Teach me Bible story')\">Bible</button>"
    p += "<button class='chip' onclick=\"quick('Agandi, nyega Rukiga')\">Rukiga</button>"
    p += "<button class='chip' onclick=\"quick('Oli otya, njigiriza Luganda')\">Luganda</button></div>"
    p += "<div class='pay'><b style='color:#6366f1'>Pay - Automatic Unlock</b><br>Send 500 to <b>0794685901</b> MTN MoMo - MUTABAZI<br>"
    p += "<select id='plan'><option value='JULIUS-500'>500 - 1 Day</option><option value='JULIUS-2500'>2500 - 7 Days</option><option value='JULIUS-5000'>5000 - 30 Days</option></select>"
    p += "<input id='tx' placeholder='MoMo Transaction ID from SMS'>"
    p += "<button class='payBtn' onclick='autoPay()'>I Have Paid - Unlock Me</button>"
    p += "<input id='v' placeholder='Voucher / Gift Code'>"
    p += "<button class='payBtn' style='background:#06b6d4' onclick='pay()'>Unlock With Code</button></div></div>"
    p += "<div class='bottom'><div class='inrow'><input id='i' placeholder='Ask Julius anything... Agandi, Hello...'>"
    p += "<button class='send' onclick='s()'>Send</button><button class='send' style='background:#06b6d4' onclick='listen()'>Mic</button></div></div>"
    p += "<script>let cid=localStorage.getItem('j')||'C1';localStorage.setItem('j',cid);"
    p += "function voiceLang(lg){if(lg=='rukiga')return 'en-UG';if(lg=='luganda')return 'lg-UG';if(lg=='swahili')return 'sw-KE';return 'en-US';}"
    p += "function speak(txt,lg){try{let u=new SpeechSynthesisUtterance(txt);u.lang=voiceLang(lg);u.rate=0.9;speechSynthesis.cancel();speechSynthesis.speak(u);}catch(e){}}"
    p += "function addMsg(t,lg,isUser){let c=document.getElementById('c');let row=document.createElement('div');row.className='row '+(isUser?'user':'ai');"
    p += "if(!isUser){let av=document.createElement('div');av.className='mini';av.textContent='J';row.appendChild(av);}"
    p += "let b=document.createElement('div');b.className='bubble';b.textContent=t;"
    p += "if(!isUser){let vb=document.createElement('button');vb.className='voice';vb.textContent='Voice';vb.onclick=function(){speak(t,lg);};b.appendChild(document.createElement('br'));b.appendChild(vb);}"
    p += "row.appendChild(b);c.appendChild(row);window.scrollTo(0,document.body.scrollHeight);}"
    p += "function quick(txt){document.getElementById('i').value=txt;s();}"
    p += "async function s(){let i=document.getElementById('i');let t=i.value.trim();if(!t)return;addMsg(t,'english',true);i.value='';"
    p += "let row=document.createElement('div');row.id='thinking';row.className='row ai';"
    p += "row.innerHTML='<div class=\"mini\">J</div><div class=\"bubble\"><div class=\"think\"><span>Julius is thinking</span><span class=\"dot\"></span><span class=\"dot\"></span><span class=\"dot\"></span></div></div>';"
    p += "document.getElementById('c').appendChild(row);window.scrollTo(0,document.body.scrollHeight);"
    p += "try{let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t,customer_id:cid})});"
    p += "let j=await r.json();let th=document.getElementById('thinking');if(th)th.remove();addMsg(j.reply||'No reply',j.lang,false);speak(j.reply,j.lang);}catch(e){let th=document.getElementById('thinking');if(th)th.remove();addMsg('Network failed. Check internet and try again.','english',false);}}"
    p += "async function pay(){let v=document.getElementById('v').value;let r=await fetch('/api/pay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:v,customer_id:cid})});let j=await r.json();alert(j.thank_you||'Wrong code');}"
    p += "async function autoPay(){let tx=document.getElementById('tx').value;let plan=document.getElementById('plan').value;if(!tx){alert('Enter MoMo Transaction ID');return;}let r=await fetch('/api/auto-pay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tx:tx,plan:plan,customer_id:cid})});let j=await r.json();alert(j.message||j.error);}"
    p += "function listen(){try{let R=new (window.SpeechRecognition||window.webkitSpeechRecognition)();R.lang='en-US';R.onresult=function(e){document.getElementById('i').value=e.results[0][0].transcript;s();};R.start();}catch(e){alert('Mic not supported');}}"
    p += "addMsg('Agandi! I am Julius Chat Bot, your Smart Teacher in Kabale. Ask me Maths, Science, Bible in Rukiga, Luganda, Swahili or English. You have 10 FREE messages.','rukiga',false);</script></body></html>"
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
    if txt.upper().startswith(MASTER):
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
# ===== JULIUS - COUNT CUSTOMERS - ADDED V2 =====
@app.route("/api/all")
def api_all():
    us = load(UF, [])
    for b in BACKUP_USERS:
        if b not in us:
            us.append(b)
    return jsonify({"total": len(us), "customers": us})
@app.route("/api/count")
def api_count():
    us = load(UF, [])
    pays = load(PF, [])
    chats = load(CF, {})
    paid = len([c for c in us if c.get("paid")])
    total_chats = sum(len(v) for v in chats.values()) if isinstance(chats, dict) else 0
    return jsonify({"total_customers": len(us), "paid_customers": paid, "free_customers": len(us)-paid, "total_payments": len(pays), "total_chats": total_chats, "customers": us})
@app.route("/api/customers")
def api_customers():
    us = load(UF, [])
    out = [{"id": c.get("id"), "name": c.get("name","No name"), "paid": c.get("paid",False), "boss": c.get("is_boss",False), "chats": c.get("chats",0)} for c in us]
    return jsonify({"total": len(out), "customers": out})
@app.route("/api/backup")
def api_backup():
    return jsonify({"users": load(UF, []), "payments": load(PF, []), "gifts": load(GF, []), "chats_count": len(load(CF, {}))})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))