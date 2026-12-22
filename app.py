import os, json, requests, random, string, re
from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime
app = Flask(__name__, static_folder='.')
K = os.environ.get("GROQ_API_KEY", "")
MASTER = "MUTABAZI196"
MASTER_CODES = ["MUTABAZI196"]
V = {"JULIUS-500": 1, "JULIUS-2500": 7, "JULIUS-5000": 30, "FRIENDS-10000": 30}
CF = "c.json"; UF = "u.json"; PF = "p.json"; GF = "g.json"; TALK_FILE = "talk.json"
MODELS = ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "llama-3.1-8b-instant"]
VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
FREE_LIMIT = 10
BACKUP_USERS = []
def load(p, d):
    try:
        if os.path.exists(p): return json.load(open(p))
    except: pass
    return d
def save(p, d):
    try: json.dump(d, open(p, "w"))
    except: pass
    if p == UF and isinstance(d, list):
        global BACKUP_USERS; BACKUP_USERS = d
def clean_text(t):
    if not t: return ""
    t = t.replace("**","").replace("___","").replace("---","").replace("###","").replace("##","")
    t = re.sub(r'^#+\s*', '', t, flags=re.MULTILINE)
    t = re.sub(r'^\s*[-*•]\s+', '', t, flags=re.MULTILINE)
    t = t.replace("*","").replace("#","")
    lines=[l.strip() for l in t.split("\n")]
    return "\n".join([l for l in lines if l!=""]).strip()
KNOWLEDGE = {
 "agriculture": "SOIL: Loam best, Clay sticky, Sandy loose. CROPS: Maize 75x30cm NPK plus Urea, Beans 50x10cm DAP, Cassava 1x1m, Bananas 3x3m mulch plus manure, Tomatoes stake plus spray blight. LIVESTOCK: Chicken Newcastle vaccine every 3 months, Goats deworm 3 months, Cattle dip ticks weekly. PESTS: Fall Armyworm neem, Banana Wilt remove and burn. FERTILIZER: Manure 1 to 2 tons per acre, NPK 50kg per acre, Urea 25kg per acre.",
 "education": "PLE UCE UACE: Maths step by step, Science What Where Why Example, English grammar, SST, Bible stories. Teach slowly, give examples from Uganda, give practice questions plus answers.",
 "business": "Business Uganda: Start small 1 product, Price equals cost plus profit, Use WhatsApp plus TikTok, Save 20 percent, Record sales. Ideas: Chapati, Chicken, Vegetables, Phone repair, Airtime.",
 "health": "Health basics: Boiled water, wash hands, mosquito net, vegetables. Malaria fever plus chills go to clinic fast. General info only, see health worker if serious.",
 "tech": "MTN star 131 hash balance, star 165 hash MoMo, Airtel star 131 hash balance, star 185 hash Airtel Money, star 100 hash bundles, star 155 hash Beerako borrow. WhatsApp slow equals clear cache.",
}
def get_knowledge(txt):
    t=txt.lower(); out=""
    if any(w in t for w in ["soil","maize","beans","cassava","banana","crop","farm","fertilizer","chicken","goat","cow","pig","fish","pest","armyworm","manure","plant"]): out+="\nAGRICULTURE: "+KNOWLEDGE["agriculture"]
    if any(w in t for w in ["maths","math","science","english","ple","uce","uace","exam","school","bible","lesson"]): out+="\nEDUCATION: "+KNOWLEDGE["education"]
    if any(w in t for w in ["business","money","sell","shop","price","profit","marketing","momo","customer"]): out+="\nBUSINESS: "+KNOWLEDGE["business"]
    if any(w in t for w in ["sick","fever","malaria","health","headache","wound"]): out+="\nHEALTH: "+KNOWLEDGE["health"]
    if any(w in t for w in ["phone","data","bundle","airtel","mtn","whatsapp","code","network"]): out+="\nTECH: "+KNOWLEDGE["tech"]
    return out
# ONLY 3 LANGUAGES - NO LUGANDA NO SWAHILI
def lang(t):
    t=t.lower()
    if any(w in t for w in ["runyankore","ankole","mbarara","ninyetegereza"]): return "runyankore"
    if any(w in t for w in ["rukiga","kabale","kusiima","nyetegereza"]): return "rukiga"
    if any(w in t for w in ["agandi","oraire","osiibire","webare","ruhanga","indikuringi","eizina"]): return "rukiga"
    return "english"
def prompt(lg):
    banned = "\nBANNED WORDS - NEVER USE LUGANDA OR SWAHILI WORDS: Okukora, amaso, ekintu, obulungi, okusaba, oli otya, gyebale, katonda, ssebo, ssente, omuntu, emirimu, habari, asante, karibu, mungu, kujifunza. If you use them answer is WRONG."
    clean_rule = "\nCLEAN WORDS ONLY: NEVER use symbols like star star, hash, dash dash dash, star, bullet. Use clean plain words only. Write like teacher talking. Simple sentences. New line for new point. No markdown. No emojis. No mixing languages."
    if lg=="runyankore":
        base="You are JULIUS teacher in Mbarara, Ankole. Reply ONLY in pure Runyankore. NEVER use Luganda, Rukiga, Swahili, English words. Use Agandi, Osiibire ota, Webare munonga, Ruhanga, Eizina ryangye ni, Ninyetegereza, Ekyo, Nkukunda. Runyankore words: Okuhigira means to learn, Eishomo means lesson, Ekitabu means book, Omwana means child, Omushaija means man, Omukazi means woman, Enju means house, Amaizi means water, Ebyokurya means food. Explain step by step in Runyankore. Give full answer."
    elif lg=="rukiga":
        base="You are JULIUS teacher in Kabale, Rukiga. Reply ONLY in pure Rukiga Baibuli spelling. NEVER use Luganda, Runyankore, Swahili, English words. Use Agandi, Osiibire ota, Webare kusiima, Ruhanga, Eizina ryangye ni, Nyetegereza, Eki, Nkukunda. Rukiga words: Okuhigira means to learn, Eishomo means lesson, Ekitabu means book, Omwana means child, Omushaija means man, Omukazi means woman, Enju means house, Amaizi means water, Ebyokurya means food. Explain step by step in Rukiga. Give full answer."
    else:
        base="You are JULIUS teacher in Kabale. Reply ONLY in English. NEVER use Rukiga, Runyankore, Luganda, Swahili words. Explain step by step. Maths Step 1 Step 2 Answer. Science What Where Why Example. Give full smart answer."
    return base+banned+clean_rule+"\nYOU KNOW: Agriculture Education Business Health Tech Uganda. Use knowledge when asked."
def brain(txt, lg, cid):
    if not K: return "Owner has not added GROQ API KEY in Render."
    hs=load(CF,{}).get(cid,[])[-8:]
    ms=[{"role":"system","content":prompt(lg)}]
    for h in hs: ms.append({"role":"user" if h["who"]=="user" else "assistant","content":h["text"]})
    know=get_knowledge(txt)
    if know: ms.append({"role":"user","content":"USE THIS KNOWLEDGE: "+know})
    ms.append({"role":"user","content":txt})
    hd={"Authorization":"Bearer "+K,"Content-Type":"application/json"}
    for model_name in MODELS:
        try:
            pl={"model":model_name,"messages":ms,"temperature":0.5,"max_tokens":800}
            r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers=hd,json=pl,timeout=40)
            j=r.json()
            if "choices" in j: return clean_text(j["choices"][0]["message"]["content"])
        except: continue
    return "Julius failed to think. Check GROQ API KEY."
def make_code(plan): return plan+"-"+"".join(random.choices(string.ascii_uppercase+string.digits,k=6))
def master_cmd(txt, cid):
    t=txt.strip().upper(); parts=txt.strip().split()
    if len(parts)>=2 and parts[0].upper()==MASTER:
        cmd=parts[1].upper()
        if cmd=="FREE" and len(parts)>=3:
            target=parts[2]; us=load(UF,[]); found=False
            for c in us:
                if target in c["id"] or c["id"] in target: c["paid"]=True; found=True
            if not found: us.append({"id":target,"paid":True,"name":"FREE by Boss"})
            save(UF,us); return f"FREE granted to {target} - Unlimited"
        if cmd=="BROADCAST":
            msg=" ".join(parts[2:]); us=load(UF,[]); return f"Broadcast ready to {len(us)} customers: {msg}"
        if cmd=="TALK" and len(parts)>=3:
            target=parts[2]; talk=load(TALK_FILE,{}); talk[target]=True; save(TALK_FILE,talk); return f"TALK AS JULIUS for {target}: Bot silent. You chat. BACK to return"
        if cmd=="BACK" and len(parts)>=3:
            target=parts[2]; talk=load(TALK_FILE,{})
            if target in talk: del talk[target]; save(TALK_FILE,talk)
            return f"Bot back for {target}."
        if cmd=="CHECK" and len(parts)>=3:
            target=parts[2]; us=load(UF,[])
            for c in us:
                if target in c["id"]: return f"{c.get('name','No name')} Paid {c.get('paid')}"
            return "No customer found"
    if t==MASTER+" BOSS" or t==MASTER+" ME":
        us=load(UF,[]); found=False
        for c in us:
            if c["id"]==cid: c["paid"]=True; c["is_boss"]=True; found=True
        if not found: us.append({"id":cid,"paid":True,"is_boss":True,"name":"BOSS MUTABAZI"})
        save(UF,us); return "Webare Boss. FREE forever."
    if t.startswith(MASTER+" GIFT"):
        parts=t.split(); days=30
        if len(parts)>=3:
            try: days=int(parts[2])
            except: days=30
        code="GIFT-"+"".join(random.choices(string.ascii_uppercase+string.digits,k=6))
        gifts=load(GF,[]); gifts.append({"code":code,"days":days,"used":False,"by":""}); save(GF,gifts); return "Gift Created: "+code+" gives "+str(days)+" DAYS FREE."
    if t.startswith(MASTER+" CUSTOMERS"):
        us=load(UF,[])
        if "CLEAR" in t: save(UF,[]); return "Customers cleared."
        out="YOUR CUSTOMERS: "+str(len(us))+"\n"
        for c in us[-20:]: out+=c.get("name","No name")+" | "+("PAID" if c.get("paid") else "FREE")+"\n"
        return out
    if t==MASTER: return "MASTER MENU: FREE, BROADCAST, TALK, BACK, BOSS, GIFT, CUSTOMERS"
    return None
@app.route("/")
def home(): return send_from_directory('.', 'index.html')
@app.route("/health")
def health(): return jsonify({"status":"ok"})
@app.route("/api/chat", methods=["POST"])
def chat():
    d=request.get_json() or {}; txt=d.get("text","").strip(); cid=d.get("customer_id","C1")
    if not txt: return jsonify({"error":"Empty"}),400
    if txt.upper().startswith(MASTER):
        res=master_cmd(txt,cid)
        if res: return jsonify({"reply":clean_text(res),"lang":"english"})
    talk=load(TALK_FILE,{})
    if cid in talk: return jsonify({"reply":"Bot is silent - Julius is chatting directly with you. Wait for Julius.","lang":"english"})
    lg=lang(txt); ch=load(CF,{}); user_count=sum(1 for m in ch.get(cid,[]) if m["who"]=="user")
    us=load(UF,[]); paid=any(c["id"]==cid and c.get("paid") for c in us)
    if user_count>=FREE_LIMIT and not paid:
        if lg=="runyankore": msg="Webare munonga. Okozeze obusente bwawe 10. Send 500 to 0794685901 MTN MoMo MUTABAZI, copy Transaction ID and unlock."
        elif lg=="rukiga": msg="Webare kusiima. Okozeze obusente bwawe 10. Send 500 to 0794685901 MTN MoMo MUTABAZI, copy Transaction ID and unlock."
        else: msg="Thank you. Your 10 FREE messages finished. Send 500 to 0794685901 MTN MoMo MUTABAZI, copy Transaction ID and unlock."
        return jsonify({"reply":msg,"lang":lg,"need_pay":True})
    rp=brain(txt,lg,cid)
    if cid not in ch: ch[cid]=[]
    ch[cid].append({"who":"user","text":txt,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    ch[cid].append({"who":"ai","text":rp,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
    save(CF,ch)
    left=FREE_LIMIT-(user_count+1)
    if left>=0 and not paid:
        if lg=="runyankore": rp+="\n\nObusente obusigaire: "+str(left)
        elif lg=="rukiga": rp+="\n\nObusente obusigaire: "+str(left)
        else: rp+="\n\nFree left: "+str(left)
    return jsonify({"reply":rp,"lang":lg})
@app.route("/api/history", methods=["GET","POST"])
def history():
    d=request.get_json(silent=True) or {}; cid=d.get("customer_id",request.args.get("customer_id","C1"))
    ch=load(CF,{}); return jsonify({"customer_id":cid,"messages":ch.get(cid,[]),"total":len(ch.get(cid,[]))})
@app.route("/api/scan-image", methods=["POST"])
def scan_image():
    d=request.get_json() or {}; photo=d.get("photo",""); to_lang=d.get("to","rukiga"); mode=d.get("mode","answer"); cid=d.get("customer_id","C1")
    if not photo or not photo.startswith("data:image"): return jsonify({"error":"No photo. Take clear photo again."}),400
    if not K: return jsonify({"error":"Add GROQ API KEY in Render"}),400
    if to_lang=="runyankore": lang_rule="Reply ONLY in pure Runyankore. NEVER use Luganda, Rukiga, Swahili, English. BANNED Luganda words: Okukora, amaso, ekintu, obulungi, okusaba, oli otya, gyebale, katonda. NO MIXING. Clean words, no symbols."
    elif to_lang=="rukiga": lang_rule="Reply ONLY in pure Rukiga. NEVER use Luganda, Runyankore, Swahili, English. BANNED Luganda words: Okukora, amaso, ekintu, obulungi, okusaba, oli otya, gyebale, katonda. NO MIXING. Clean words, no symbols."
    else: lang_rule="Reply ONLY in English. NEVER use Rukiga, Runyankore, Luganda, Swahili. NO MIXING. Clean words, no symbols."; to_lang="english"
    if mode=="translate": task="Read ALL text in this photo exactly, then translate it to target language. First show ORIGINAL TEXT, then TRANSLATION."
    else: task="Look at this photo carefully like a teacher. 1 What do you see Describe it. 2 Answer any question in photo, if homework solve step by step. 3 If document explain what it means. 4 Give 2 tips."
    try:
        hd={"Authorization":"Bearer "+K,"Content-Type":"application/json"}
        payload={"model":VISION_MODEL,"messages":[{"role":"system","content":"You are JULIUS teacher in Kabale. You can SEE photos. "+lang_rule},{"role":"user","content":[{"type":"text","text":task+" Target language: "+to_lang+". "+lang_rule},{"type":"image_url","image_url":{"url":photo}}]}],"temperature":0.2,"max_tokens":800}
        r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers=hd,json=payload,timeout=40); j=r.json()
        if "choices" in j:
            result=clean_text(j["choices"][0]["message"]["content"])
            ch=load(CF,{})
            if cid not in ch: ch[cid]=[]
            ch[cid].append({"who":"user","text":"[PHOTO SCAN] "+mode+" in "+to_lang,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            ch[cid].append({"who":"ai","text":result,"time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")}); save(CF,ch)
            return jsonify({"ok":True,"result":result,"lang":to_lang,"mode":mode})
        return jsonify({"error":"Vision failed"}),400
    except Exception as e: return jsonify({"error":"Vision error: "+str(e)}),400
@app.route("/api/auto-pay", methods=["POST"])
def auto_pay():
    d=request.get_json() or {}; tx=d.get("tx","").strip(); plan=d.get("plan","JULIUS-500").strip().upper(); cid=d.get("customer_id","C1")
    if not tx or len(tx)<5: return jsonify({"error":"Enter valid MoMo Transaction ID"}),400
    pays=load(PF,[])
    for p in pays:
        if p["tx"]==tx: return jsonify({"error":"This Transaction ID already used."}),400
    new_code=make_code(plan); pays.append({"tx":tx,"code":new_code,"plan":plan,"cid":cid,"time":datetime.now().strftime("%Y-%m-%d %H:%M")}); save(PF,pays)
    us=load(UF,[]); found=False
    for c in us:
        if c["id"]==cid: c["paid"]=True; found=True
    if not found: us.append({"id":cid,"paid":True,"name":""})
    save(UF,us); return jsonify({"ok":True,"code":new_code,"message":"Webare Payment received. Voucher "+new_code+" You are unlocked now."})
@app.route("/api/translate", methods=["POST"])
def translate():
    d=request.get_json() or {}; txt=d.get("text",""); to=d.get("to","rukiga")
    if not K: return jsonify({"translated":"Add GROQ API KEY"}),200
    hd={"Authorization":"Bearer "+K,"Content-Type":"application/json"}
    for model_name in MODELS:
        try:
            pl={"model":model_name,"messages":[{"role":"system","content":"Translate ONLY to "+to+" Never mix languages. Clean words only, no symbols. Banned Luganda Swahili words."},{"role":"user","content":txt}],"temperature":0.2,"max_tokens":500}
            r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers=hd,json=pl,timeout=25); j=r.json()
            if "choices" in j: return jsonify({"translated":clean_text(j["choices"][0]["message"]["content"]),"to":to})
        except: continue
    return jsonify({"translated":"Translate failed"}),200
@app.route("/api/pay", methods=["POST"])
def pay():
    d=request.get_json() or {}; code=d.get("code","").strip().upper(); cid=d.get("customer_id",d.get("id","C1"))
    if code in MASTER_CODES:
        us=load(UF,[]); found=False
        for c in us:
            if c["id"]==cid: c["paid"]=True; c["is_boss"]=True; found=True
        if not found: us.append({"id":cid,"paid":True,"is_boss":True,"name":"BOSS"})
        save(UF,us); return jsonify({"ok":True,"days":3650,"plan":"MASTER","thank_you":"Webare Boss Master Unlocked Forever"})
    if code.startswith("GIFT-"):
        gifts=load(GF,[])
        for g in gifts:
            if g["code"]==code and not g["used"]:
                g["used"]=True; g["by"]=cid; save(GF,gifts)
                us=load(UF,[]); found=False
                for c in us:
                    if c["id"]==cid: c["paid"]=True; found=True
                if not found: us.append({"id":cid,"paid":True,"name":"GIFT CUSTOMER"})
                save(UF,us); return jsonify({"ok":True,"days":g["days"],"plan":f"GIFT {g['days']} DAYS","thank_you":f"Webare Gift Accepted. {g['days']} DAYS FREE."})
        return jsonify({"ok":False}),400
    if code in V:
        us=load(UF,[]); found=False
        for c in us:
            if c["id"]==cid: c["paid"]=True; found=True
        if not found: us.append({"id":cid,"paid":True,"name":""})
        save(UF,us); return jsonify({"ok":True,"days":V[code],"plan":code,"thank_you":f"Webare Oguze {code} You are unlocked"})
    pays=load(PF,[])
    for p in pays:
        if p["code"]==code:
            us=load(UF,[]); found=False
            for c in us:
                if c["id"]==cid: c["paid"]=True; found=True
            if not found: us.append({"id":cid,"paid":True,"name":""})
            save(UF,us); return jsonify({"ok":True,"days":1,"plan":"VOUCHER","thank_you":"Webare Auto Voucher Accepted You are unlocked"})
    return jsonify({"ok":False}),400
@app.route("/api/admin", methods=["POST"])
def admin():
    d=request.get_json() or {}
    if d.get("code","") not in MASTER_CODES: return jsonify({"ok":False}),403
    action=d.get("action","")
    if action=="broadcast": return jsonify({"ok":True,"message":"Broadcast saved"})
    if action=="customers": return jsonify({"ok":True,"customers":load(UF,[]),"total":len(load(UF,[]))})
    if action=="get_broadcasts": return jsonify({"ok":True,"broadcasts":[]})
    if action=="delete_broadcast": return jsonify({"ok":True})
    return jsonify({"ok":True,"customers":load(UF,[]),"payments":load(PF,[]),"gifts":load(GF,[]),"broadcasts":[]})
@app.route("/api/knowledge")
def api_knowledge(): return jsonify(KNOWLEDGE)
@app.route("/api/count")
def api_count():
    us=load(UF,[]); pays=load(PF,[]); chats=load(CF,{})
    paid=len([c for c in us if c.get("paid")]); total=sum(len(v) for v in chats.values()) if isinstance(chats,dict) else 0
    return jsonify({"total_customers":len(us),"paid_customers":paid,"free_customers":len(us)-paid,"total_payments":len(pays),"total_chats":total})
@app.route("/api/all")
def api_all(): return jsonify({"total":len(load(UF,[])),"customers":load(UF,[]),"knowledge":KNOWLEDGE})
if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))