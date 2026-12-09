from flask import Flask, request, jsonify, render_template
import os, json, requests
from datetime import datetime
app = Flask(__name__)
GROQ_KEY = os.environ.get("GROQ_API_KEY", "PASTE_YOUR_NEW_GROQ_KEY_HERE")
MASTER_CODE = "MUTABAZI196"
VOUCHERS = {
    "MUTABAZI196": {"days": 3650, "plan": "MASTER 👑 MUTABAZI196"},
    "JULIUS-500": {"days": 1, "plan": "DAILY 500"},
    "JULIUS-2500": {"days": 7, "plan": "WEEKLY 2500"},
    "JULIUS-5000": {"days": 30, "plan": "MONTHLY 5000"},
    "FRIENDS-10000": {"days": 30, "plan": "10 FRIENDS 10000"},
    "KABALE-2026": {"days": 7, "plan": "WEEKLY"},
}
CHATS_FILE = "julius_chats.json"
CUSTOMERS_FILE = "julius_customers.json"
BROADCASTS_FILE = "julius_broadcasts.json"
def load_json(p,d):
    try:
        if os.path.exists(p):
            with open(p,encoding="utf-8") as f: return json.load(f)
    except: pass
    return d
def save_json(p,d):
    with open(p,"w",encoding="utf-8") as f: json.dump(d,f,ensure_ascii=False,indent=2)
PROMPTS = {
    "rukiga": "You are Julius AI. Reply ONLY in Runyankore-Rukiga, Baibuli spelling: Oraire ota? Ndaire gye, Osiibire ota? Nsiibire gye, Agandi? Nimarungi, Webare, Mwebare, Ruhanga, Mukama, Ekigambo. NEVER use Luganda Oli otya, Gyebale, Ssente. Reply short max 2 sentences.",
    "luganda": "You are Julius AI. Reply ONLY in Luganda: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda. NEVER use Rukiga Agandi, Webare, Ruhanga. Reply short max 2 sentences.",
    "swahili": "You are Julius AI. Reply ONLY in Swahili: Habari, Nzuri, Asante, Karibu, Mungu, Mama, Baba. NEVER mix. Reply short max 2 sentences.",
    "english": "You are Julius AI Robot in Kabale. Reply in simple English, short max 2 sentences, no markdown."
}
def detect_language(t):
    t=t.lower()
    if any(w in t for w in ["oraire","osiibire","webare","agandi","nimarungi","ruhanga"]): return "rukiga"
    if any(w in t for w in ["oli otya","gyebale","ssebo","ssente","katonda"]): return "luganda"
    if any(w in t for w in ["habari","asante","karibu","kwaheri","mungu"]): return "swahili"
    return "english"
def clean_reply(r,lang):
    if lang=="rukiga": r=r.replace("Oli otya","Ori ota?").replace("Gyebale","Webare").replace("Ssebo","Sebo")
    if lang=="luganda": r=r.replace("Agandi","Oli otya").replace("Webare","Webale").replace("Ruhanga","Katonda")
    return r
def ask_groq(text,lang):
    if GROQ_KEY and "PASTE" not in GROQ_KEY:
        try:
            r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":PROMPTS[lang]},{"role":"user","content":f"User in {lang}: {text}. Reply ONLY in {lang}."}],"temperature":0.3,"max_tokens":250},timeout=20)
            j=r.json()
            if "choices" in j: return clean_reply(j["choices"][0]["message"]["content"],lang)
        except Exception as e: print(e)
    t=text.lower()
    if lang=="rukiga":
        if "oraire" in t: return "Ndaire gye, nawe oraire ota?"
        if "osiibire" in t: return "Nsiibire gye, nawe osiibire ota?"
        if "agandi" in t: return "Nimarungi! Ori ota?"
        if "webare" in t: return "Webare kusiima!"
        return "Agandi! Naahuriire."
    if lang=="luganda":
        if "oli otya" in t: return "Bulungi, nawe oli otya?"
        return "Gyebale ko! Mpuliire."
    if lang=="swahili":
        if "habari" in t: return "Nzuri sana! Nawe habari?"
        return "Asante! Nimekusikia."
    return "Hello! I heard you."
def thank_you_msg(plan,days,lang):
    if lang=="rukiga":
        if "MASTER" in plan: return "Webare Boss! 👑 MUTABAZI196 yakozire. Julius ni waawe burijo."
        if "10 FRIENDS" in plan: return f"Webare munonga! 🙏 Oguze {plan} ya 10,000/=. Julius akugumiire na mikago yawe 10 ku bwire bwa {days} ebiro."
        if "DAILY" in plan: return "Webare munonga! 🙏 Oguze DAILY 500/=. Julius akugumiire leero yoona."
        if "WEEKLY" in plan: return "Webare munonga! 🙏 Oguze WEEKLY 2,500/=. Julius akugumiire sabiiti yoona."
        if "MONTHLY" in plan: return "Webare munonga! 🙏 Oguze MONTHLY 5,000/=. Julius akugumiire omwezi gwona."
        return f"Webare munonga! Julius akugumiire ku bwire bwa {days} ebiro."
    if lang=="luganda": return f"Webale nyo! 🙏 Ogudde {plan}. Julius akukoledde okumala {days} ennaku."
    if lang=="swahili": return f"Asante sana! 🙏 Umenunua {plan}. Julius atakusaidia kwa siku {days}."
    if "MASTER" in plan: return "Welcome Boss! 👑 MUTABAZI196 activated. Julius is fully yours."
    return f"Thank you! 🙏 You bought {plan}. Julius unlocked for {days} days."
@app.route("/")
def home(): return render_template("index.html")
@app.route("/api/chat", methods=["POST"])
def api_chat():
    d=request.get_json() or {}; text=d.get("text","").strip(); cid=d.get("customer_id","CUST-0000")
    if not text: return jsonify({"error":"Empty"}),400
    lang=detect_language(text); reply=ask_groq(text,lang)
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
    to_name={"rukiga":"Runyankore-Rukiga Baibuli spelling","luganda":"Luganda","swahili":"Swahili","english":"English"}.get(to_lang,"English")
    try:
        r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":f"Translate to {to_name}. If Rukiga use Baibuli spelling, never Luganda. If Luganda only Luganda. If Swahili only Swahili. Keep meaning exact."},{"role":"user","content":scanned}],"temperature":0.2,"max_tokens":800},timeout=25)
        tr=r.json()["choices"][0]["message"]["content"]; tr=clean_reply(tr,to_lang)
        return jsonify({"translated":tr,"to":to_lang})
    except Exception as e: return jsonify({"error":str(e)}),500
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
    print("=== JULIUS AI V6 - MUTABAZI196 ===")
    print("Open: http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
