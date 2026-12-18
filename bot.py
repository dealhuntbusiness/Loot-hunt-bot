import os
import logging
import random
import threading
import time
from datetime import datetime
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN")
ADMIN_ID = 7651985803
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")
GROUP_ID = os.environ.get("GROUP_ID", "")
AFFILIATE_TAG = os.environ.get("AFFILIATE_TAG", "earnKaro")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "Loot Hunt Bot is Live 24x7!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

CATEGORIES = {
    "amazon": "🛒 Amazon",
    "flipkart": "🛍️ Flipkart",
    "myntra": "👗 Myntra",
    "ajio": "👔 Ajio",
    "meesho": "🛒 Meesho",
    "nykaa": "💄 Nykaa",
    "tatacliq": "👕 Tata Cliq",
    "jiomart": "🥦 JioMart",
    "croma": "📺 Croma",
    "reliance": "📱 Reliance Digital",
    "snapdeal": "🛒 Snapdeal",
    "blinkit": "⚡ Blinkit",
}

DEALS = {
    "amazon": [
        {"name": "Noise Smartwatch", "price": 1499, "old_price": 4999, "photo": "https://m.media-amazon.com/images/I/61XvYbLC8ML._SL1500_.jpg", "link": "https://www.amazon.in/dp/B0CXYZ", "is_expired": False},
    ],
    "flipkart": [
        {"name": "Puma T-Shirt", "price": 599, "old_price": 1499, "photo": "https://rukminim2.flixcart.com/image/832/832/xif0q/t-shirt/sample.jpg", "link": "https://www.flipkart.com/item/p/sample", "is_expired": False},
    ],
    "myntra": [],
    "ajio": [],
    "meesho": [],
    "nykaa": [],
    "tatacliq": [],
    "jiomart": [],
    "croma": [],
    "reliance": [],
    "snapdeal": [],
    "blinkit": [],
}

SENT_DEALS = set()
CLICKS = {}
BOT_STOPPED = False

# ===== PART 2 - DEAL FORMAT + BUTTONS =====

def make_affiliate_link(link):
    if "amazon" in link:
        return link + f"?tag={AFFILIATE_TAG}"
    return link

def format_deal(deal, store_name):
    off = int((1 - deal["price"]/deal["old_price"])*100)
    text = f"🔥 *{deal['name']}*\n\n"
    text += f"🏪 Store: {store_name}\n"
    text += f"💰 Price: ₹{deal['price']}  ~~₹{deal['old_price']}~~\n"
    text += f"📉 Discount: {off}% OFF\n\n"
    text += f"⚠️ _Affiliate Link hai, kharidne par hume thoda commission milega, tera price same rahega._"
    return text

def main_menu_keyboard():
    buttons = []
    row = []
    for key, name in CATEGORIES.items():
        row.append(InlineKeyboardButton(name, callback_data=f"cat_{key}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔥 Aaj ki Loot", callback_data="today_loot")])
    buttons.append([InlineKeyboardButton("📊 My Stats", callback_data="my_stats")])
    return InlineKeyboardMarkup(buttons)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "👋 *Welcome to Loot Hunt!*\n\nSabse sasti deals ek jagah 👇\nCategory choose kar:"
    if update.message:
        await update.message.reply_text(text, reply_markup=main_menu_keyboard(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=main_menu_keyboard(), parse_mode="Markdown")

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    cat = query.data.replace("cat_", "")
    store_name = CATEGORIES.get(cat, cat)
    deals = [d for d in DEALS.get(cat, []) if not d.get("is_expired")]
    if not deals:
        await query.edit_message_text(f"😅 {store_name} me abhi koi deal nahi hai, thodi der baad check kar.", reply_markup=main_menu_keyboard())
        return
    deal = random.choice(deals)
    key = f"{cat}_{deal['name']}"
    if key in SENT_DEALS:
        for d in deals:
            if f"{cat}_{d['name']}" not in SENT_DEALS:
                deal = d
                key = f"{cat}_{d['name']}"
                break
    SENT_DEALS.add(key)
    link = make_affiliate_link(deal["link"])
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Buy Now", url=link)],
        [InlineKeyboardButton("⬅️ Back", callback_data="back_menu")]
    ])
    try:
        await query.message.reply_photo(photo=deal["photo"], caption=format_deal(deal, store_name), reply_markup=keyboard, parse_mode="Markdown")
    except:
        await query.message.reply_text(format_deal(deal, store_name) + f"\n\n🔗 Link: {link}", reply_markup=keyboard, parse_mode="Markdown")

# ===== PART 3 - HANDLERS + AUTO POSTING + MAIN =====

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.data == "back_menu":
        await start(update, context)
    elif query.data == "today_loot":
        await query.answer()
        await query.message.reply_text("🔥 Aaj ki Loot - Neeche category se deal dekh le!", reply_markup=main_menu_keyboard())
    elif query.data == "my_stats":
        await query.answer()
        await query.message.reply_text(f"📊 Stats:\nBheji gayi deals: {len(SENT_DEALS)}\nTotal Clicks: {sum(CLICKS.values())}", reply_markup=main_menu_keyboard())
    elif query.data.startswith("cat_"):
        await show_category(update, context)

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Tu admin nahi hai bhai")
        return
    await update.message.reply_text(f"👑 Admin Panel\nDeals bheji: {len(SENT_DEALS)}\nBot Status: {'STOPPED' if BOT_STOPPED else 'RUNNING'}\n\n/stop - Bot rokne ke liye\n/start_bot - Bot chalane ke liye")

async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global BOT_STOPPED
    if update.effective_user.id != ADMIN_ID:
        return
    BOT_STOPPED = True
    await update.message.reply_text("🛑 Bot rok diya gaya - Emergency Stop ON")

async def start_bot_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global BOT_STOPPED
    if update.effective_user.id != ADMIN_ID:
        return
    BOT_STOPPED = False
    await update.message.reply_text("✅ Bot fir se chalu ho gaya")

async def auto_post_job(context: ContextTypes.DEFAULT_TYPE):
    # Festival me jyada, normal me kam - abhi simple rakha hai
    if BOT_STOPPED:
        return
    # Yahan baad me Channel me auto deal jayegi
    print(f"Auto check: {datetime.now()} - Bot Running")

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin", admin_cmd))
    application.add_handler(CommandHandler("stop", stop_cmd))
    application.add_handler(CommandHandler("start_bot", start_bot_cmd))
    application.add_handler(CallbackQueryHandler(button_handler))
    # Har 1 ghante me auto check
    application.job_queue.run_repeating(auto_post_job, interval=3600, first=10)
    print("Loot Hunt Bot Started...")
    application.run_polling()

if __name__ == "__main__":
    main()
