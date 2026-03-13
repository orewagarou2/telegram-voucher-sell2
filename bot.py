import telebot
import time
import threading
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8706185544:AAFSr1axvbSCZWK8R5WXwlqr1m7u3_YOxAg"

bot = telebot.TeleBot(TOKEN)

user_pack = {}
waiting_utr = {}

# Voucher codes
vouchers = {
    "v500": "SVI08UWYEOQ7OQ",
    "v1000": "SVCZHJAGLHQGI",
    "v2000": "SVDHYOPBAH7H",
    "v4000": "SVHIJAOKAPG6BA"
}

# ================= START =================

@bot.message_handler(commands=['start'])
def start(message):

    name = message.from_user.first_name

    text = f"""
👋 *Welcome {name}*

🎉 Welcome to our *SheinVoucherVoult*

Best Price Guaranted buy vouchers Now.

Choose an option below to continue.
"""

    markup = InlineKeyboardMarkup(row_width=2)

    btn1 = InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy")
    btn2 = InlineKeyboardButton("ℹ️ How It Works", callback_data="info")

    markup.add(btn1, btn2)

    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=markup
    )

# ================= INFO =================

@bot.callback_query_handler(func=lambda call: call.data == "info")
def info(call):

    bot.answer_callback_query(call.id)

    text = """
📌 *How to Buy Voucher*

1️⃣ Select Your Voucher  
2️⃣ Pay using QR code  
3️⃣ Click *Check Verification*  
4️⃣ Send your UTR number  

⏳ Verification takes *3-4 minutes*

After verification you will receive your voucher automatically.
"""

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Back", callback_data="back"))

    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup
    )

# ================= BACK =================

@bot.callback_query_handler(func=lambda call: call.data == "back")
def back(call):

    bot.answer_callback_query(call.id)

    name = call.from_user.first_name

    text = f"""
👋 *Welcome {name}*

🎉 Welcome to our *Voucher Store*

Choose an option below.
"""

    markup = InlineKeyboardMarkup(row_width=2)

    btn1 = InlineKeyboardButton("🛒 Buy Voucher", callback_data="buy")
    btn2 = InlineKeyboardButton("ℹ️ How It Works", callback_data="info")

    markup.add(btn1, btn2)

    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup
    )

# ================= BUY MENU =================

@bot.callback_query_handler(func=lambda call: call.data == "buy")
def buy(call):

    bot.answer_callback_query(call.id)

    text = """
🛒 *Available Voucher Packs*

Choose your voucher pack below.
"""

    markup = InlineKeyboardMarkup(row_width=1)

    markup.add(
        InlineKeyboardButton("💰 500 → 500 (₹10)", callback_data="v500"),
        InlineKeyboardButton("💰 1000 → 1000 (₹80)", callback_data="v1000"),
        InlineKeyboardButton("💰 2000 → 2000 (₹150)", callback_data="v2000"),
        InlineKeyboardButton("💰 4000 → 4000 (₹300)", callback_data="v4000"),
        InlineKeyboardButton("⬅️ Back", callback_data="back")
    )

    bot.edit_message_text(
        text,
        call.message.chat.id,
        call.message.message_id,
        parse_mode="Markdown",
        reply_markup=markup
    )

# ================= PAYMENT =================

@bot.callback_query_handler(func=lambda call: call.data in ["v500","v1000","v2000","v4000"])
def payment(call):

    bot.answer_callback_query(call.id)

    user_pack[call.from_user.id] = call.data

    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("✅ Check Verification", callback_data="verify")
    )

    bot.send_photo(
        call.message.chat.id,
        open("qr.png","rb"),
        caption="""
💳 *Payment Instructions*

1️⃣ Pay using this QR code  
2️⃣ After payment click *Check Verification*  
3️⃣ Send your *UTR number*

⏳ Verification takes 3-4 minutes.
""",
        parse_mode="Markdown",
        reply_markup=markup
    )

# ================= VERIFY =================

@bot.callback_query_handler(func=lambda call: call.data == "verify")
def verify(call):

    bot.answer_callback_query(call.id)

    waiting_utr[call.from_user.id] = True

    bot.send_message(
        call.message.chat.id,
        "📩 *Send your UTR number to start verification*",
        parse_mode="Markdown"
    )

# ================= RECEIVE UTR =================

@bot.message_handler(func=lambda m: m.from_user.id in waiting_utr)
def get_utr(message):

    user_id = message.from_user.id
    pack = user_pack.get(user_id)

    bot.send_message(
        message.chat.id,
        "⏳ *Verification pending*\n\nThis may take *3-4 minutes*.",
        parse_mode="Markdown"
    )

    waiting_utr.pop(user_id)

    threading.Thread(
        target=send_voucher_after_delay,
        args=(user_id,pack)
    ).start()

# ================= SEND VOUCHER =================

def send_voucher_after_delay(user_id, pack):

    time.sleep(240)

    code = vouchers.get(pack)

    bot.send_message(
        user_id,
        f"""
✅ *Payment Verified*

🎁 *Your Voucher Code*

`{code}`

⚠️ If voucher shows redeemed, try again after 5 minutes.
""",
        parse_mode="Markdown"
    )

print("Bot Running...")
bot.infinity_polling()