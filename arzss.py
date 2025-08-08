from telegram import Bot, Update
from telegram.ext import Updater, CommandHandler, CallbackContext
import requests
from apscheduler.schedulers.background import BackgroundScheduler

# اطلاعات کانال و بات
TOKEN = "8092385593:AAEK_e4X7thmmlLDDBLhyiA_wLDxVmpKmNE"
CHANNEL_USERNAME = "@ArzssOn"

bot = Bot(token=TOKEN)

# گرفتن قیمت‌ها از tgju.org
def get_prices():
    url = "https://api.accessban.com/v1/market/indicator"
    response = requests.get(url)
    data = response.json()["results"]

    prices = {
        "دلار": data["price_dollar_rl"]["p"],
        "یورو": data["price_eur"]["p"],
        "لیر": data["price_try"]["p"],
        "بیت‌کوین": data["crypto_bitcoin"]["p"],
        "اتریوم": data["crypto_ethereum"]["p"],
        "سکه امامی": data["sekke"]["p"],
        "نیم‌سکه": data["nim"]["p"],
        "ربع‌سکه": data["rob"]["p"]
    }

    return prices

# متن قالب پیام
def format_prices(prices):
    return f"""
📊 قیمت‌های لحظه‌ای بازار:

💵 دلار: {prices['دلار']} تومان
💶 یورو: {prices['یورو']} تومان
🇹🇷 لیر: {prices['لیر']} تومان

₿ بیت‌کوین: {prices['بیت‌کوین']} تومان
Ξ اتریوم: {prices['اتریوم']} تومان

🥇 سکه امامی: {prices['سکه امامی']} تومان
🌓 نیم‌سکه: {prices['نیم‌سکه']} تومان
🌗 ربع‌سکه: {prices['ربع‌سکه']} تومان

📢 به‌روزرسانی هر 1 دقیقه در {CHANNEL_USERNAME}
    """

# ارسال به کانال
def send_to_channel():
    try:
        prices = get_prices()
        text = format_prices(prices)
        bot.send_message(chat_id=CHANNEL_USERNAME, text=text)
    except Exception as e:
        print("خطا در دریافت یا ارسال:", e)

# بررسی عضویت در کانال
def is_member(user_id):
    try:
        member = bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

# دستور /start برای خوش‌آمدگویی
def start(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if is_member(user_id):
        update.message.reply_text("✅ خوش آمدید! شما عضو کانال هستید.")
    else:
        update.message.reply_text(f"❌ لطفاً ابتدا در کانال عضو شوید:\n{CHANNEL_USERNAME}")

# اجرای برنامه
updater = Updater(token=TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(CommandHandler("start", start))

# زمان‌بندی ارسال قیمت‌ها
scheduler = BackgroundScheduler()
scheduler.add_job(send_to_channel, 'interval', minutes=1)
scheduler.start()

print("🤖 ربات در حال اجراست...")
updater.start_polling()
updater.idle()
