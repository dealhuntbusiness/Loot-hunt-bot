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
