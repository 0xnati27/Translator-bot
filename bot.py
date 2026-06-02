import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)
from deep_translator import GoogleTranslator

# --- Config ---
BOT_TOKEN = "8874777154:AAHZwXQmNaZGTCv9vuYKC-1y6f0SGBG9JPE"

# Supported languages (label -> language code)
LANGUAGES = {
    "🇬🇧 English":    "en",
    "🇪🇸 Spanish":    "es",
    "🇫🇷 French":     "fr",
    "🇩🇪 German":     "de",
    "🇮🇹 Italian":    "it",
    "🇵🇹 Portuguese": "pt",
    "🇷🇺 Russian":    "ru",
    "🇨🇳 Chinese":    "zh-CN",
    "🇯🇵 Japanese":   "ja",
    "🇰🇷 Korean":     "ko",
    "🇸🇦 Arabic":     "ar",
    "🇹🇷 Turkish":    "tr",
    "🇮🇳 Hindi":      "hi",
}

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# --- Helpers ---

def language_keyboard():
    """Build an inline keyboard for language selection."""
    buttons = [
        InlineKeyboardButton(label, callback_data=code)
        for label, code in LANGUAGES.items()
    ]
    # Arrange in 2 columns
    rows = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(rows)


# --- Handlers ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 *Welcome to TranslatorBot!*\n\n"
        "Here's how to use me:\n"
        "1️⃣ Use /translate to pick a target language\n"
        "2️⃣ Send me any text and I'll translate it\n\n"
        "Or just send text — I'll auto-detect the source language.\n\n"
        "Commands:\n"
        "/translate — choose target language\n"
        "/lang — show current target language\n"
        "/help — show this message",
        parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


async def translate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 *Choose your target language:*",
        reply_markup=language_keyboard(),
        parse_mode="Markdown"
    )


async def language_selected(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    lang_code = query.data
    lang_name = next((k for k, v in LANGUAGES.items() if v == lang_code), lang_code)

    context.user_data["target_lang"] = lang_code
    await query.edit_message_text(
        f"✅ Target language set to *{lang_name}*\n\nNow send me any text to translate!",
        parse_mode="Markdown"
    )


async def lang_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang_code = context.user_data.get("target_lang", "en")
    lang_name = next((k for k, v in LANGUAGES.items() if v == lang_code), lang_code)
    await update.message.reply_text(f"🌐 Current target language: *{lang_name}*", parse_mode="Markdown")


async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    target = context.user_data.get("target_lang", "en")
    lang_name = next((k for k, v in LANGUAGES.items() if v == target), target)

    try:
        translated = GoogleTranslator(source="auto", target=target).translate(text)
        await update.message.reply_text(
            f"🔤 *Translation → {lang_name}*\n\n{translated}",
            parse_mode="Markdown"
        )
    except Exception as e:
        logging.error(f"Translation error: {e}")
        await update.message.reply_text("❌ Translation failed. Please try again.")


# --- Main ---

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("translate", translate_command))
    app.add_handler(CommandHandler("lang", lang_status))
    app.add_handler(CallbackQueryHandler(language_selected))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message))

    print("🤖 Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
