import asyncio
import aiohttp
import re
import html
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional, Set
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, CopyTextButton
from telegram.error import RetryAfter
from telegram.ext import Application, CommandHandler, ContextTypes
from colorama import init, Fore, Style

init(autoreset=True)

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_KEY = os.environ["API_KEY"]
BASE_URL = "https://thirdwave.im/api/v1/traffic"
WEB_URL = "https://thirdwave.im"
GROUP_CHAT_ID = "-1003986732668"
ADMIN_ID = 1047760474
DELETE_AFTER_SECONDS = 24 * 60 * 60

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

COUNTRY_CODES = {
    "+62": "🇮🇩 INDONESIA",
    "+1": "🇺🇸 USA",
    "+44": "🇬🇧 UNITED KINGDOM",
    "+91": "🇮🇳 INDIA",
    "+81": "🇯🇵 JAPAN",
    "+49": "🇩🇪 GERMANY",
    "+33": "🇫🇷 FRANCE",
    "+39": "🇮🇹 ITALY",
    "+61": "🇦🇺 AUSTRALIA",
    "+55": "🇧🇷 BRAZIL",
    "+86": "🇨🇳 CHINA",
    "+82": "🇰🇷 KOREA",
    "+7": "🇷🇺 RUSSIA",
    "+52": "🇲🇽 MEXICO",
    "+34": "🇪🇸 SPAIN",
    "+63": "🇵🇭 PHILIPPINES",
    "+60": "🇲🇾 MALAYSIA",
    "+66": "🇹🇭 THAILAND",
    "+84": "🇻🇳 VIETNAM",
    "+971": "🇦🇪 UAE",
    "+966": "🇸🇦 SAUDI ARABIA",
    "+20": "🇪🇬 EGYPT",
    "+234": "🇳🇬 NIGERIA",
    "+27": "🇿🇦 SOUTH AFRICA",
    "+54": "🇦🇷 ARGENTINA",
    "+56": "🇨🇱 CHILE",
    "+57": "🇨🇴 COLOMBIA",
    "+51": "🇵🇪 PERU",
    "+598": "🇺🇾 URUGUAY",
    "+595": "🇵🇾 PARAGUAY",
    "+591": "🇧🇴 BOLIVIA",
    "+593": "🇪🇨 ECUADOR",
    "+58": "🇻🇪 VENEZUELA",
    "+507": "🇵🇦 PANAMA",
    "+506": "🇨🇷 COSTA RICA",
    "+503": "🇸🇻 EL SALVADOR",
    "+502": "🇬🇹 GUATEMALA",
    "+504": "🇭🇳 HONDURAS",
    "+505": "🇳🇮 NICARAGUA",
    "+30": "🇬🇷 GREECE",
    "+31": "🇳🇱 NETHERLANDS",
    "+32": "🇧🇪 BELGIUM",
    "+36": "🇭🇺 HUNGARY",
    "+40": "🇷🇴 ROMANIA",
    "+41": "🇨🇭 SWITZERLAND",
    "+43": "🇦🇹 AUSTRIA",
    "+45": "🇩🇰 DENMARK",
    "+46": "🇸🇪 SWEDEN",
    "+47": "🇳🇴 NORWAY",
    "+48": "🇵🇱 POLAND",
    "+351": "🇵🇹 PORTUGAL",
    "+353": "🇮🇪 IRELAND",
    "+354": "🇮🇸 ICELAND",
    "+356": "🇲🇹 MALTA",
    "+357": "🇨🇾 CYPRUS",
    "+358": "🇫🇮 FINLAND",
    "+359": "🇧🇬 BULGARIA",
    "+370": "🇱🇹 LITHUANIA",
    "+371": "🇱🇻 LATVIA",
    "+372": "🇪🇪 ESTONIA",
    "+373": "🇲🇩 MOLDOVA",
    "+374": "🇦🇲 ARMENIA",
    "+375": "🇧🇾 BELARUS",
    "+376": "🇦🇩 ANDORRA",
    "+377": "🇲🇨 MONACO",
    "+378": "🇸🇲 SAN MARINO",
    "+379": "🇻🇦 VATICAN",
    "+380": "🇺🇦 UKRAINE",
    "+381": "🇷🇸 SERBIA",
    "+382": "🇲🇪 MONTENEGRO",
    "+383": "🇽🇰 KOSOVO",
    "+385": "🇭🇷 CROATIA",
    "+386": "🇸🇮 SLOVENIA",
    "+387": "🇧🇦 BOSNIA",
    "+389": "🇲🇰 MACEDONIA",
    "+420": "🇨🇿 CZECHIA",
    "+421": "🇸🇰 SLOVAKIA",
    "+423": "🇱🇮 LIECHTENSTEIN",
    "+500": "🇫🇰 FALKLAND",
    "+501": "🇧🇿 BELIZE",
    "+502": "🇬🇹 GUATEMALA",
    "+503": "🇸🇻 EL SALVADOR",
    "+504": "🇭🇳 HONDURAS",
    "+505": "🇳🇮 NICARAGUA",
    "+506": "🇨🇷 COSTA RICA",
    "+507": "🇵🇦 PANAMA",
    "+508": "🇵🇲 SAINT PIERRE",
    "+509": "🇭🇹 HAITI",
    "+590": "🇬🇵 GUADELOUPE",
    "+591": "🇧🇴 BOLIVIA",
    "+592": "🇬🇾 GUYANA",
    "+593": "🇪🇨 ECUADOR",
    "+594": "🇬🇫 FRENCH GUIANA",
    "+595": "🇵🇾 PARAGUAY",
    "+596": "🇲🇶 MARTINIQUE",
    "+597": "🇸🇷 SURINAME",
    "+598": "🇺🇾 URUGUAY",
    "+599": "🇨🇼 CURACAO",
    "+852": "🇭🇰 HONG KONG",
    "+853": "🇲🇴 MACAU",
    "+855": "🇰🇭 CAMBODIA",
    "+856": "🇱🇦 LAOS",
    "+880": "🇧🇩 BANGLADESH",
    "+886": "🇹🇼 TAIWAN",
    "+90": "🇹🇷 TURKEY",
    "+92": "🇵🇰 PAKISTAN",
    "+93": "🇦🇫 AFGHANISTAN",
    "+94": "🇱🇰 SRI LANKA",
    "+95": "🇲🇲 MYANMAR",
    "+98": "🇮🇷 IRAN",
    "+211": "🇸🇸 SOUTH SUDAN",
    "+212": "🇲🇦 MOROCCO",
    "+213": "🇩🇿 ALGERIA",
    "+216": "🇹🇳 TUNISIA",
    "+218": "🇱🇾 LIBYA",
    "+220": "🇬🇲 GAMBIA",
    "+221": "🇸🇳 SENEGAL",
    "+222": "🇲🇷 MAURITANIA",
    "+223": "🇲🇱 MALI",
    "+224": "🇬🇳 GUINEA",
    "+225": "🇨🇮 COTE D'IVOIRE",
    "+226": "🇧🇫 BURKINA FASO",
    "+227": "🇳🇪 NIGER",
    "+228": "🇹🇬 TOGO",
    "+229": "🇧🇯 BENIN",
    "+230": "🇲🇺 MAURITIUS",
    "+231": "🇱🇷 LIBERIA",
    "+232": "🇸🇱 SIERRA LEONE",
    "+233": "🇬🇭 GHANA",
    "+234": "🇳🇬 NIGERIA",
    "+235": "🇹🇩 CHAD",
    "+236": "🇨🇫 CENTRAL AFRICAN",
    "+237": "🇨🇲 CAMEROON",
    "+238": "🇨🇻 CAPE VERDE",
    "+239": "🇸🇹 SAO TOME",
    "+240": "🇬🇶 EQUATORIAL GUINEA",
    "+241": "🇬🇦 GABON",
    "+242": "🇨🇬 CONGO",
    "+243": "🇨🇩 DRC",
    "+244": "🇦🇴 ANGOLA",
    "+245": "🇬🇼 GUINEA-BISSAU",
    "+246": "🇮🇴 DIEGO GARCIA",
    "+247": "🇦🇨 ASCENSION",
    "+248": "🇸🇨 SEYCHELLES",
    "+249": "🇸🇩 SUDAN",
    "+250": "🇷🇼 RWANDA",
    "+251": "🇪🇹 ETHIOPIA",
    "+252": "🇸🇴 SOMALIA",
    "+253": "🇩🇯 DJIBOUTI",
    "+254": "🇰🇪 KENYA",
    "+255": "🇹🇿 TANZANIA",
    "+256": "🇺🇬 UGANDA",
    "+257": "🇧🇮 BURUNDI",
    "+258": "🇲🇿 MOZAMBIQUE",
    "+260": "🇿🇲 ZAMBIA",
    "+261": "🇲🇬 MADAGASCAR",
    "+262": "🇷🇪 REUNION",
    "+263": "🇿🇼 ZIMBABWE",
    "+264": "🇳🇦 NAMIBIA",
    "+265": "🇲🇼 MALAWI",
    "+266": "🇱🇸 LESOTHO",
    "+267": "🇧🇼 BOTSWANA",
    "+268": "🇸🇿 ESWATINI",
    "+269": "🇰🇲 COMOROS",
    "+290": "🇸🇭 SAINT HELENA",
    "+291": "🇪🇷 ERITREA",
    "+297": "🇦🇼 ARUBA",
    "+298": "🇫🇴 FAROE",
    "+299": "🇬🇱 GREENLAND",
    "+350": "🇬🇮 GIBRALTAR",
    "+352": "🇱🇺 LUXEMBOURG",
    "+355": "🇦🇱 ALBANIA",
    "+856": "🇱🇦 LAOS",
    "+961": "🇱🇧 LEBANON",
    "+962": "🇯🇴 JORDAN",
    "+963": "🇸🇾 SYRIA",
    "+964": "🇮🇶 IRAQ",
    "+965": "🇰🇼 KUWAIT",
    "+966": "🇸🇦 SAUDI ARABIA",
    "+967": "🇾🇪 YEMEN",
    "+968": "🇴🇲 OMAN",
    "+970": "🇵🇸 PALESTINE",
    "+971": "🇦🇪 UAE",
    "+972": "🇮🇱 ISRAEL",
    "+973": "🇧🇭 BAHRAIN",
    "+974": "🇶🇦 QATAR",
    "+975": "🇧🇹 BHUTAN",
    "+976": "🇲🇳 MONGOLIA",
    "+977": "🇳🇵 NEPAL",
    "+992": "🇹🇯 TAJIKISTAN",
    "+993": "🇹🇲 TURKMENISTAN",
    "+994": "🇦🇿 AZERBAIJAN",
    "+995": "🇬🇪 GEORGIA",
    "+996": "🇰🇬 KYRGYZSTAN",
    "+998": "🇺🇿 UZBEKISTAN",
    "+64": "🇳🇿 NEW ZEALAND",
    "+65": "🇸🇬 SINGAPORE",
    "+67": "🇹🇱 TIMOR-LESTE",
    "+680": "🇵🇼 PALAU",
    "+681": "🇼🇫 WALLIS AND FUTUNA",
    "+682": "🇨🇰 COOK ISLANDS",
    "+683": "🇳🇺 NIUE",
    "+685": "🇼🇸 SAMOA",
    "+686": "🇰🇮 KIRIBATI",
    "+687": "🇳🇨 NEW CALEDONIA",
    "+688": "🇹🇻 TUVALU",
    "+689": "🇵🇫 FRENCH POLYNESIA",
    "+690": "🇹🇰 TOKELAU",
    "+691": "🇫🇲 MICRONESIA",
    "+692": "🇲🇭 MARSHALL ISLANDS",
    "+800": "🇺🇳 INTERNATIONAL FREEPHONE",
    "+808": "🇺🇳 SHARED COST SERVICES",
    "+850": "🇰🇵 NORTH KOREA",
    "+870": "🇺🇳 INMARSAT",
    "+878": "🇺🇳 UNIVERSAL PERSONAL TELECOMMUNICATIONS",
    "+879": "🇺🇳 RESERVED",
    "+881": "🇺🇳 GLOBAL MOBILE SATELLITE",
    "+882": "🇺🇳 INTERNATIONAL NETWORKS",
    "+883": "🇺🇳 INTERNATIONAL NETWORKS",
    "+887": "🇺🇳 INTERNATIONAL NETWORKS",
    "+888": "🇺🇳 INTERNATIONAL NETWORKS",
    "+889": "🇺🇳 INTERNATIONAL NETWORKS",
    "+890": "🇺🇳 INTERNATIONAL NETWORKS",
    "+891": "🇺🇳 INTERNATIONAL NETWORKS",
    "+892": "🇺🇳 INTERNATIONAL NETWORKS",
    "+893": "🇺🇳 INTERNATIONAL NETWORKS",
    "+894": "🇺🇳 INTERNATIONAL NETWORKS",
    "+895": "🇺🇳 INTERNATIONAL NETWORKS",
    "+896": "🇺🇳 INTERNATIONAL NETWORKS",
    "+897": "🇺🇳 INTERNATIONAL NETWORKS",
    "+898": "🇺🇳 INTERNATIONAL NETWORKS",
    "+899": "🇺🇳 INTERNATIONAL NETWORKS",
    "+960": "🇲🇻 MALDIVES",
    "+961": "🇱🇧 LEBANON",
    "+962": "🇯🇴 JORDAN",
    "+963": "🇸🇾 SYRIA",
    "+964": "🇮🇶 IRAQ",
    "+965": "🇰🇼 KUWAIT",
    "+966": "🇸🇦 SAUDI ARABIA",
    "+967": "🇾🇪 YEMEN",
    "+968": "🇴🇲 OMAN",
    "+970": "🇵🇸 PALESTINE",
    "+971": "🇦🇪 UAE",
    "+972": "🇮🇱 ISRAEL",
    "+973": "🇧🇭 BAHRAIN",
    "+974": "🇶🇦 QATAR",
    "+975": "🇧🇹 BHUTAN",
    "+976": "🇲🇳 MONGOLIA",
    "+977": "🇳🇵 NEPAL",
    "+978": "🇺🇳 INTERNATIONAL FREEPHONE",
    "+979": "🇺🇳 INTERNATIONAL PREMIUM RATE",
    "+990": "🇺🇳 INTERNATIONAL FREEPHONE",
    "+991": "🇺🇳 INTERNATIONAL NETWORKS",
    "+992": "🇹🇯 TAJIKISTAN",
    "+993": "🇹🇲 TURKMENISTAN",
    "+994": "🇦🇿 AZERBAIJAN",
    "+995": "🇬🇪 GEORGIA",
    "+996": "🇰🇬 KYRGYZSTAN",
    "+998": "🇺🇿 UZBEKISTAN",
}

subscribers = set()
seen_messages = set()
message_cache = []
is_running = True

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    clear_screen()
    banner = f"""
{Fore.CYAN}{'═'*60}
{Fore.YELLOW}  ███████  ██     ██  ██  ████████  ███████  ██   ██  ███████  ██   ██
{Fore.YELLOW}  ██       ██     ██  ██     ██     ██       ██   ██  ██       ██  ██
{Fore.YELLOW}  ███████  ██     ██  ██     ██     ███████  ███████  ███████  █████
{Fore.YELLOW}       ██  ██     ██  ██     ██     ██       ██   ██       ██  ██  ██
{Fore.YELLOW}  ███████  ████████  ██     ██     ███████  ██   ██  ███████  ██   ██
{Fore.CYAN}{'═'*60}
{Fore.GREEN}  ANNAS NOOB - OTP MONITOR v4.0 - LIVE SMS TRACKER
{Fore.CYAN}{'═'*60}
{Fore.WHITE}  API Endpoint : {BASE_URL}
{Fore.WHITE}  Web Live     : {WEB_URL}
{Fore.WHITE}  Group Target : {GROUP_CHAT_ID}
{Fore.WHITE}  Subscribers  : {len(subscribers)}
{Fore.CYAN}{'═'*60}
{Fore.MAGENTA}  STATUS : {Fore.GREEN}RUNNING {Fore.MAGENTA}• {Fore.CYAN}PRESS CTRL+C TO STOP
{Fore.CYAN}{'═'*60}
"""
    print(banner)

def format_phone_number(number):
    if not number.startswith('+'):
        return number
    match = re.match(r'\+(\d{1,4})(\d+)', number)
    if match:
        code = match.group(1)
        rest = match.group(2)
        if len(rest) > 4:
            rest = rest[:4] + ' ' + rest[4:]
        return f"+{code} {rest}"
    return number

def mask_number(number):
    if not number:
        return ""
    if len(number) <= 6:
        return number
    prefix = number[:4]
    last4 = number[-4:]
    return f"{prefix}xxxx{last4}"

def get_country_from_msg(msg):
    if 'country' in msg and msg['country']:
        return msg['country']
    number = msg.get('number', '')
    if not number:
        return "🌍"
    plus = number if number.startswith("+") else "+" + number
    for n in range(4, 0, -1):
        code = plus[:n + 1]
        if code in COUNTRY_CODES:
            return COUNTRY_CODES[code]
    return f"🌍 {plus[:4]}"

def detect_sender(text):
    lower = text.lower()
    if "whatsapp" in lower:
        return "💬 WhatsApp"
    elif "telegram" in lower:
        return "✈️ Telegram"
    elif "verification" in lower or "verify" in lower:
        return "🔐 Verifikasi"
    elif "otp" in lower:
        return "🔑 OTP"
    elif "code" in lower:
        return "📋 Kode Verifikasi"
    elif "login" in lower:
        return "🔓 Login"
    elif "reset" in lower or "password" in lower:
        return "🔄 Reset Password"
    elif "bank" in lower or "transfer" in lower:
        return "🏦 Banking"
    else:
        return "📱 SMS"

def print_message_console(msg):
    number = msg.get("number", "")
    text = msg.get("sms", "")
    received_at = msg.get("received_at", "")
    try:
        dt = datetime.fromisoformat(received_at.replace("Z", "+00:00"))
        waktu = dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        waktu = received_at

    country = get_country_from_msg(msg)
    sender = detect_sender(text)
    display_number = format_phone_number(number)
    display_number = mask_number(display_number)

    print(f"""
{Fore.CYAN}  ┌{'─'*56}┐
  │ {Fore.YELLOW}🔥 ANNAS NOOB - OTP MASUK 🔥 {Fore.CYAN}│
  ├{'─'*56}┤
  │ {Fore.WHITE}⏰ Waktu      : {Fore.GREEN}{waktu}{Fore.CYAN} │
  │ {Fore.WHITE}🌏 Negara     : {Fore.GREEN}{country}{Fore.CYAN} │
  │ {Fore.WHITE}📨 Pengirim   : {Fore.GREEN}{sender}{Fore.CYAN} │
  │ {Fore.WHITE}📞 Nomor      : {Fore.GREEN}{display_number}{Fore.CYAN} │
  │ {Fore.WHITE}✅ Status     : {Fore.GREEN}SUCCESS / MASUK ✅{Fore.CYAN} │
  ├{'─'*56}┤
  │ {Fore.WHITE}💬 Pesan      : {Fore.CYAN}{text[:80]}{'...' if len(text)>80 else ''}{Fore.CYAN} │
  └{'─'*56}┘
""")

MASK_TAG = "•••"

def extract_otp(text):
    m = re.search(r"\b\d{3}[- ]\d{3}\b", text) or re.search(r"\b\d{4,8}\b", text)
    return m.group(0).replace(" ", "-") if m else ""

def sender_icon(msg):
    name = f"{msg.get('sender_id', '')} {msg.get('sms', '')}".lower()
    if "whatsapp" in name:
        return "🟢"
    if "telegram" in name:
        return "✈️"
    return "📩"

def format_telegram_message(msg):
    number = msg.get("number", "")
    text = msg.get("sms", "")
    digits = re.sub(r"\D", "", number)
    masked = f"+{digits[:4]}{MASK_TAG}{digits[-4:]}" if len(digits) > 8 else f"+{digits}"
    country = get_country_from_msg(msg)
    prefix = re.sub(r"\D", "", (msg.get("range_template") or "").split("X")[0]) or digits[:6]
    sender = html.escape(str(msg.get("sender_id") or detect_sender(text)))

    message = (
        f"{country}\n"
        f"<b>{html.escape(masked)}</b> ✱\n"
        f"{sender} {sender_icon(msg)}\n"
        f"\n"
        f"Prefix : <code>{html.escape(prefix)}</code>"
    )

    rows = []
    otp = extract_otp(text)
    if otp:
        rows.append([InlineKeyboardButton(f"🔓 {otp}", copy_text=CopyTextButton(text=otp), style="success")])
    return message, InlineKeyboardMarkup(rows)

async def delete_message_after_delay(app, chat_id, message_id, delay):
    await asyncio.sleep(delay)
    try:
        await app.bot.delete_message(chat_id=chat_id, message_id=message_id)
    except Exception as e:
        logger.error(f"Delete error: {e}")

async def fetch_messages():
    headers = {"Accept": "application/json"}
    params = {"api_key": API_KEY, "limit": 100}
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(BASE_URL, headers=headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("items", [])
                elif resp.status == 429:
                    retry_after = resp.headers.get("Retry-After", 60)
                    logger.warning(f"Rate limit exceeded, waiting {retry_after}s")
                    await asyncio.sleep(int(retry_after))
                    return []
                else:
                    logger.error(f"API error: {resp.status}")
                    return []
        except Exception as e:
            logger.error(f"Fetch error: {e}")
            return []

async def poll_messages(app):
    global seen_messages, message_cache, is_running
    consecutive_errors = 0
    first_run = True

    while is_running:
        try:
            messages = await fetch_messages()
            consecutive_errors = 0

            if first_run:
                # Mark the API's existing backlog as seen so a restart does not re-post it
                # (that burst hit Telegram flood control).
                first_run = False
                if messages:
                    for msg in messages:
                        seen_messages.add(f"{msg.get('received_at', '')}|{msg.get('number', '')}|{msg.get('sms', '')[:50]}")
                await asyncio.sleep(12)
                continue

            if messages:
                new_messages = []
                for msg in messages:
                    msg_id = f"{msg.get('received_at', '')}|{msg.get('number', '')}|{msg.get('sms', '')[:50]}"
                    if msg_id not in seen_messages:
                        seen_messages.add(msg_id)
                        new_messages.append(msg)

                if new_messages:
                    new_messages.sort(key=lambda x: x.get("received_at", ""))
                    for msg in new_messages:
                        print_message_console(msg)
                        formatted, markup = format_telegram_message(msg)

                        try:
                            try:
                                sent_msg = await app.bot.send_message(chat_id=GROUP_CHAT_ID, text=formatted, parse_mode="HTML", reply_markup=markup)
                            except RetryAfter as e:
                                await asyncio.sleep(e.retry_after + 1)
                                sent_msg = await app.bot.send_message(chat_id=GROUP_CHAT_ID, text=formatted, parse_mode="HTML", reply_markup=markup)
                            asyncio.create_task(delete_message_after_delay(app, GROUP_CHAT_ID, sent_msg.message_id, DELETE_AFTER_SECONDS))
                        except Exception as e:
                            logger.error(f"Send to group error: {e}")

                        for chat_id in list(subscribers):
                            try:
                                await app.bot.send_message(chat_id=chat_id, text=formatted, parse_mode="HTML", reply_markup=markup)
                            except Exception as e:
                                logger.error(f"Send error to {chat_id}: {e}")

                        message_cache.append(msg)
                        if len(message_cache) > 500:
                            message_cache = message_cache[-500:]

            await asyncio.sleep(12)
        except Exception as e:
            consecutive_errors += 1
            logger.error(f"Poll error: {e}")
            if consecutive_errors > 5:
                await asyncio.sleep(60)
            else:
                await asyncio.sleep(5)

async def start(update, context):
    chat_id = update.effective_chat.id
    if chat_id not in subscribers:
        subscribers.add(chat_id)
    keyboard = [[InlineKeyboardButton("🔥 Klik untuk cek OTP di grup 🔥", url="https://t.me/otpkinbk")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    welcome_text = (
        "<b>🔥 ANNAS NOOB OTP MONITOR 🔥</b>\n\n"
        "Selamat datang di bot pemantau OTP paling keren!\n"
        "📡 Semua OTP yang masuk akan langsung dikirim ke grup.\n"
        "🔔 Klik tombol di bawah untuk bergabung dan melihat OTP secara real-time.\n"
        "⚡ Jangan sampai ketinggalan kode verifikasi penting!\n"
        "🚀 Bot ini berjalan 24/7 tanpa henti."
    )
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='HTML')

async def help_command(update, context):
    text = (
        "🤖 Bantuan Bot ANNAS NOOB OTP\n"
        "============================\n"
        "/start - Tampilkan link grup OTP\n"
        "/help - Bantuan ini"
    )
    await update.message.reply_text(text)

async def broadcast(update, context):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Anda bukan admin!")
        return

    if not context.args:
        await update.message.reply_text("Gunakan: /broadcast <pesan>")
        return

    message = " ".join(context.args)
    sent = 0
    for chat_id in list(subscribers):
        try:
            await context.bot.send_message(chat_id=chat_id, text=f"📢 PENGUMUMAN DARI ADMIN\n\n{message}")
            sent += 1
            await asyncio.sleep(0.5)
        except:
            pass

    await update.message.reply_text(f"✅ Pesan terkirim ke {sent} subscriber.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("broadcast", broadcast))

    print_banner()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.create_task(poll_messages(app))
        app.run_polling()
    except KeyboardInterrupt:
        global is_running
        is_running = False
        print(f"\n{Fore.YELLOW}Bot dimatikan...")
    finally:
        loop.close()

if __name__ == "__main__":
    main()
