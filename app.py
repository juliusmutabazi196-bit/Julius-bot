# JULIUS AI - FINAL PRODUCTION - MUTABAZI196
import os, json, requests
from flask import Flask, request, jsonify, render_template
from datetime import datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("GROQ_API_KEY", "")
MASTER_CODE = "MUTABAZI196"
VOUCHERS = {
    "MUTABAZI196": {"days": 3650, "plan": "MASTER"},
    "JULIUS-500": {"days": 1, "plan": "DAILY 500"},
    "JULIUS-2500": {"days": 7, "plan": "WEEKLY 2500"},
    "JULIUS-5000": {"days": 30, "plan": "MONTHLY 5000"},
    "FRIENDS-10000": {"days": 30, "plan": "10 FRIENDS 10000"},
}
CHATS_FILE = "/tmp/julius_chats.json"
CUSTOMERS_FILE = "/tmp/julius_customers.json"
BROADCASTS_FILE = "/tmp/julius_broadcasts.json"
def load_json(p,d):
    try:
        if os.path.exists(p):
            with open(p,encoding="utf-8") as f: return json.load(f)
    except: pass
    return d
def save_json(p,d):
    try:
        with open(p,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=2)
    except: pass
PROMPTS = {
    "rukiga": "You are Julius AI, teacher in Kabale. Reply ONLY in Runyankore-Rukiga Baibuli spelling: Oraire ota? Ndaire gye, Osiibire ota? Nsiibire gye, Agandi? Nimarungi, Webare, Mwebare, Ruhanga, Mukama, Ekigambo. NEVER use Luganda Oli otya, Gyebale, Ssente. Always greet warmly first. Explain school work step by step, maths, science, Baibuli. Full answer.",
    "luganda": "You are Julius AI, teacher in Uganda. Reply ONLY in Luganda: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda. NEVER use Rukiga. Always greet warmly first. Explain school work step by step.",
    "swahili": "You are Julius AI, teacher in East Africa. Reply ONLY in Swahili: Habari, Nzuri, Asante, Karibu, Mungu. NEVER mix. Always greet warmly first. Explain school work step by step.",
    "english": "You are Julius AI, teacher in Kabale. Reply in simple clear English. Help with school work, maths, science, Bible. Always greet warmly first. Explain step by step, full answer."
}
def detect_language(t):
    t=t.lower()
    if any(w in t for w in ["oraire","osiibire","ndaire","nsiibire","webare","mwebare","agandi","nimarungi","ruhanga","mukama","indikuringi","ndikuringi","eiziina","orikuruga","omwana","taata","maama","ekigambo","omushana","kandi","amagara","owaire","ninyine"]): return "rukiga"
    if any(w in t for w in ["oli otya","gyebale","ssebo","nyabo","ssente","katonda","bulungi","emmere","amazzi","osiibye"]): return "luganda"
    if any(w in t for w in ["habari","asante","karibu","kwaheri","mungu","nzuri","shule"]): return "swahili"
    return "english"
def clean_reply(r,lang):
    if lang=="rukiga": r=r.replace("Oli otya","Ori ota?").replace("Gyebale","Webare")
    if lang=="luganda": r=r.replace("Agandi","Oli otya").replace("Webare","Webale").replace("Ruhanga","Katonda")
    return r
def get_greeting_reply(text,lang,cid):
    t=text.lower().strip()
    customers=load_json(CUSTOMERS_FILE,[])
    me=next((c for c in customers if c["id"]==cid),None)
    name=""
    if me and me.get("name"): name=" "+me["name"]
    hour=datetime.now().hour
    if 5<=hour<12: tg={"rukiga":"Oraire ota?","luganda":"Osiibye otya?","swahili":"Habari za asubuhi?","english":"Good morning!"}
    elif 12<=hour<17: tg={"rukiga":"Osiibire ota?","luganda":"Osiibye otya?","swahili":"Habari za mchana?","english":"Good afternoon!"}
    else: tg={"rukiga":"Owaire ota?","luganda":"Osiibye otya?","swahili":"Habari za jioni?","english":"Good evening!"}
    if lang=="rukiga":
        if "oraire" in t: return f"Ndaire gye{name}! Nawe oraire ota? Nimarungi. Ninkuyamba niki leero?"
        if "osiibire" in t or "owaire" in t: return f"Nsiibire gye{name}! Nawe osiibire ota? Nimarungi."
        if "agandi" in t: return f"Agandi{name}! Nimarungi! {tg['rukiga']} Ninkushobora kukuyamba aha mirimo y'eishomero?"
        if "webare" in t or "mwebare" in t: return f"Webare kusiima{name}! Ogyende gye. Ogaruke buzima."
        if "eiziina ryangye ni" in t or "ninyine" in t:
            nn=t.replace("eiziina ryangye ni","").replace("ninyine","").strip().title()
            if me: me["name"]=nn; save_json(CUSTOMERS_FILE,customers)
            return f"Webare {nn}! Ndyakwijuka. Orare gye {nn}!"
        if "eizina" in t or "izina" in t: return "Eiziina ryangye ni Julius. Niwe oine eiziina ki? Nbwire eiziina ryawe ndyakwijuka."
        return None
    if lang=="luganda":
        if "oli otya" in t: return f"Bulungi{name}! Nawe oli otya? Nnyinza kukuyamba ki leero?"
        if "osiibye" in t: return f"Bulungi nyo{name}! Nawe osiibye otya?"
        if "gyebale" in t or "webale" in t: return f"Webale kusiima{name}! Odda bulungi."
        if "erinnya" in t: return "Erinnya lyange ni Julius. Ggwe olina erinnya ki?"
        return None
    if lang=="swahili":
        if "habari" in t: return f"Nzuri sana{name}! Nawe habari? Naweza kukusaidia nini leo?"
        if "asante" in t or "shukrani" in t: return f"Karibu sana{name}! Rudi tena."
        if "jina" in t: return "Jina langu ni Julius. Wewe unaitwa nani?"
        return None
    if lang=="english":
        if "good morning" in t: return f"Good morning{name}! How are you? How can I help with school work today?"
        if "good afternoon" in t: return f"Good afternoon{name}! How are you? What school work can I help with?"
        if "good evening" in t: return f"Good evening{name}! How are you? I am here to help."
        if "how are you" in t or "how are u" in t: return f"I am fine, thank you{name}! How are you? What can I help you with today?"
        if "hello" in t or t=="hi" or t.startswith("hi "): return f"Hello{name}! {tg['english']} I am Julius. How can I help you with school work?"
        if "thank" in t: return f"You are welcome{name}! Come back anytime."
        if "your name" in t or "who are you" in t: return "My name is Julius. What is your name? I will remember you."
        if "my name is" in t:
            nn=t.replace("my name is","").strip().title()
            if me: me["name"]=nn; save_json(CUSTOMERS_FILE,customers)
            return f"Nice to meet you {nn}! I will remember you {nn}."
        return None
    return None
def ask_groq(text,lang,cid="CUST-0000"):
    g=get_greeting_reply(text,lang,cid)
    if g: return g
    if not GROQ_KEY:
        if lang=="rukiga": return "Agandi! Ndaire gye. Ninkushobora kukuyamba aha mirimo y'eishomero. Bwira niki eky'okukora? Maths, science, nari Baibuli?"
        if lang=="luganda": return "Bulungi! Nnyinza kukuyamba ku mirimo gy'essomero. Buuza kyonna."
        if lang=="swahili": return "Nzuri! Naweza kukusaidia kazi ya shule. Uliza swali."
        return "Hello! I can help you with school work. Tell me your question and I will explain step by step."
    try:
        r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":PROMPTS[lang]},{"role":"user","content":text}],"temperature":0.7,"max_tokens":600},timeout=25)
        j=r.json()
        if "choices" in j: return clean_reply(j["choices"][0]["message"]["content"],lang)
        print("GROQ ERROR:",j)
        return "Agandi! Network problem, try again."
    except Exception as e:
        print("GROQ CRASH:",e)
        return "Agandi! Network problem, try again."
def thank_you_msg(plan,days,lang):
    if lang=="rukiga":
        if "MASTER" in plan: return "Webare Boss! MUTABAZI196 yakozire. Julius ni waawe burijo."
        if "10 FRIENDS" in plan: return f"Webare munonga! Oguze {plan} ya 10,000/=. Julius akugumiire na mikago yawe 10 ku bwire bwa {days} ebiro."
        if "DAILY" in plan: return "Webare munonga! Oguze DAILY 500/=. Julius akugumiire leero yoona."
        if "WEEKLY" in plan: return "Webare munonga! Oguze WEEKLY 2,500/=. Julius akugumiire sabiiti yoona."
        if "MONTHLY" in plan: return "Webare munonga! Oguze MONTHLY 5,000/=. Julius akugumiire omwezi gwona."
        return f"Webare munonga! Julius akugumiire ku bwire bwa {days} ebiro."
    if lang=="luganda": return f"Webale nyo! Ogudde {plan}. Julius akukoledde okumala {days} ennaku."
    if lang=="swahili": return f"Asante sana! Umenunua {plan}. Julius atakusaidia kwa siku {days}."
    if "MASTER" in plan: return "Welcome Boss! MUTABAZI196 activated."
    return f"Thank you! You bought {plan}. Julius unlocked for {days} days."
@app.route("/")
def home():
    try:
        return render_template("index.html")
    except Exception as e:
        print("TEMPLATE ERROR:",e)
        return "<h1>🤖 JULIUS AI</h1><p>Backend OK. Paste FULL index.html inside templates folder.</p><a href='/health'>Health</a>"
@app.route("/health")
def health(): return jsonify({"status":"ok"})
@app.route("/api/chat", methods=["POST"])
def api_chat():
    d=request.get_json() or {}; text=d.get("text","").strip(); cid=d.get("customer_id","CUST-0000")
    if not text: return jsonify({"error":"Empty"}),400
    lang=detect_language(text); reply=ask_groq(text,lang,cid)
    chats=load_json(CHATS_FILE,{})
    if cid not in chats: chats[cid]=[]
    chats[cid].append({"who":"user","text":text,"time":datetime.now().isoformat(),"lang":lang})
    chats[cid].append({"who":"ai","text":reply,"time":datetime.now().isoformat(),"lang":lang})
    save_json(CHATS_FILE,chats)
    customers=load_json(CUSTOMERS_FILE,[]); ex=next((c for c in customers if c["id"]==cid),None); now=datetime.now().strftime("%Y-%m-%d %H:%M")
    if not ex: customers.append({"id":cid,"firstSeen":now,"lastSeen":now,"lang":lang,"chats":1,"plan":"FREE"})
    else: ex["lastSeen"]=now; ex["lang"]=lang; ex["chats"]=ex.get("chats",0)+1
    save_json(CUSTOMERS_FILE,customers)
    return jsonify({"reply":reply,"lang":lang})
@app.route("/api/translate", methods=["POST"])
def api_translate():
    d=request.get_json() or {}; scanned=d.get("text",""); to_lang=d.get("to","rukiga")
    if not GROQ_KEY: return jsonify({"translated":"Add GROQ_API_KEY in Render Environment"}),200
    to_name={"rukiga":"Runyankore-Rukiga Baibuli spelling","luganda":"Luganda","swahili":"Swahili","english":"English"}.get(to_lang,"English")
    r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":f"Translate to {to_name}. If Rukiga use Baibuli spelling, never Luganda."},{"role":"user","content":scanned}],"temperature":0.2,"max_tokens":800},timeout=25)
    tr=r.json()["choices"][0]["message"]["content"]; tr=clean_reply(tr,to_lang)
    return jsonify({"translated":tr,"to":to_lang})
@app.route("/api/pay", methods=["POST"])
def api_pay():
    d=request.get_json() or {}; code=d.get("code","").strip().upper(); lang=d.get("lang","rukiga")
    v=VOUCHERS.get(code)
    if not v: return jsonify({"ok":False,"error":"Wrong code"}),400
    msg=thank_you_msg(v["plan"],v["days"],lang)
    return jsonify({"ok":True,"plan":v["plan"],"days":v["days"],"thank_you":msg,"is_master":code==MASTER_CODE})
@app.route("/api/admin", methods=["POST"])
def api_admin():
    d=request.get_json() or {}; code=d.get("code","")
    if code!=MASTER_CODE: return jsonify({"ok":False,"error":"Only MUTABAZI196"}),403
    action=d.get("action","")
    if action=="customers": return jsonify({"customers":load_json(CUSTOMERS_FILE,[])})
    if action=="broadcast":
        b=load_json(BROADCASTS_FILE,[]); b.append({"text":d.get("text",""),"date":datetime.now().strftime("%Y-%m-%d %H:%M"),"by":"MUTABAZI196"}); save_json(BROADCASTS_FILE,b); return jsonify({"ok":True,"broadcasts":b})
    if action=="delete_broadcast":
        b=[x for x in load_json(BROADCASTS_FILE,[]) if x.get("text")!=d.get("text","")]; save_json(BROADCASTS_FILE,b); return jsonify({"ok":True})
    if action=="get_broadcasts": return jsonify({"broadcasts":load_json(BROADCASTS_FILE,[])})
    if action=="chats":
        chats=load_json(CHATS_FILE,{}); cid=d.get("customer_id"); return jsonify({"chats":chats.get(cid,[]) if cid else chats})
    return jsonify({"ok":True,"master":"MUTABAZI196"})
if __name__=="__main__":
    port=int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0",port=port)
