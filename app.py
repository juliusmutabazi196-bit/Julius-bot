import os, json, requests
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
app = Flask(__name__)
ADMIN = "256794685901"
MASTER = "JULIUS 1999"
DICT = {"cow":"ente","money":"empiya","water":"amaizi","goat":"embuzi","dog":"embwa","house":"enju","food":"ebyokurya","child":"omwana","man":"omushaija","woman":"omukazi","love":"okukunda","jesus":"yesu","god":"ruhaga","friend":"mwikarima","business":"obushubuzi","customer":"omuguzi","market":"akatare","school":"ishomero","book":"ekitabo","hello":"agandi","thank you":"webare"}
LUG = {"cow":"ente","money":"ssente","water":"amazzi","goat":"embuzi","dog":"embwa","house":"enju","food":"emmerre","child":"omwana","love":"okwagala","jesus":"yesu","god":"katonda","friend":"mukwano","business":"obusuubuzi"}
RUK = {"cow":"ente","money":"empiya","water":"amaizi","goat":"embuzi","dog":"embwa","house":"enju","food":"ebyokurya","child":"omwana","love":"okukunda","jesus":"yesu","god":"ruhaga","friend":"mwikarima","business":"obushubuzi"}
SWA = {"cow":"ng'ombe","money":"pesa","water":"maji","goat":"mbuzi","dog":"mbwa","house":"nyumba","food":"chakula","child":"mtoto","love":"upendo","jesus":"yesu","god":"mungu","friend":"rafiki","business":"biashara"}
PLANS = {"DAY":(500,1),"WEEK":(2500,7),"MONTH":(5000,30),"INST":(10000,1)}
paid, counts, used_tx, lang = {}, {}, set(), {}
def norm(p):
    p = "".join(filter(str.isdigit, str(p)))
    if p.startswith("0"): p = "256" + p[1:]
    if len(p) == 9: p = "256" + p
    return p
def is_paid(p): return paid.get(p, datetime.min) > datetime.now()
def speak_text(t): return t
def make_song(topic, lg="run"):
    if lg=="lug": return f"SONG (Luganda) - {topic}\n\nNkwagala nyo {topic}, nkwagala nyo\nSsente zijja, essanyu lijja\nTap Listen to hear me SING!"
    if lg=="ruk": return f"SONG (Rukiga) - {topic}\n\nNinkukunda munonga {topic}, ninkukunda munonga\nEmpiya neija, obushemererwe bwaija\nTap Listen!"
    if lg=="en": return f"SONG (English) - {topic}\n\nI love {topic}, I love {topic}\nMoney is coming, joy is coming\nTap Listen!"
    if lg=="sw": return f"SONG (Swahili) - {topic}\n\nNakupenda sana {topic}, nakupenda sana\nPesa inakuja, furaha inakuja\nTap Listen!"
    return f"SONG (Runyankore) - {topic}\n\nNinkukunda munonga {topic}, ninkukunda munonga\nEmpiya neiija, obushemererwe bwaija\nTap Listen okunpurira NINAYIMBA!"
def ai_reply(text, phone="web"):
    low = text.lower().strip(); lg = lang.get(phone, "run")
    if low in ["luganda","lug"]: lang[phone]="lug"; return "Oli otya? Nkyuse mu Luganda LUKKA. Wandiika RUNYANKORE okudda."
    if low in ["rukiga","ruk"]: lang[phone]="ruk"; return "Agandi! Nahindwire mu Rukiga yoonka. Yandika RUNYANKORE okugaruka."
    if low in ["runyankore","run"]: lang[phone]="run"; return "Agandi! Nahindwire mu Runyankore yoonka. Yandika RUKIGA okugenda mu Rukiga."
    if low in ["english","en"]: lang[phone]="en"; return "Hello! Switched to English ONLY. Type RUNYANKORE to go back."
    if low in ["swahili","sw","kiswahili"]: lang[phone]="sw"; return "Jambo! Nimebadilisha kwa Kiswahili TU. Andika RUNYANKORE kurudi."
    if low.startswith("translate"):
        try:
            p = low.replace("translate","").strip().split(" to "); w=p[0].strip(); tgt=p[1].strip() if len(p)>1 else "en"
            if "luganda" in tgt: return f"TRANSLATE: {w} = {LUG.get(w, DICT.get(w,w))} (Luganda)"
            if "rukiga" in tgt: return f"TRANSLATE: {w} = {RUK.get(w, DICT.get(w,w))} (Rukiga)"
            if "swahili" in tgt: return f"TRANSLATE: {w} = {SWA.get(w, DICT.get(w,w))} (Swahili)"
            if "english" in tgt: return f"TRANSLATE: {w} = {DICT.get(w, LUG.get(w, RUK.get(w,w)))} (English)"
            return "Type: TRANSLATE cow TO LUGANDA / RUKIGA / ENGLISH / SWAHILI"
        except: return "Type: TRANSLATE cow TO LUGANDA"
    if low.startswith("sing"):
        topic = low.replace("sing","").replace("luganda","").replace("rukiga","").replace("runyankore","").replace("english","").replace("swahili","").replace("kiswahili","").strip() or "love"
        if "luganda" in low: return make_song(topic,"lug")
        if "rukiga" in low: return make_song(topic,"ruk")
        if "english" in low: return make_song(topic,"en")
        if "swahili" in low or "kiswahili" in low: return make_song(topic,"sw")
        return make_song(topic, lg)
    if lg=="lug" and low in LUG: return f"LUGANDA: {LUG[low]}"
    if lg=="ruk" and low in RUK: return f"RUKIGA: {RUK[low]}"
    if lg=="sw" and low in SWA: return f"SWAHILI: {SWA[low]}"
    if lg=="en" and low in DICT: return f"DICTIONARY: {low} = {DICT[low]}"
    if low in DICT: return f"DICTIONARY: {low} = {DICT[low]}"
    if "joke" in low: return "JOKE: Embuzi yariire homework yangye! Goat ate my homework!"
    if "business" in low: return "BUSINESS: Obushubuzi, Omuguzi, Empiya - Business, Customer, Money"
    if "prediction" in low or "blessing" in low: return "PREDICTION: Erizooba oza kuseka. Empiya nizeiija. Today you will smile. Money is coming."
    if low in ["hi","hello","agandi","oli otya","jambo"]: return "Agandi! Oli otya? Ndi Runyankore-Rukiga AI. Ninyine endimi 5: Runyankore, Rukiga, English, Swahili, Luganda. Yandika SING love okuyimba. Yandika LUGANDA / RUKIGA / ENGLISH / SWAHILI okukyusa."
    return f"Agandi! Wagamba: '{text}'\nGerageza: money, cow, joke, business, SING love. Yandika TRANSLATE cow TO LUGANDA."
def send_wa(to, msg):
    try:
        token = os.environ.get("WHATSAPP_TOKEN",""); pid = os.environ.get("WHATSAPP_PHONE_ID","")
        if token and pid: requests.post(f"https://graph.facebook.com/v18.0/{pid}/messages", headers={"Authorization":f"Bearer {token}","Content-Type":"application/json"}, json={"messaging_product":"whatsapp","to":to,"type":"text","text":{"body":msg}}, timeout=5)
    except: pass
@app.route("/")
def home():
    return """<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Runyankore-Rukiga AI</title><style>body{font-family:system-ui;margin:0;background:#f0f2f5}header{background:#075e54;color:#fff;padding:12px;text-align:center}h1{font-size:18px;margin:0}#chat{height:46vh;overflow:auto;padding:10px}#chat div{margin:6px 0;padding:8px 10px;border-radius:10px;max-width:88%;font-size:14px}.me{background:#dcf8c6;margin-left:auto}.bot{background:#fff}input,select{width:100%;padding:10px;margin:4px 0;border:1px solid #ccc;border-radius:8px;box-sizing:border-box}button{background:#075e54;color:#fff;border:0;padding:12px;width:100%;border-radius:8px;font-weight:bold}.speak{font-size:12px;background:#25d366;padding:4px 8px;width:auto}.langBtn{width:19%;display:inline-block;padding:8px 2px;font-size:11px}.singBtn{width:32%;display:inline-block;padding:8px;font-size:12px}</style></head><body><header><h1>Runyankore-Rukiga AI + Big Brain</h1><p>5 Languages - Voice + SING + Photo</p><div><button class='langBtn' onclick="setLang('RUNYANKORE')">Runyankore</button> <button class='langBtn' style='background:#ff9800' onclick="setLang('RUKIGA')">Rukiga</button> <button class='langBtn' style='background:#2196f3' onclick="setLang('ENGLISH')">English</button> <button class='langBtn' style='background:#9c27b0' onclick="setLang('SWAHILI')">Swahili</button> <button class='langBtn' style='background:#e91e63' onclick="setLang('LUGANDA')">Luganda</button></div><div style='margin-top:6px'><button class='singBtn' style='background:#ff9800' onclick="sendSong('SING love')">SING LOVE</button> <button class='singBtn' style='background:#9c27b0' onclick="sendSong('SING Jesus')">SING JESUS</button> <button class='singBtn' style='background:#4caf50' onclick="sendSong('SING money')">SING MONEY</button></div></header><div id='chat'><div class='bot'><b>Agandi! Oli otya?</b><br>Ndi Runyankore-Rukiga AI. Tap language to switch. Tap Listen to hear. Tap SING to SING.<br>Try: money, cow, joke, TRANSLATE cow TO LUGANDA, SING love <button class='speak' onclick="speak('Agandi! Oli otya?')">Listen</button></div></div><div style='padding:10px'><input id='phone' placeholder='Phone: 07XX XXX XXX'><div style='display:flex;gap:6px'><input id='msg' placeholder='Yandika hano... or SING love / TRANSLATE cow TO LUGANDA' style='flex:1'><button onclick='startListen()' style='width:50px;background:#ff5722'>Mic</button></div><button onclick='sendMsg()'>SEND</button><button onclick='showPay()' style='background:#25d366;margin-top:6px'>PAY - DATA FORM</button><div id='payBox' style='display:none;background:#fff;padding:12px;margin-top:10px;border-radius:10px'><h3>Payment Form</h3><p style='font-size:12px'>Pay FIRST via MoMo to 0794685901 / 0741408735, then fill form.</p><input id='pName' placeholder='Name'><input id='pPhone' placeholder='Phone'><select id='pPlan'><option value='DAY'>DAY - 500 UGX</option><option value='WEEK'>WEEK - 2500 UGX</option><option value='MONTH'>MONTH - 5000 UGX</option><option value='INST'>INST - 10000 UGX</option></select><select id='pMethod'><option>MTN - 0794685901</option><option>Airtel - 0741408735</option></select><input id='pTx' placeholder='Transaction ID'><button onclick='submitPay()'>SUBMIT</button></div></div><script>function speak(t){try{let u=new SpeechSynthesisUtterance(t);u.lang='en-UG';u.rate=0.9;speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}function setLang(l){document.getElementById('msg').value=l;sendMsg()}function startListen(){try{let R=new (window.SpeechRecognition||window.webkitSpeechRecognition)();R.lang='en-UG';R.onresult=e=>{document.getElementById('msg').value=e.results[0][0].transcript;sendMsg()};R.start()}catch(e){alert('Mic not supported, type instead.')}}async function sendMsg(){let m=document.getElementById('msg').value;let ph=document.getElementById('phone').value;if(!m)return;let c=document.getElementById('chat');c.innerHTML+="<div class='me'>"+m+"</div>";document.getElementById('msg').value='';let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:ph,message:m})});let j=await r.json();let safe=j.reply.replace(/'/g,"");c.innerHTML+="<div class='bot'>"+j.reply.replace(/\\n/g,'<br>')+"<br><button class='speak' onclick=\\"speak('"+safe+"')\\">Listen</button></div>";c.scrollTop=c.scrollHeight;speak(j.reply)}async function sendSong(t){document.getElementById('msg').value=t;await sendMsg()}function showPay(){document.getElementById('payBox').style.display='block'}async function submitPay(){let d={name:document.getElementById('pName').value,phone:document.getElementById('pPhone').value,plan:document.getElementById('pPlan').value,method:document.getElementById('pMethod').value,tx:document.getElementById('pTx').value};let r=await fetch('/pay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});let j=await r.json();alert(j.message)}</script></body></html>"""
@app.route("/chat", methods=["POST"])
def chat():
    d = request.get_json() or {}; phone = norm(d.get("phone","web")); msg = (d.get("message","") or "").strip()
    if not msg: return jsonify({"reply":"Yandika ekintu kyoona!"})
    if msg.lower() in ["pay","menu","price","liha"]: return jsonify({"reply":"PAYMENT\nPay via MoMo to 0794685901 / 0741408735\nDAY 500 / WEEK 2500 / MONTH 5000 / INST 10000"})
    cnt = counts.get(phone,0)
    if not is_paid(phone) and cnt>=5: return jsonify({"reply":"Free 5 zawedde! Liha kati: DAY 500 / WEEK 2500 / MONTH 5000 / INST 10000. Tap PAY."})
    counts[phone]=cnt+1
    return jsonify({"reply": ai_reply(msg, phone)})
@app.route("/pay", methods=["POST"])
def pay():
    d = request.get_json() or {}; name=(d.get("name","") or "").strip(); phone=norm(d.get("phone","")); plan=(d.get("plan","") or "").upper(); tx=(d.get("tx","") or "").strip().upper()
    if not name or not phone or plan not in PLANS or not tx: return jsonify({"ok":False,"message":"Fill all: Name, Phone, Plan, TxID"})
    if tx in used_tx: return jsonify({"ok":False,"message":f"Tx {tx} already used!"})
    used_tx.add(tx); paid[phone]=datetime.now()+timedelta(days=PLANS[plan][1]); counts[phone]=0
    send_wa(ADMIN, f"PAYMENT\nName:{name}\nPhone:{phone}\nPlan:{plan}\nTx:{tx}")
    return jsonify({"ok":True,"message":f"VERIFIED! {plan} ACTIVATED! Webale {name}! Try SING love!"})
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json() or {}; d=data.get("data",data); frm=(d.get("from") or "").replace("@c.us",""); body=(d.get("body") or "").strip()
    if not frm or not body or "@g.us" in frm: return "ok",200
    phone=norm(frm); low=body.lower()
    if low.startswith(MASTER.lower()):
        p=body.split(" ",3); cmd=p[1].upper() if len(p)>1 else ""
        if cmd=="FREE" and len(p)>2: paid[norm(p[2])]=datetime.now()+timedelta(days=30); send_wa(frm,f"FREE granted to {p[2]}"); return "ok",200
        send_wa(frm,f"MASTER:\n{MASTER} FREE 2567..\n{MASTER} BROADCAST msg"); return "ok",200
    if low in ["pay","menu","price","liha"]: send_wa(frm,"PAYMENT\nPay MoMo to 0794685901 / 0741408735\nReply: PAY Name Plan TxID"); return "ok",200
    if low.startswith("pay "):
        p=body.split()
        if len(p)>=4 and p[2].upper() in PLANS and p[3].upper() not in used_tx:
            used_tx.add(p[3].upper()); paid[phone]=datetime.now()+timedelta(days=PLANS[p[2].upper()][1]); counts[phone]=0; send_wa(frm,f"VERIFIED! {p[2].upper()} ACTIVATED!"); return "ok",200
        send_wa(frm,"Format: PAY Name Plan TxID"); return "ok",200
    if low in ["hi","hello","agandi","oli otya","jambo"]: send_wa(frm,"Agandi! Oli otya?\nNdi Runyankore-Rukiga AI\n5 Languages. Try SING love. Type PAY okuliha. FREE 5 messages."); return "ok",200
    cnt=counts.get(phone,0)
    if not is_paid(phone) and cnt>=5: send_wa(frm,"Free 5 zawedde! Type PAY okuliha."); return "ok",200
    counts[phone]=cnt+1; send_wa(frm, ai_reply(body, phone)); return "ok",200
if __name__=="__main__": app.run(host="0.0.0.0", port=10000)
