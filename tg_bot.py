from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from promochecker import process_sheet
import asyncio

BOT_TOKEN = "8262602563:AAGPrEIazUxioPhFWuoOC5yACB1CQz00Gn8"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Надішли /check_links, щоб запустити перевірку.")

async def check_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Починаю перевірку посилань...")
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, process_sheet, "1UlXd0uvTPQMocNYGOv5iCSXomymJFq6Yu-j2oBYyRGI", "Check_link")
    await update.message.reply_text("✅ Перевірка завершена!")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check_links", check_links))
    print("✅ Bot is running and connected to Telegram! Send /start in your bot chat.")
    app.run_polling()

if __name__ == "__main__":
    main()