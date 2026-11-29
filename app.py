from flask import Flask, request, jsonify
from dictionary import EN_TO_RN, RN_TO_EN, get_pron
from gtts import gTTS
from datetime import datetime, timedelta
import os, requests

app = Flask(__name__)

# ========== NUMBERS ==========
ADMIN_NUM = "256794685901"  # 0794685901 YOU ADMIN
BOT_NUM = "256741408735"  # 0741408735 JULIUS BOT

PHONE_ID = os.getenv("PHONE_ID", "YOUR_PHONE_ID")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "YOUR_TOKEN")
VERIFY_TOKEN = "julius_verify"

PRICES = {
    "DAY": 500, "WEEK": 1500, "MONTH": 5000, "INST": 10000,
    "DAY_MSG": "DAY 500 UGX = 60 msgs (24hrs)",
    "WEEK_MSG": "WEEK 1500 UGX = 60/day x7 days",
    "MONTH_MSG": "MONTH 5000 UGX = 60/day x30 days",
    "INST_MSG": "INSTITUTION 10,000 UGX = UNLIMITED Forever!"
}

CODES = ["mutabazi196", "mutabazi296", "MUTABAZI196"]
MASTER = "MUTABAZI196"

user_db = {}
pending_payments = {}

FREE_LIMIT = 5
DAILY_PAID_LIMIT = 60

def get_user(phone):
    if phone not in user_db:
        user_db[phone] = {
            "free_used": 0, "paid": False, "plan": "FREE",
            "daily_count": 0, "last_date": datetime.now().strftime("%Y-%m-%d"),
            "total_messages": 0,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "plan_expiry": ""
        }
    today = datetime.now().strftime("%Y-%m-%d")
    if user_db[phone]["last_date"] != today:
        user_db[phone]["daily_count"] = 0
        user_db[phone]["last_date"] = today
    return user_db[phone]

def send_whatsapp(to, text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "text": {"body": text}}
    try:
        r = requests.post(url, headers=headers, json=data, timeout=10)
        print(f"Send to {to}: {r.status_code} {r.text[:200]}")
        return r.status_code == 200
    except Exception as e:
        print(f"Send error: {e}")
        return False

def send_female_voice(to, rn_text):
    pron = get_pron(rn_text)
    try:
        tts = gTTS(text=rn_text, lang='en', tld='com.au', slow=False)
        path = f"/tmp/{to}.mp3"
        tts.save(path)
        # 1. Upload audio
        url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/media"
        headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
        with open(path, "rb") as f:
            files = {"file": (f"{to}.mp3", f, "audio/mpeg")}
            data = {"messaging_product": "whatsapp"}
            up = requests.post(url, headers=headers, files=files, data=data, timeout=20)
        print(f"Upload: {up.status_code} {up.text[:200]}")
        media_id = up.json().get("id")
        if not media_id:
            raise Exception("No media id")
        # 2. Send audio
        url2 = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
        headers2 = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
        data2 = {"messaging_product": "whatsapp", "to": to, "type": "audio", "audio": {"id": media_id}}
        r2 = requests.post(url2, headers=headers2, json=data2, timeout=10)
        print(f"Audio send: {r2.status_code} {r2.text[:200]}")
        send_whatsapp(to, f"🔊 *{rn_text}*\nPronunciation: _{pron}_\n🎤 Julius Bot 0741408735 Female Voice!")
    except Exception as e:
        print(f"Voice error: {e}")
        send_whatsapp(to, f"🔊 Pronounce: {pron}\n*{rn_text}*")

def notify_admin(message):
    try:
        admin_msg = f"🔔 *JULIUS BOT 0741408735 ALERT*\n\n{message}\n\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        send_whatsapp(ADMIN_NUM, admin_msg)
    except Exception as e:
        print(f"Admin notify error: {e}")

def translate_text(text, low):
    # Try English -> Runyankore
    if low in EN_TO_RN:
        return EN_TO_RN[low], "EN->RN"
    if text in EN_TO_RN:
        return EN_TO_RN[text], "EN->RN"
    if low in RN_TO_EN:
        return RN_TO_EN[low], "RN->EN"
    # Word by word
    words = low.split()
    out = []
    found = False
    for w in words:
        clean = w.strip("?!.,")
        if clean in EN_TO_RN:
            out.append(EN_TO_RN[clean])
            found = True
        elif clean in RN_TO_EN:
            out.append(RN_TO_EN[clean])
            found = True
        else:
            out.append(w)
    if found:
        return " ".join(out), "MIXED"
    return None, None

@app.route("/", methods=["GET"])
def home():
    return "Julius Bot 0741408735 - Admin 0794685901 - Running!", 200

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Julius Bot 0741408735 - Admin 0794685901 - 10,000 Words - 5 FREE MSG", 200

    data = request.get_json(silent=True) or {}
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" not in entry:
            return jsonify({"status": "no messages"}), 200

        msg = entry["messages"][0]
        from_num = msg["from"]
        # FIX: ignore non-text messages (image/sticker) instead of crash
        if "text" not in msg:
            send_whatsapp(from_num, "Yandika ekintu kyoona n'inyandiko, nyowe ninkuhwereza! Example: 'What is love in Runyankore?'")
            return jsonify({"status": "non-text"}), 200

        text = msg["text"]["body"].strip()
        low = text.lower()
        # FIX: correct admin check
        digits = "".join(filter(str.isdigit, from_num))
        if digits.startswith("256"):
            digits = digits[3:]
        is_admin = digits == "794685901"

        user = get_user(from_num)
        user["total_messages"] += 1
        print(f"From {from_num} - Free: {user['free_used']}/5 - Paid: {user['paid']} - Plan: {user['plan']}")

        # ========== 1. ADMIN CODES ==========
        for code in CODES:
            if low.startswith(code.lower()):
                if not is_admin:
                    send_whatsapp(from_num, "❌ Code egi neya admin 0794685901 bwonka! Nyandikira 'menu' osasule.")
                    return jsonify({"status": "not admin"}), 200
                parts = text.split()
                target = parts[1] if len(parts) > 1 else ""
                target_digits = "".join(filter(str.isdigit, target))
                if len(target_digits) >= 9:
                    target_digits = target_digits[-9:]
                    target_full = "256" + target_digits
                else:
                    target_full = ""
                plan = parts[2].upper() if len(parts) > 2 else "MONTH"
                if plan not in PRICES:
                    plan = "MONTH"
                if not target_full:
                    reply = f"👑 *JULIUS BOT ADMIN 0794685901* 👑\nCode: {code} OK!\n\nOkozesa ota:\n*{code} 2567XXXXXXX DAY* (500 UGX - 60 msgs)\n*{code} 2567XXXXXXX WEEK* (1500 UGX - 60/day)\n*{code} 2567XXXXXXX MONTH* (5000 UGX - 60/day)\n*{code} 2567XXXXXXX INST* (10000 UGX - UNLIMITED)\n\nExample:\n{code} 256782123456 MONTH"
                    send_whatsapp(from_num, reply)
                    return jsonify({"status": "admin panel"}), 200
                plan_text = PRICES.get(f"{plan}_MSG", PRICES["MONTH_MSG"])
                tu = get_user(target_full)
                tu["paid"] = True
                tu["plan"] = plan
                tu["daily_count"] = 0
                if plan == "DAY":
                    tu["plan_expiry"] = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
                elif plan == "WEEK":
                    tu["plan_expiry"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                elif plan == "MONTH":
                    tu["plan_expiry"] = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
                else:
                    tu["plan_expiry"] = "Forever"
                send_whatsapp(from_num, f"✅ *JULIUS BOT 0741408735 - GRANTED!*\nNumber: {target_full}\nPlan: {plan_text}\nCode used: {code}\nAdmin: 0794685901")
                send_whatsapp(target_full, f"🎉 *Webare! Julius Bot 0741408735 Activated!*\n\nPlan: {plan_text}\nOine 60 messages per day! (UNLIMITED if INST)\n\nYandika 'menu' otandike!\n🔊 Female voice 10,000 words accurate!\nBot: 0741408735")
                return jsonify({"status": "granted"}), 200

        # ========== 2. WELCOME / MENU ==========
        if low in ["hi", "hello", "agandi", "oli otya", "mwapolwa", "menu", ".menu", "hey", "muraho"]:
            free_left = max(0, FREE_LIMIT - user["free_used"])
            welcome = f"*MURAHO! Agandi! 🙏 - JULIUS BOT 0741408735*\n\nNdi *Runyankore-Rukiga AI* wenyu 🤖 + Female Voice 🔊\n\n*EBYO NINKUKORERA (10,000 WORDS!):*\n1️⃣ Translate: English ↔ Runyankore/Rukiga\n2️⃣ Female voice: a-gan-di (100% accurate!)\n3️⃣ Culture, proverbs, stories\n\n*🎁 FREE: Oine 5 messages za bwire!*\nOkozesezza: {user['free_used']}/5 - Bikushigaiire: {free_left}\n\n*💳 EBICI BYAWE:*\n🔹 DAY - 500 UGX = 60 msgs (24hrs)\n🔹 WEEK - 1500 UGX = 60/day (7 days)\n🔹 MONTH - 5000 UGX = 60/day (30 days)\n🔹 INSTITUTION - 10,000 UGX = UNLIMITED ♾️\n\n*HOW TO PAY:*\n*MTN MoMo: 0794685901 (Admin)*\n*165*3*0794685901*500# (DAY)\n*165*3*0794685901*1500# (WEEK)\n*165*3*0794685901*5000# (MONTH)\n*165*3*0794685901*10000# (INST)\n\n*Airtel: 0741408735 (Julius Bot)*\n*185*4*1*0741408735*500#\n\n⚠️ *Payment expires in 5 mins if not forwarded!*\nForward MoMo SMS here after paying!\n\nYandika ekintu kyoona kati! Example: 'What is love in Runyankore?'\n"
            send_whatsapp(from_num, welcome)
            if not is_admin and user["total_messages"] == 1:
                notify_admin(f"🔔 NEW CUSTOMER\nFrom: {from_num}\nSaid: {text}\nFREE: {user['free_used']}/5 used")
            return jsonify({"status": "welcome"}), 200

        # ========== 3. PAYMENT MENU ==========
        if any(word in low for word in ["pay", "liha", "kulihira", "price", "ebici", "payment"]):
            free_left = max(0, FREE_LIMIT - user["free_used"])
            menu = f"*💳 JULIUS BOT 0741408735 - PAYMENT - Admin 0794685901*\n\n*Your FREE:* {user['free_used']}/5 used, {free_left} left!\n\n*EBICI:*\n🔹 DAY - 500 UGX = 60 messages (24hrs)\n🔹 WEEK - 1500 UGX = 60/day x 7 days\n🔹 MONTH - 5000 UGX = 60/day x 30 days\n🔹 INSTITUTION - 10,000 UGX = UNLIMITED ♾️ Forever!\n\n*MTN MoMo: 0794685901 (Admin)*\n*165*3*0794685901*500# = DAY 500\n*165*3*0794685901*1500# = WEEK 1500\n*165*3*0794685901*5000# = MONTH 5000\n*165*3*0794685901*10000# = INST 10000 UNLIMITED\n\n*Airtel Money: 0741408735*\n*185*4*1*0741408735*500#\n\n*After paying, FORWARD MoMo SMS here - auto activation!*\n\n⚠️ *Payment expires in 5 minutes if not forwarded!*\n\nNeed help? Call Admin 0794685901\nBot: 0741408735"
            send_whatsapp(from_num, menu)
            return jsonify({"status": "payment menu"}), 200

        # ========== 4. AUTO PAYMENT DETECTION ==========
        if ("received" in low or "yakira" in low or "otukiride" in low) and ("ugx" in low or "momo" in low or "500" in text or "5000" in text or "10000" in text):
            amount = 500
            if "10000" in text:
                amount = 10000
            elif "5000" in text:
                amount = 5000
            elif "1500" in text:
                amount = 1500
            elif "500" in text:
                amount = 500
            plan_key = "INST" if amount == 10000 else "MONTH" if amount == 5000 else "WEEK" if amount == 1500 else "DAY"
            plan_text = PRICES.get(f"{plan_key}_MSG", PRICES["MONTH_MSG"])
            user["paid"] = True
            user["plan"] = plan_key
            user["daily_count"] = 0
            if plan_key == "DAY":
                user["plan_expiry"] = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            elif plan_key == "WEEK":
                user["plan_expiry"] = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            elif plan_key == "MONTH":
                user["plan_expiry"] = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
            else:
                user["plan_expiry"] = "Forever"
            send_whatsapp(from_num, f"✅ *PAYMENT RECEIVED - {amount} UGX! - JULIUS BOT 0741408735*\n\nPlan: {plan_text}\nExpiry: {user['plan_expiry']}\n\nWebare munonga! 🙏\nAccount yawe eyaakuzibwa KATI!\nOine 60 messages per day! (UNLIMITED if INST)\n\nYandika 'menu' otandike!\n\n🔊 10,000 words female voice ready!\nBot: 0741408735 | Admin: 0794685901")
            notify_admin(f"💰 PAYMENT ALERT!\nFrom: {from_num}\nAmount: {amount} UGX\nPlan: {plan_key}\nExpiry: {user['plan_expiry']}")
            return jsonify({"status": "payment"}), 200

        # ========== 5. LIMIT CHECK - FIXED ==========
        if not is_admin:
            if not user["paid"]:
                if user["free_used"] >= FREE_LIMIT:
                    send_whatsapp(from_num, f"⚠️ *FREE 5 msgs zawedde!*\n\nOkozesezza 5/5.\n\nSasura kati:\nDAY 500 | WEEK 1500 | MONTH 5000 | INST 10000 UNLIMITED\n\nMTN: 0794685901\nYandika 'pay' oreebe ebici!")
                    return jsonify({"status": "free limit"}), 200
                user["free_used"] += 1
            else:
                # Check expiry
                if user["plan_expiry"] not in ["", "Forever"]:
                    try:
                        exp = datetime.strptime(user["plan_expiry"], "%Y-%m-%d")
                        if datetime.now() > exp:
                            user["paid"] = False
                            user["plan"] = "FREE"
                            send_whatsapp(from_num, "⏰ Plan yawe yahwaho! Sasura bundi. Yandika 'pay'")
                            return jsonify({"status": "expired"}), 200
                    except:
                        pass
                if user["plan"] != "INST" and user["daily_count"] >= DAILY_PAID_LIMIT:
                    send_whatsapp(from_num, "⚠️ Okozesezza 60 messages z'eriizooba! Garuka enkya. Oba sasura INST 10000 for UNLIMITED.")
                    return jsonify({"status": "daily limit"}), 200
                user["daily_count"] += 1

        # ========== 6. VOICE REQUEST ==========
        if low.startswith("voice") or low.startswith("pronounce") or "pronounce" in low or "voice" in low:
            # Extract word after voice/pronounce
            rn_text = text
            for w in ["voice", "pronounce"]:
                if low.startswith(w):
                    rn_text = text[len(w):].strip()
                    break
            if not rn_text:
                rn_text = "Agandi"
            send_female_voice(from_num, rn_text)
            return jsonify({"status": "voice"}), 200

        # ========== 7. TRANSLATION ==========
        result, direction = translate_text(text, low)
        if result:
            pron = get_pron(result)
            reply = f"✅ *{direction}*\n\n*{text}*\n= *{result}*\n\n🔊 Pronounce: _{pron}_\n\nYandika 'voice {result}' ohurire female voice!\nBot: 0741408735"
            send_whatsapp(from_num, reply)
            return jsonify({"status": "translated"}), 200

        # ========== 8. FALLBACK ==========
        reply = f"🤔 Ntitwirekyize: *{text}*\n\nGerageza:\n- 'What is love in Runyankore?'\n- 'Agandi' = Hello\n- 'voice Agandi' for female voice\n- 'menu' for prices\n\n10,000 words - Julius Bot 0741408735"
        send_whatsapp(from_num, reply)
        return jsonify({"status": "fallback"}), 200

    except Exception as e:
        print(f"Webhook error: {e}")
        return jsonify({"status": "error", "error": str(e)}), 200

if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
