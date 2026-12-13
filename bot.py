import os
import asyncio
import json
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = "8953628254:AAH9zGRo0sE-23hgeDyS4YJyHb08_dM6B1s"
REFERRAL_LINK = "https://t.me/FAABOT?start=6417470697"
ADMIN_ID = 7279631954

FILE = "verified.json"
if os.path.exists(FILE):
    with open(FILE, "r") as f:
        verified_users = set(json.load(f))
else:
    verified_users = set()

def save_users():
    with open(FILE, "w") as f:
        json.dump(list(verified_users), f)

waiting_for_forward = set()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id == ADMIN_ID:
        await show_admin(update, context)
        return

    if user_id in verified_users:
        await show_services(update, context)
        return

    keyboard = [
        [InlineKeyboardButton("تابع بوت طلباتي من رابطي 🎁", url=REFERRAL_LINK)],
        [InlineKeyboardButton("✅ تحقق", callback_data="check")]
    ]
    await update.message.reply_text(
        "اهلا بيك في بوت STICKERS HUB 🎬\n\n"
        "📬| لطفاً عليك الاشتراك في قنوات البوت أولاً ثم اضغط علي زر التحقق ✅",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        f"👑 لوحة تحكم المطور\n\n"
        f"📊 عدد المستخدمين المشتركين: {len(verified_users)}\n"
        f"👥 المستخدمين: {list(verified_users) if verified_users else 'لسه مفيش حد'}\n\n"
        f"⚙️ الاعدادات:\n"
        f"رابط الاحالة: {REFERRAL_LINK}\n\n"
        f"ابعت /start في اي وقت عشان تشوف اللوحة دي"
    )
    keyboard = [
        [InlineKeyboardButton("📊 الاحصائيات", callback_data="admin_stats")],
        [InlineKeyboardButton("🎬 جرب البوت كمستخدم", callback_data="admin_try")]
    ]
    if update.message:
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.callback_query.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def admin_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "admin_stats":
        await query.edit_message_text(
            f"📊 الاحصائيات\n\n"
            f"عدد المشتركين: {len(verified_users)}\n"
            f"كل اللي دخلوا واتأكدوا متسجلين في ملف verified.json\n"
            f"حتى لو قفلت البوت وفتحته تاني مش هيتمسحوا"
        )
    elif query.data == "admin_try":
        await show_services(update, context)

async def check_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("تمام، ابعت الـ Forward دلوقتي")
    user_id = query.from_user.id
    waiting_for_forward.add(user_id)
    await query.edit_message_text(
        "قم بتحويل الرسالة هنا مرة أخرى 📩\n\n"
        "مثال:\n"
        "« قمت بالانضمام عبر رابط الدعوة وحصل صديقك على 1000 نقطة »"
    )

async def handle_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    msg = update.message
    if not msg:
        return
    text = msg.text or msg.caption or ""

    if user_id in waiting_for_forward:
        is_forward = msg.forward_origin is not None or msg.forward_from is not None or msg.forward_from_chat is not None
        text_ok = "قمت بالانضمام عبر رابط الدعوة" in text and "حصل صديقك" in text and "1000" in text

        if is_forward and text_ok:
            verified_users.add(user_id)
            save_users()
            waiting_for_forward.discard(user_id)
            confirm_msg = await msg.reply_text("تم تأكيد الاشتراك بالبوت ✅")
            await asyncio.sleep(5)
            try:
                await confirm_msg.delete()
            except:
                pass
            await show_services(update, context)
            return
        else:
            if not is_forward:
                await msg.reply_text("لازم تعمل Forward للرسالة، مش تكتبها بايدك ❌")
            else:
                await msg.reply_text("الرسالة دي مش صح ❌")
            return

    if user_id in verified_users or user_id == ADMIN_ID:
        await download_video(update, context)
    else:
        await msg.reply_text("ابعت /start الاول")

async def show_services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "ابعت لينك اي فيديو وانزله لك من غير علامة مائية 🎬\n\nالمطور: @JOVEX2"
    if update.message:
        await update.message.reply_text(text)
    else:
        await update.callback_query.message.reply_text(text)

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "http" not in url:
        return
    loading_msg = await update.message.reply_text("جاري التحميل... ⏳")
    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'outtmpl': 'video_%(id)s.%(ext)s',
        'noplaylist': True,
        'quiet': True,
        'user_agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/110.0.0.0 Mobile Safari/537.36',
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        await update.message.reply_video(video=open(filename, 'rb'), caption="تم ✅")
        os.remove(filename)
        try:
            await loading_msg.delete()
        except:
            pass
    except Exception as e:
        print(f"خطأ في التحميل: {e}")
        await update.message.reply_text("مش عارف انزل اللينك ده ❌\nجرب لينك تيك توك او يوتيوب")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(check_button, pattern="^check$"))
app.add_handler(CallbackQueryHandler(admin_buttons, pattern="^admin_"))
app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_all))
print("تم تشغيل البوت ✅")
app.run_polling()
