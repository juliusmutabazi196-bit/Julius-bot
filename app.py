# JULIUS AI V6 - SINGLE FILE - NO TEMPLATES NEEDED - MUTABAZI196
import os, json, requests
from flask import Flask, request, jsonify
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
    "rukiga": "You are Julius AI. Reply ONLY in Runyankore-Rukiga, Baibuli spelling: Oraire ota? Ndaire gye, Osiibire ota? Nsiibire gye, Agandi? Nimarungi, Webare, Mwebare, Ruhanga, Mukama, Ekigambo. NEVER use Luganda Oli otya, Gyebale, Ssente. Reply short max 2 sentences.",
    "luganda": "You are Julius AI. Reply ONLY in Luganda: Oli otya, Bulungi, Gyebale, Webale, Ssebo, Nyabo, Katonda. NEVER use Rukiga Agandi, Webare, Ruhanga. Reply short max 2 sentences.",
    "swahili": "You are Julius AI. Reply ONLY in Swahili: Habari, Nzuri, Asante, Karibu, Mungu. NEVER mix. Reply short max 2 sentences.",
    "english": "You are Julius AI Robot in Kabale. Reply in simple English, short max 2 sentences, no markdown."
}
def detect_language(t):
    t=t.lower()
    if any(w in t for w in ["oraire","osiibire","webare","agandi","nimarungi","ruhanga"]): return "rukiga"
    if any(w in t for w in ["oli otya","gyebale","ssebo","ssente","katonda"]): return "luganda"
    if any(w in t for w in ["habari","asante","karibu","kwaheri","mungu"]): return "swahili"
    return "english"
def clean_reply(r,lang):
    if lang=="rukiga": r=r.replace("Oli otya","Ori ota?").replace("Gyebale","Webare")
    if lang=="luganda": r=r.replace("Agandi","Oli otya").replace("Webare","Webale").replace("Ruhanga","Katonda")
    return r
def ask_groq(text,lang):
    if GROQ_KEY and "PASTE" not in GROQ_KEY:
        try:
            r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":PROMPTS[lang]},{"role":"user","content":f"User in {lang}: {text}. Reply ONLY in {lang}."}],"temperature":0.3,"max_tokens":250},timeout=20)
            j=r.json()
            if "choices" in j: return clean_reply(j["choices"][0]["message"]["content"],lang)
        except Exception as e: print("GROQ ERROR:",e)
    t=text.lower()
    if lang=="rukiga":
        if "oraire" in t: return "Ndaire gye, nawe oraire ota?"
        if "osiibire" in t: return "Nsiibire gye, nawe osiibire ota?"
        if "agandi" in t: return "Nimarungi! Ori ota?"
        return "Agandi! Naahuriire."
    if lang=="luganda": return "Bulungi, nawe oli otya?" if "oli otya" in t else "Gyebale ko! Mpuliire."
    if lang=="swahili": return "Nzuri sana! Nawe habari?" if "habari" in t else "Asante! Nimekusikia."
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
    if "MASTER" in plan: return "Welcome Boss! 👑 MUTABAZI196 activated."
    return f"Thank you! 🙏 You bought {plan}. Julius unlocked for {days} days."

# === FULL HTML INSIDE app.py - NO TEMPLATES FOLDER ===
HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JULIUS AI V6 - MUTABAZI196</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#0f172a;color:white}
header{background:#1e293b;padding:14px;text-align:center}header h1{margin:0;font-size:20px}
#detect{text-align:center;padding:8px;background:#7c3aed;font-size:13px;font-weight:bold}
#freeCount{font-size:12px;color:#facc15;text-align:center;padding:6px;background:#020617}
#chat{height:42vh;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:88%;padding:10px 12px;border-radius:14px;line-height:1.4;font-size:15px}
.user{align-self:flex-end;background:#22c55e;color:black}.ai{align-self:flex-start;background:#1e293b}.ai b{color:#facc15}
.controls{padding:10px;background:#020617;display:flex;gap:8px}
#input{flex:1;padding:12px;border-radius:20px;border:none;outline:none;font-size:15px}
.btn{padding:12px 14px;border-radius:50%;border:none;cursor:pointer;font-size:18px}
#sendBtn{background:#22c55e}#micBtn{background:#ef4444;display:none}#speakBtn{background:#3b82f6;display:none}
.bar{display:flex;gap:6px;padding:8px;background:#020617;justify-content:center;flex-wrap:wrap}
.bar button{padding:9px 12px;border-radius:20px;border:none;font-weight:bold;cursor:pointer;font-size:13px}
.box{display:none;background:#1e293b;padding:12px;margin:10px;border-radius:14px}
.box input,.box select{width:100%;padding:10px;border-radius:10px;border:none;margin:6px 0}
.custItem{background:#0f172a;padding:10px;border-radius:10px;margin:6px 0}
#payWall{position:fixed;inset:0;background:rgba(0,0,0,0.92);display:none;align-items:center;justify-content:center;z-index:999}
.payBox{background:#1e293b;padding:20px;border-radius:16px;width:92%;max-width:400px;text-align:center;max-height:90vh;overflow-y:auto}
.planBtn{display:flex;justify-content:space-between;width:100%;padding:12px;margin:7px 0;border:none;border-radius:12px;font-weight:bold;cursor:pointer}
</style></head><body>
<header><h1>🤖 JULIUS AI V6</h1><p>Kabale • Rukiga • Luganda • Swahili • English • By MUTABAZI196</p></header>
<div id="detect">Detected: AUTO — Type in any language</div>
<div id="freeCount">FREE Trial: <span id="freeLeft">5</span> left • Plan: <span id="currentPlan">FREE</span> • <a href="#" onclick="showPay();return false" style="color:#22c55e">Pay 500/=</a></div>
<div class="bar">
<button style="background:#facc15" onclick="openScanner()">📷 SCAN DOCUMENT</button>
<button style="background:#22c55e;color:white" onclick="toggleHistory()">📂 My Chats (<span id="histCount">0</span>)</button>
<button style="background:#3b82f6;color:white" onclick="newChat()">➕ New Chat</button>
<button style="background:#a855f7;color:white" onclick="openAdmin()">👑 OWNER</button>
</div>
<div id="chat"></div>
<div class="controls">
<input id="input" placeholder="Type... Agandi? Oli otya? Habari? How are you?" onkeypress="if(event.key==='Enter') sendMsg()">
<button id="micBtn" class="btn" onclick="toggleMic()">🎤</button>
<button id="speakBtn" class="btn" onclick="speakLast()">🔊</button>
<button id="sendBtn" class="btn" onclick="sendMsg()">➤</button>
</div>
<input type="file" id="camScan" accept="image/*" capture="environment" style="display:none" onchange="handleScanFile(event)">
<div id="scanBox" class="box"><b>📷 Scanner</b><br><img id="scanPreview" style="width:100%;max-height:200px;object-fit:contain;display:none"><br>
<label>From:</label><select id="fromLang"><option value="auto">Auto-Detect</option><option value="english">English</option><option value="rukiga">Rukiga</option><option value="luganda">Luganda</option><option value="swahili">Swahili</option></select>
<label>To:</label><select id="toLang"><option value="rukiga">→ Rukiga</option><option value="luganda">→ Luganda</option><option value="swahili">→ Swahili</option><option value="english">→ English</option></select>
<br><button onclick="translateScanned()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#22c55e;font-weight:bold">🔄 TRANSLATE</button>
<button onclick="closeScanner()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#334155;color:white;margin-top:6px">Close</button>
<div id="scanResult" style="background:#0f172a;padding:10px;border-radius:10px;margin-top:8px;white-space:pre-wrap">No document yet.</div></div>
<div id="historyBox" class="box"><b>📂 Saved Chats</b><div id="historyList"></div></div>
<div id="adminBox" class="box"><h2 style="margin:0;color:#facc15">👑 MUTABAZI196 — OWNER</h2>
<b>1. Set FREE Period As You Wish (days):</b><input id="masterDays" type="number" value="3650"><button onclick="setMasterPeriod()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#22c55e;font-weight:bold">✅ Set My Free Period</button><p id="masterStatus"></p>
<b>2. My Number:</b><input id="ownerNumber" placeholder="077XXXXXXX"><button onclick="saveOwnerNumber()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#3b82f6;color:white;font-weight:bold">💾 Save My Number</button>
<b>3. Chat As Me (Julius):</b><input id="chatAsMeInput" placeholder="Type as Julius..."><select id="chatAsMeLang"><option value="rukiga">Rukiga</option><option value="luganda">Luganda</option><option value="swahili">Swahili</option><option value="english">English</option></select><button onclick="chatAsMe()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#a855f7;color:white;font-weight:bold">💬 Send As Julius</button>
<b>4. Broadcast:</b><input id="broadcastInput" placeholder="Broadcast to all..."><button onclick="sendBroadcast()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#ef4444;color:white;font-weight:bold">📢 BROADCAST</button><div id="broadcastList"></div><button onclick="deleteAllBroadcasts()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#334155;color:white;margin-top:6px">🗑️ Delete All Broadcasts</button>
<b>5. Customers:</b><button onclick="loadCustomers()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#facc15;font-weight:bold">👥 Show Customers</button><div id="customerList"></div>
<button onclick="closeAdmin()" style="width:100%;padding:10px;border-radius:10px;border:none;background:#334155;color:white;margin-top:10px">Close</button></div>
<div id="payWall"><div class="payBox"><h2>🔒 JULIUS LOCKED</h2><p>You used 5 FREE. Choose cheap plan:</p>
<button class="planBtn" style="background:#ffcc00" onclick="payWith('Daily',500,1)"><span>📅 DAILY<br><small>1 Day Unlimited</small></span><b>500/=</b></button>
<button class="planBtn" style="background:#22c55e;color:white" onclick="payWith('Weekly',2500,7)"><span>📅 WEEKLY<br><small>7 Days Unlimited</small></span><b>2,500/=</b></button>
<button class="planBtn" style="background:#3b82f6;color:white" onclick="payWith('Monthly',5000,30)"><span>📅 MONTHLY<br><small>30 Days Unlimited</small></span><b>5,000/=</b></button>
<button class="planBtn" style="background:#a855f7;color:white" onclick="payWith('10 Friends',10000,30)"><span>👥 10 FRIENDS<br><small>30 Days, 1 Code for 10</small></span><b>10,000/=</b></button>
<hr><p><b>No MoMo? Use Voucher:</b></p><input id="voucherInput" placeholder="e.g. JULIUS-500 or MUTABAZI196"><button class="planBtn" style="background:#22c55e;color:white;justify-content:center" onclick="checkVoucher()">✅ Unlock with Code</button><button class="planBtn" style="background:#334155;color:white;justify-content:center" onclick="hidePay()">Close</button></div></div>
<script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
<script>
let currentLang='rukiga', lastAiReply="", recognition=null;
let customerId = localStorage.getItem('julius_customer_id') || ('CUST-'+Math.floor(1000+Math.random()*9000));
localStorage.setItem('julius_customer_id', customerId);
function detectLanguageLocal(t){t=t.toLowerCase(); if(t.includes("oraire")||t.includes("osiibire")||t.includes("webare")||t.includes("agandi")||t.includes("ruhanga")) return 'rukiga'; if(t.includes("oli otya")||t.includes("gyebale")||t.includes("ssebo")||t.includes("ssente")||t.includes("katonda")) return 'luganda'; if(t.includes("habari")||t.includes("asante")||t.includes("karibu")) return 'swahili'; return 'english';}
function updateMode(lang){const d=document.getElementById('detect'),mic=document.getElementById('micBtn'),spk=document.getElementById('speakBtn'); if(lang==='rukiga'){d.textContent="Detected: RUKIGA — TEXT ONLY";d.style.background="#7c3aed";mic.style.display="none";spk.style.display="none";} else if(lang==='luganda'){d.textContent="Detected: LUGANDA — TEXT ONLY";d.style.background="#dc2626";mic.style.display="none";spk.style.display="none";} else if(lang==='swahili'){d.textContent="Detected: SWAHILI — TEXT ONLY";d.style.background="#ea580c";mic.style.display="none";spk.style.display="none";} else {d.textContent="Detected: ENGLISH — VOICE + TEXT";d.style.background="#16a34a";mic.style.display="block";spk.style.display="block";}}
function addMsg(who,text){const chat=document.getElementById('chat');const div=document.createElement('div');div.className='msg '+who;div.innerHTML=who==='ai'?`<b>JULIUS:</b> ${text}`:text;chat.appendChild(div);chat.scrollTop=chat.scrollHeight;if(who==='ai')lastAiReply=text;saveMessageToHistory(who,text);}
async function sendMsg(){const input=document.getElementById('input');const text=input.value.trim();if(!text)return; if(!checkPayment())return; const det=detectLanguageLocal(text);currentLang=det;updateMode(det);addMsg('user',text);input.value="";addMsg('ai',"Thinking..."); try{const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text,customer_id:customerId})});const data=await res.json();document.querySelectorAll('#chat .msg.ai').forEach(el=>{if(el.textContent.includes("Thinking"))el.remove();});let reply=data.reply||"Agandi!";addMsg('ai',reply);if(det==='english')speakText(reply);}catch(e){document.querySelectorAll('#chat .msg.ai').forEach(el=>{if(el.textContent.includes("Thinking"))el.remove();});addMsg('ai',"Agandi! Network problem, try again.");}}
function speakText(text){if(currentLang!=='english')return; if(!('speechSynthesis' in window))return; window.speechSynthesis.cancel(); const u=new SpeechSynthesisUtterance(text);u.lang='en-US';window.speechSynthesis.speak(u);}
function speakLast(){if(currentLang!=='english'){alert("Voice for English only.");return;} if(lastAiReply)speakText(lastAiReply);}
function toggleMic(){if(currentLang!=='english'){alert("Mic for English only.");return;} const SR=window.SpeechRecognition||window.webkitSpeechRecognition; if(!SR){alert("Browser no voice.");return;} recognition=new SR();recognition.lang='en-US';recognition.onresult=(e)=>{document.getElementById('input').value=e.results[0][0].transcript;sendMsg();};recognition.start();}
let freeMessages=parseInt(localStorage.getItem('julius_free')||'5'); let isPaid=localStorage.getItem('julius_paid')==='yes'; let paidUntil=parseInt(localStorage.getItem('julius_paid_until')||'0'); let currentPlanName=localStorage.getItem('julius_plan')||'FREE';
if(Date.now()>paidUntil&&paidUntil!==0){isPaid=false;localStorage.setItem('julius_paid','no');}
function updateFreeUI(){document.getElementById('freeLeft').textContent=isPaid?'UNLIMITED ✅':freeMessages;document.getElementById('currentPlan').textContent=currentPlanName;} updateFreeUI();
function showPay(){document.getElementById('payWall').style.display='flex';} function hidePay(){document.getElementById('payWall').style.display='none';}
function checkPayment(){if(isPaid)return true; if(freeMessages>0){freeMessages--;localStorage.setItem('julius_free',freeMessages);updateFreeUI();if(freeMessages===0)setTimeout(showPay,500);return true;} showPay();return false;}
async function checkVoucher(){const code=document.getElementById('voucherInput').value.trim().toUpperCase(); if(!code)return; try{const res=await fetch("/api/pay",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code,lang:currentLang})});const data=await res.json(); if(!data.ok){alert("Wrong code.");return;} isPaid=true;currentPlanName=data.plan;const until=Date.now()+(data.days*24*60*60*1000);localStorage.setItem('julius_paid','yes');localStorage.setItem('julius_paid_until',until);localStorage.setItem('julius_plan',data.plan);updateFreeUI();addMsg('ai',data.thank_you); if(currentLang==='english')speakText(data.thank_you); hidePay();}catch(e){alert("Payment failed.");}}
function payWith(planName,amount,days){const phone=prompt(`Pay ${amount}/= for ${planName}\nEnter MoMo/Airtel number:`);if(!phone)return;alert(`To pay ${amount}/= for ${planName}:\n1. Dial *165# (MTN) or *185# (Airtel)\n2. Send ${amount} to ${localStorage.getItem('julius_owner_number')||'077XXXXXXX'}\n3. Enter code in Voucher box\nOR pay CASH and get code.`);document.getElementById('voucherInput').focus();}
let currentChatId=localStorage.getItem('julius_current_chat')||('chat_'+Date.now()); let allChats=JSON.parse(localStorage.getItem('julius_all_chats')||'{}');
if(!allChats[currentChatId]){allChats[currentChatId]={id:currentChatId,title:"New Chat",lang:currentLang,created:new Date().toLocaleString(),messages:[]};saveAllChats();}
function saveAllChats(){localStorage.setItem('julius_all_chats',JSON.stringify(allChats));localStorage.setItem('julius_current_chat',currentChatId);updateHistCount();}
function updateHistCount(){const el=document.getElementById('histCount');if(el)el.textContent=Object.keys(allChats).length;renderHistoryList();}
function saveMessageToHistory(who,text){if(!allChats[currentChatId])return;allChats[currentChatId].messages.push({who,text,time:new Date().toLocaleTimeString()});if(allChats[currentChatId].title==="New Chat"&&who==='user')allChats[currentChatId].title=text.substring(0,30);allChats[currentChatId].lang=currentLang;saveAllChats();}
function toggleHistory(){const b=document.getElementById('historyBox');b.style.display=b.style.display==='none'?'block':'none';if(b.style.display==='block')renderHistoryList();}
function renderHistoryList(){const list=document.getElementById('historyList');if(!list)return;let keys=Object.keys(allChats).reverse();if(!keys.length){list.innerHTML="No chats yet.";return;}list.innerHTML="";keys.forEach(id=>{const c=allChats[id];const div=document.createElement('div');div.className='custItem';div.innerHTML=`<b>${c.title}</b><br><small>${c.created} • ${c.lang} • ${c.messages.length} msgs</small><br><button onclick="loadChat('${id}')" style="padding:6px 10px;border-radius:8px;border:none;background:#22c55e;font-weight:bold">Open</button> <button onclick="deleteChat('${id}')" style="padding:6px 10px;border-radius:8px;border:none;background:#ef4444;color:white">Delete</button>`;list.appendChild(div);});}
function loadChat(id){currentChatId=id;saveAllChats();const chatEl=document.getElementById('chat');chatEl.innerHTML="";const c=allChats[id];if(c){c.messages.forEach(m=>{const div=document.createElement('div');div.className='msg '+m.who;div.innerHTML=m.who==='ai'?`<b>JULIUS:</b> ${m.text}`:m.text;chatEl.appendChild(div);});chatEl.scrollTop=chatEl.scrollHeight;currentLang=c.lang||'rukiga';updateMode(currentLang);}document.getElementById('historyBox').style.display='none';addMsg('ai',"Webare okugaruka! Welcome back!");}
function newChat(){currentChatId='chat_'+Date.now();allChats[currentChatId]={id:currentChatId,title:"New Chat",lang:currentLang,created:new Date().toLocaleString(),messages:[]};saveAllChats();document.getElementById('chat').innerHTML="";addMsg('ai',"New chat! Agandi! / Oli otya! / Habari! / Hello!");}
function deleteChat(id){if(!confirm("Delete?"))return;delete allChats[id];if(id===currentChatId)newChat();saveAllChats();}
let scannedText="";
function openScanner(){document.getElementById('scanBox').style.display='block';document.getElementById('camScan').click();}
function closeScanner(){document.getElementById('scanBox').style.display='none';}
async function handleScanFile(e){const file=e.target.files[0];if(!file)return;document.getElementById('scanBox').style.display='block';const prev=document.getElementById('scanPreview');prev.style.display='block';prev.src=URL.createObjectURL(file);document.getElementById('scanResult').textContent="📷 Reading...";try{const r=await Tesseract.recognize(file,'eng+swa');scannedText=r.data.text.trim();document.getElementById('scanResult').textContent=`✅ SCANNED:\n${scannedText}`;addMsg('ai',`📷 Scanned. Tap TRANSLATE.`);}catch(err){document.getElementById('scanResult').textContent="Failed. Try clearer photo.";}}
async function translateScanned(){if(!scannedText){alert("Scan first.");return;}const toLang=document.getElementById('toLang').value;document.getElementById('scanResult').textContent=`Translating to ${toLang}...`;try{const res=await fetch("/api/translate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:scannedText,to:toLang})});const data=await res.json();document.getElementById('scanResult').textContent=`✅ TRANSLATED TO ${toLang}:\n${data.translated}`;addMsg('ai',`📷 Translated to ${toLang}:\n${data.translated}`);if(toLang==='english'){currentLang='english';speakText(data.translated);}}catch(e){document.getElementById('scanResult').textContent="Failed.";}}
async function openAdmin(){const code=prompt("Enter Owner Code:");if(code!=="MUTABAZI196"){alert("Wrong. Only MUTABAZI196.");return;}document.getElementById('adminBox').style.display='block';document.getElementById('ownerNumber').value=localStorage.getItem('julius_owner_number')||'';loadCustomers();renderBroadcasts();try{const res=await fetch("/api/pay",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",lang:currentLang})});const d=await res.json();isPaid=true;currentPlanName=d.plan;localStorage.setItem('julius_paid','yes');localStorage.setItem('julius_plan',d.plan);updateFreeUI();addMsg('ai',d.thank_you);}catch(e){}alert("Welcome Boss MUTABAZI196! 👑");}
function closeAdmin(){document.getElementById('adminBox').style.display='none';}
function setMasterPeriod(){const days=parseInt(document.getElementById('masterDays').value);if(!days)return;const until=Date.now()+(days*24*60*60*1000);localStorage.setItem('julius_paid','yes');localStorage.setItem('julius_paid_until',until);localStorage.setItem('julius_plan',`MASTER MUTABAZI196 - ${days} days`);document.getElementById('masterStatus').textContent=`✅ Your FREE period set to ${days} days. Until ${new Date(until).toLocaleDateString()}`;updateFreeUI();}
function saveOwnerNumber(){const n=document.getElementById('ownerNumber').value.trim();localStorage.setItem('julius_owner_number',n);alert(`Saved! ${n}`);}
function chatAsMe(){const msg=document.getElementById('chatAsMeInput').value.trim();const lang=document.getElementById('chatAsMeLang').value;if(!msg)return;currentLang=lang;updateMode(lang);addMsg('ai',msg+"  [— Julius / MUTABAZI196]");document.getElementById('chatAsMeInput').value="";}
async function sendBroadcast(){const msg=document.getElementById('broadcastInput').value.trim();if(!msg)return;await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"broadcast",text:msg})});document.getElementById('broadcastInput').value="";renderBroadcasts();addMsg('ai',`📢 BROADCAST FROM MUTABAZI196:\n${msg}`);}
async function renderBroadcasts(){try{const res=await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"get_broadcasts"})});const d=await res.json();const el=document.getElementById('broadcastList');if(!d.broadcasts.length){el.innerHTML="<small>No broadcasts.</small>";return;}el.innerHTML=d.broadcasts.map(b=>`<div class="custItem"><b>📢 ${b.date}</b><br>${b.text}<br><button onclick="deleteBroadcast('${b.text.replace(/'/g,"")}')" style="padding:6px 10px;border-radius:8px;border:none;background:#ef4444;color:white">Delete</button></div>`).join('');}catch(e){}}
async function deleteBroadcast(txt){await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"delete_broadcast",text:txt})});renderBroadcasts();}
async function deleteAllBroadcasts(){if(!confirm("Delete ALL?"))return;const res=await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"get_broadcasts"})});const d=await res.json();for(let b of d.broadcasts){await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"delete_broadcast",text:b.text})});}renderBroadcasts();}
async function loadCustomers(){try{const res=await fetch("/api/admin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({code:"MUTABAZI196",action:"customers"})});const d=await res.json();const el=document.getElementById('customerList');if(!d.customers.length){el.innerHTML="<p>No customers yet.</p>";return;}el.innerHTML=`<p><b>Total: ${d.customers.length}</b></p>`+d.customers.slice().reverse().map(c=>`<div class="custItem"><b>${c.id}</b> • ${c.plan}<br><small>Lang: ${c.lang} • Chats: ${c.chats}</small><br><small>First: ${c.firstSeen} • Last: ${c.lastSeen}</small></div>`).join('');}catch(e){document.getElementById('customerList').innerHTML="Failed to load.";}}
addMsg('ai',"Agandi! / Oli otya! / Habari! / Hello! I am JULIUS V6. Type in any language — I will detect it.");
</script></body></html>
"""

@app.route("/")
def home():
    return HTML_PAGE

@app.route("/health")
def health(): return jsonify({"status":"ok"})

@app.route("/api/chat", methods=["POST"])
def api_chat():
    try:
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
    except Exception as e:
        print("CHAT ERROR:",e)
        return jsonify({"reply":"Agandi! Network problem, try again.","lang":"rukiga"})

@app.route("/api/translate", methods=["POST"])
def api_translate():
    try:
        d=request.get_json() or {}; scanned=d.get("text",""); to_lang=d.get("to","rukiga")
        to_name={"rukiga":"Runyankore-Rukiga Baibuli spelling","luganda":"Luganda","swahili":"Swahili","english":"English"}.get(to_lang,"English")
        r=requests.post("https://api.groq.com/openai/v1/chat/completions",headers={"Authorization":"Bearer "+GROQ_KEY,"Content-Type":"application/json"},json={"model":"llama-3.1-8b-instant","messages":[{"role":"system","content":f"Translate to {to_name}. If Rukiga use Baibuli spelling, never Luganda."},{"role":"user","content":scanned}],"temperature":0.2,"max_tokens":800},timeout=25)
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
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
