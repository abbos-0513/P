import logging
import asyncio
import threading
import pytz
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask

# --- SOZLAMALAR ---
TOKEN = "8310992834:AAFIhrXHPCjiuvGOHI8XjiWom7k07mlUSxo" # Bot Token
ADMIN_ID = 8250478755 # Sizning ID
CHANNEL_USERNAME = "@abdurazoqov606" # Kanal useri
CREATOR_USERNAME = "@abdurozoqov_edits" # Asoschi

# GitHub Sayt Manzili (Oxiri / bilan tugasin)
GITHUB_SITE_URL = "https://pubgmobile-uc.github.io/MOD./"

# --- STATISTIKA UCHUN ---
# Bot ishga tushgandan beri start bosganlar ro'yxati
unique_users = set()

# --- FLASK (Bot o'chmasligi uchun) ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot 24/7 ishlamoqda!"

def run_flask():
    app.run(host="0.0.0.0", port=5000)

# --- BOT KODI ---
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Obunani tekshirish funksiyasi
async def check_sub(user_id):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ['creator', 'administrator', 'member']
    except:
        return False

# Link berish funksiyasi
async def give_link(message: types.Message):
    # GitHub linkiga User ID ni ulab beramiz
    link = f"{GITHUB_SITE_URL}?user_id={message.chat.id}"
    
    await message.answer(
        f"✅ <b>Siz muvaffaqiyatli a'zo bo'lgansiz!</b>\n\n"
        f"👨‍💻 <b>Asoschi:</b> {CREATOR_USERNAME}\n\n"
        f"👇 <b>Maxsus havolangiz (Nusxalab oling):</b>\n\n"
        f"<code>{link}</code>\n\n"
        f"👆 <i>Link ustiga bir marta bossangiz, nusxalanadi!</i>",
        parse_mode="HTML"
    )

# 1. START BOSILGANDA
@dp.message(F.text == "/start")
async def start_cmd(msg: types.Message):
    user_id = msg.from_user.id
    unique_users.add(user_id) # Statistikaga qo'shish
    
    if await check_sub(user_id):
        await give_link(msg)
    else:
        await ask_subscription(msg)

# 2. ODAM BIRON NIMA YOZSA (TEXT)
@dp.message(F.text)
async def text_handler(msg: types.Message):
    user_id = msg.from_user.id
    unique_users.add(user_id)
    
    # Har qanday gap yozganda ham obunani tekshiramiz
    if await check_sub(user_id):
        # Agar a'zo bo'lsa, yana linkni eslatamiz
        await give_link(msg)
    else:
        # Agar kanaldan chiqib ketgan bo'lsa
        await msg.answer("❌ <b>Siz kanalimizdan chiqib ketibsiz!</b>\nBotdan foydalanish uchun qayta a'zo bo'ling.", parse_mode="HTML")
        await ask_subscription(msg)

# Obuna so'rash funksiyasi
async def ask_subscription(message: types.Message):
    await message.answer(
        f"⚠️ <b>Botdan foydalanish uchun kanalga a'zo bo'ling!</b>\n\n"
        f"Kanalimiz: {CHANNEL_USERNAME}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Kanalga a'zo bo'lish", url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}")],
            [InlineKeyboardButton(text="✅ Tekshirish", callback_data="check")]
        ]),
        parse_mode="HTML"
    )

# "Tekshirish" tugmasi
@dp.callback_query(F.data == "check")
async def check_btn(call: types.CallbackQuery):
    if await check_sub(call.from_user.id):
        await call.message.delete()
        await give_link(call.message)
    else:
        await call.answer("❌ Hali kanalga a'zo bo'lmadingiz!", show_alert=True)

# --- KUNLIK STATISTIKA (Ertalab 08:00 da) ---
async def daily_stats_job():
    while True:
        try:
            # Toshkent vaqtini olamiz
            tz = pytz.timezone('Asia/Tashkent')
            now = datetime.now(tz)
            
            # Agar soat 08:00 bo'lsa
            if now.hour == 8 and now.minute == 0:
                count = len(unique_users)
                msg = (
                    f"📊 <b>KUNLIK HISOBOT (Toshkent vaqti)</b>\n\n"
                    f"📅 Sana: {now.strftime('%d.%m.%Y')}\n"
                    f"👥 Jami start bosganlar (restartdan beri): <b>{count}</b> ta odam."
                )
                try:
                    await bot.send_message(ADMIN_ID, msg, parse_mode="HTML")
                except:
                    pass
                
                # Qayta-qayta yubormaslik uchun 65 sekund kutamiz
                await asyncio.sleep(65)
            
            # Har 40 sekundda vaqtni tekshiramiz
            await asyncio.sleep(40)
        except Exception as e:
            print(f"Statistika xatosi: {e}")
            await asyncio.sleep(60)

# Asosiy ishga tushirish
async def main():
    # 1. Flask server
    threading.Thread(target=run_flask).start()
    
    # 2. Kunlik statistika
    asyncio.create_task(daily_stats_job())
    
    # 3. Botni tozalab ishga tushirish
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())