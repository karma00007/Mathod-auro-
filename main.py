import requests
import re
import time
import urllib.parse

# ================== CONFIG ==================
TELEGRAM_TOKEN = "8651266400:AAG7cFl7ezS_1e1ZDJ9aLTfuUW7ZKky-3RM"
ADMIN_ID = "6236556853"

# ================== TELEGRAM HELPERS ==================
def tg_api(method, **params):
    try:
        r = requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/{method}", json=params, timeout=10)
        return r.json()
    except: return None

def tg_send(chat_id, text):
    tg_api("sendMessage", chat_id=chat_id, text=text, parse_mode="HTML", disable_web_page_preview=True)

# ================== DEEP INSTAGRAM SCRAPER ==================
def deep_analyze_profile(username):
    url = f"https://www.instagram.com/{username}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    
    try:
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code == 404:
            return None, "❌ Account nahi mila."
        elif r.status_code != 200:
            return None, "⚠️ Instagram ne block kiya. VPN lagao ya thodi der baad try karo."

        html = r.text
        
        # 1. Meta Description (Stats)
        meta_match = re.search(r'<meta property="og:description" content="([^"]+)"', html)
        if not meta_match:
            return None, "⚠️ Data nahi mila. Account private ho sakta hai."
        meta_desc = urllib.parse.unquote(meta_match.group(1))
        
        followers, posts = 0, 0
        f_match = re.search(r'([\d\.,]+[KMB]?)\s+Followers', meta_desc, re.IGNORECASE)
        if f_match:
            val = f_match.group(1).replace(',', '')
            if 'K' in val.upper(): followers = int(float(val.upper().replace('K', '')) * 1000)
            elif 'M' in val.upper(): followers = int(float(val.upper().replace('M', '')) * 1000000)
            else: followers = int(val)

        p_match = re.search(r'([\d\.,]+[KMB]?)\s+Posts', meta_desc, re.IGNORECASE)
        if p_match:
            val = p_match.group(1).replace(',', '')
            if 'K' in val.upper(): posts = int(float(val.upper().replace('K', '')) * 1000)
            else: posts = int(val)

        is_private = "Private" in meta_desc or "followers" not in meta_desc.lower()
        
        # 2. Full Name
        title_match = re.search(r'<title>(.*?)</title>', html)
        full_name = title_match.group(1).split("(@")[0].strip() if title_match else "Unknown"
        
        # 3. Bio
        bio_match = re.search(r'"biography":"([^"]*)"', html)
        bio = bio_match.group(1).encode().decode('unicode-escape') if bio_match else ""
        
        # 4. DP Check (Default vs Custom)
        dp_match = re.search(r'<meta property="og:image" content="([^"]+)"', html)
        dp_url = dp_match.group(1) if dp_match else ""
        is_default_dp = "44884218_345707102882519_2446069589734326272_n.jpg" in dp_url

        return {
            "followers": followers,
            "posts": posts,
            "is_private": is_private,
            "full_name": full_name,
            "bio": bio,
            "is_default_dp": is_default_dp
        }, None

    except Exception as e:
        return None, f"⚠️ Error: {str(e)[:50]}"

# ================== SMART METHOD LOGIC ==================
def generate_smart_math(username, data):
    followers = data['followers']
    posts = data['posts']
    is_private = data['is_private']
    full_name = data['full_name']
    bio = data['bio'].lower()
    is_default_dp = data['is_default_dp']

    spam, scam, fake, hate, bully, drugs = 2, 2, 2, 0, 0, 0
    reasons = []
    note = ""

    # --- LOGIC CHECKS ---
    scam_words = ["telegram", "whatsapp", "join", "link", "money", "earn", "invest", "crypto", "dm"]
    hate_words = ["madarchod", "bhenchod", "gandu", "randi", "sex", "porn", "fuck", "bitch"]
    
    if any(word in bio for word in scam_words):
        scam += 4
        reasons.append("Bio me link/promo words hain.")
        note = "Bio me scam link hai, isliye Scam report sabse jaldi trigger hogi."
    if any(word in bio for word in hate_words):
        hate += 4
        bully += 2
        reasons.append("Bio me abusive/gaali words hain.")
        note = "Abusive bio hai, Hate aur Bully direct fast-track me jayega."

    if is_private:
        fake += 3
        reasons.append("Account Private hai.")
        
    if is_default_dp:
        fake += 3
        reasons.append("Default Profile Pic (No DP).")
        if not note: note = "Default DP matlab pakka bot ya fake account hai."
        
    if posts == 0:
        fake += 4
        spam += 2
        reasons.append("0 Posts (Ghost account).")
        if not note: note = "Bilkul khali account hai. Fake report se turant ud jayega."

    if posts > 0 and followers > 0:
        ratio = posts / followers
        if ratio > 5:
            spam += 3
            reasons.append("Posts zyada, followers kam (Spammy).")

    if followers > 5000:
        scam += 5
        hate += 3
        reasons.append("Bada account (High trust score).")
        note = "Bada account hai, 10+ IDs se mass reporting karni padegi."

    # --- FINAL MATH ASSEMBLY ---
    method_code = ""
    if fake > 0: method_code += f"{fake}x fake\n"
    if scam > 0: method_code += f"{scam}x scam\n"
    if spam > 0: method_code += f"{spam}x spam\n"
    if hate > 0: method_code += f"{hate}x hate\n"
    if bully > 0: method_code += f"{bully}x bully\n"
    
    if not note:
        note = "Normal account hai. 2-3 IDs se math lagao, 3-4 din me ban hoga."

    mass = followers * 2 if followers < 100 else int(followers * 0.5)
    mass = max(20, min(mass, 150))

    # --- OUTPUT ---
    output = f"🎯 <b>TARGET:</b> @{username}\n"
    output += f"👤 <b>Name:</b> {full_name}\n"
    output += f"📊 <b>Stats:</b> {followers} Followers | {posts} Posts\n"
    output += f"🔒 <b>Type:</b> {'Private' if is_private else 'Public'} | <b>DP:</b> {'Default (Fake)' if is_default_dp else 'Custom'}\n"
    if bio: output += f"📝 <b>Bio:</b> {bio[:40]}...\n"
    output += "━━━━━━━━━━━━━━━━━━━━\n"
    
    output += f"📝 <b>CUSTOM METHOD MATH:</b>\n<code>{method_code.strip()}</code>\n\n"
    output += f"⚡ <b>Mass Required:</b>\nTotal {mass} reports (2-3 IDs se)\n\n"
    
    if reasons:
        output += f"🔍 <b>Why this method?</b>\n"
        output += "• " + "\n• ".join(reasons) + "\n\n"
        
    output += f"💡 <b>Note:</b> {note}"

    return output

# ================== BOT LISTENER ==================
def telegram_listener():
    print("[*] Deep Analyzer Bot Started...")
    last_id = 0
    
    while True:
        try:
            res = requests.get(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?offset={last_id + 1}&timeout=30", timeout=35)
            if res.status_code != 200:
                time.sleep(2)
                continue
                
            data = res.json()
            for upd in data.get("result", []):
                last_id = upd["update_id"]
                msg = upd.get("message")
                if not msg or "text" not in msg: continue
                
                chat_id = msg["chat"]["id"]
                text = msg["text"].strip()
                
                if text == "/start":
                    tg_send(chat_id, "🔥 <b>Deep Analyzer Bot</b>\n\nMujhe Instagram link bhejo. Mai profile ke andar jaa kar (Bio, DP, Stats) sab check karunga aur ekdum perfect custom math banaunga.")
                    
                elif "instagram.com" in text:
                    match = re.search(r'(?:https?://)?(?:www\.)?instagram\.com/([a-zA-Z0-9._]+)', text)
                    if match:
                        username = match.group(1)
                        tg_send(chat_id, f"🕵️‍♂️ <b>Deep Scanning</b> @{username} ...\n(Checking Bio, DP, Stats & Violations)")
                        
                        profile_data, error = deep_analyze_profile(username)
                        
                        if error:
                            tg_send(chat_id, error)
                        else:
                            math_report = generate_smart_math(username, profile_data)
                            tg_send(chat_id, math_report)
                    else:
                        tg_send(chat_id, "❌ Invalid URL format.")
                        
        except Exception as e:
            time.sleep(1)

if __name__ == "__main__":
    telegram_listener()