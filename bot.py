import os
import tempfile
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from PIL import Image

# ⚠️ Bu yerga BotFather bergan tokenni qo‘yasan
TOKEN="8570172685:AAGEMMS63_r0JNHo7lJLli4fflyjvRT8YKk"

user_images = {}

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📄 PDF yaratish", callback_data="make_pdf")],
        [InlineKeyboardButton("🧹 Tozalash", callback_data="clear")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Salom! 👋\nRasm yuboring va PDF yarating:",
        reply_markup=reply_markup
    )

# rasm qabul qilish
async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    photo = update.message.photo[-1]
    file = await photo.get_file()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        await file.download_to_drive(tmp.name)
        tmp_path = tmp.name

    user_images.setdefault(user_id, []).append(tmp_path)

    await update.message.reply_text(
        f"Rasm qabul qilindi ✅\nJami: {len(user_images[user_id])} ta"
    )

# PDF yaratish
async def generate_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    image_paths = user_images.get(user_id, [])

    if not image_paths:
        await update.message.reply_text("❌ Hech qanday rasm yo‘q.")
        return

    pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name

    images = []
    for img_path in image_paths:
        img = Image.open(img_path).convert("RGB")
        images.append(img)

    images[0].save(pdf_path, save_all=True, append_images=images[1:])

    with open(pdf_path, "rb") as f:
        await update.message.reply_document(
            document=f,
            filename="rasmlar.pdf"
        )

    # tozalash
    for path in image_paths:
        os.unlink(path)

    user_images[user_id] = []

# rasmlarni tozalash
async def clear_images(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id in user_images:
        for path in user_images[user_id]:
            os.unlink(path)
        del user_images[user_id]

    await update.message.reply_text("🧹 Barcha rasmlar o‘chirildi.")
async def button_handler(update, context):
    query = update.callback_query
    await query.answer()

    if query.data == "make_pdf":
        await query.message.reply_text("⏳ PDF tayyorlanmoqda...")
        await generate_pdf(update, context)

    elif query.data == "clear":
        await clear_images(update, context)
# botni ishga tushirish
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("generate", generate_pdf))
    app.add_handler(CommandHandler("clear", clear_images))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))

    print("Bot ishladi 🚀")
    app.run_polling()

if __name__ == "__main__":
    main()