# JULIUS AI - FINAL PRODUCTION - By MUTABAZI196
import os, json, requests
from flask import Flask, request, jsonify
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
    "rukiga": "You are Julius AI, teacher in Kabale. Reply ONLY in Runyankore-Rukiga Baibuli spelling: Oraire ota? Ndaire gye, Osiibire ota? Nsiibire gye, Agandi? Nimarungi, Webare, Mwebare, Ruhanga, Mukama, Ekigambo. NEVER use Luganda Oli otya, Gyebale, Ssente. Explain school work step by step, maths, science, Baibuli. Be warm, helpful, full answer.",
    "luganda": "You are Julius AI, teacher in Uganda. Reply ONLY in Luganda: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda. NEVER use Rukiga. Explain school work step by step.",
    "swahili": "You are Julius AI, teacher in East Africa. Reply ONLY in Swahili: Habari, Nzuri, Asante, Karibu, Mungu. NEVER mix. Explain school work step by step.",
    "english": "You are Julius AI, teacher in Kabale. Reply in simple clear English. Help with school work, maths, science, Bible. Explain step by step."
}

def detect_language(t):
    t = t.lower()
    if any(w in t for w in ["oraire","osiibire","ndaire","nsiibire","webare","mwebare","agandi","nimarungi","ruhanga","mukama","indikuringi","ndikuringi","eiziina","orikuruga","omwana","taata","maama","ekigambo","omushana","kandi","amagara"]): return "rukiga"
    if any(w in t for w in ["oli otya","gyebale","ssebo","nyabo","ssente","katonda","bulungi","emmere"]): return "luganda"
    if any(w in t for w in ["habari","asante","karibu","kwaheri","mungu","nzuri"]): return "swahili"
    return "english"

def clean_reply(r,lang):
    if lang=="rukiga": r=r.replace("Oli otya","Ori ota?").replace("Gyebale","Webare")
    if lang=="luganda": r=r.replace("Agandi","Oli otya").replace("Webare","Webale").replace("Ruhanga","Katonda")
    return r

def ask_groq(text,lang):
    r = requests.post("https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},
        json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":PROMPTS[lang]},{"role":"user","content":text}],"temperature":0.7,"max_tokens":600},timeout=25)
    j = r.json()
    return clean_reply(j["choices"][0]["message"]["content"],lang)

def thank_you_msg(plan,days,lang):
    if lang=="rukiga":
        if "MASTER" in plan: return "Webare Boss! MUTABAZI196 yakozire. Julius ni waawe burijo."
        return f"Webare munonga! Oguze {plan}. Julius akugumiire ku bwire bwa {days} ebiro."
    if lang=="luganda": return f"Webale nyo! Ogudde {plan}. Julius akukoledde okumala {days} ennaku."
    if lang=="swahili": return f"Asante sana! Umenunua {plan}. Julius atakusaidia kwa siku {days}."
    if "MASTER" in plan: return "Welcome Boss! MUTABAZI196 activated."
    return f"Thank you! You bought {plan}. Julius unlocked for {days} days."

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JULIUS AI</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#0f172a;color:white}
header{background:#1e293b;padding:14px;text-align:center}header h1{margin:0;font-size:22px}header p{margin:4px 0 0;color:#94a3b8;font-size:12px}
#detect{text-align:center;padding:8px;background:#7c3aed;font-size:13px;font-weight:bold}
#freeCount{font-size:12px;color:#facc15;text-align:center;padding:6px;background:#020617}
#chat{height:44vh;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:88%;padding:10px 12px;border-radius:14px;line-height:1.5;font-size:15px;white-space:pre-wrap}
.user{align-self:flex-end;background:#22c55e;color:black}.ai{align-self:flex-start;background:#1e293b}.ai b{color:#facc15}
.controls{padding:10px;background:#020617;display:flex;gap:8px}
#input{flex:1;padding:14px;border-radius:20px;border:none;outline:none;font-size:16px;background:white;color:black}
.btn{padding:12px 14px;border-radius:50%;border:none;cursor:pointer;font-size:18px}
#sendBtn{background:#22c55e}#micBtn{background:#ef4444;display:none}#speakBtn{background:#3b82f6;display:none}
.bar{display:flex;gap:6px;padding:8px;background:#020617;justify-content:center;flex-wrap:wrap}
.bar button{padding:9px 12px;border-radius:20px;border:none;font-weight:bold;cursor:pointer;font-size:13px}
.box{display:none;background:#1e293b;padding:12px;margin:10px;border-radius:14px}
.box input,.box select{width:100%;padding:10px;border-radius:10px;border:none;margin:6px 0;color:black;background:white}
.custItem{background:#0f172a;padding:10px;border-radius:10px;margin:6px 0}
#payWall{position:fixed;inset:0;background:rgba(0,0,0,0.85);display:none;align-items:center;justify-content:center;z-index:999}
.payBox{background:#1e293b;padding:20px;border-radius:16px;width:92%;max-width:400px;text-align:center;max-height:90vh;overflow-y:auto}
.planBtn{display:flex;justify-content:space-between;width:100%;padding:12px;margin:7px 0;border:none;border-radius:12px;font-weight:bold;cursor:pointer}
</style></head><body>
<header><h1>🤖 JULIUS AI</h1><p>Kabale • Rukiga • Luganda • Swahili • English</p></header>
<div id="detect">Detected: AUTO — Type in any language</div>
<div id="freeCount">FREE Trial: <span id="freeLeft">5</span> left • Plan: <span id="currentPlan">FREE</span> • <a href="#" onclick="showPay();return false" style="color:#22c55e">Pay 500/=</a></div>
<div class="bar">
<button style="background:#facc15" onclick="openScanner()">📷 SCAN DOCUMENT</button>
<button style="background:#22c55e;color:white" onclick="toggleHistory()">📂 My Chats (<span id="histCount">0</span>)</button>
<button style="background:#3b82f6;color:white" onclick="newChat()">➕ New Chat</button>
</div>
<div id="chat"></div>
<div class="controls">
<input id="input" placeholder="Type... Agandi? Oli otya? Habari? How are you?" autocomplete="off">
<button id="micBtn" class="btn" onclick="toggleMic()">🎤</button>
<button id="speakBtn"
