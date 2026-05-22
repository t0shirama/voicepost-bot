import logging
import os
import asyncio
import tempfile
from pathlib import Path

from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes
from dotenv import load_dotenv

from transcriber import transcribe_audio
from formatter import format_as_post

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я превращаю голосовые сообщения в посты.\n\n"
        "Просто отправь голосовое — я транскрибирую, уберу воду и оформлю как пост, "
        "сохраняя твой стиль.\n\n"
        "🎙️ Жду голосовое!"
    )


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    processing_msg = await message.reply_text("🎙️ Получил голосовое, обрабатываю...")

    try:
        # Download voice file
        voice = message.voice or message.audio
        file = await context.bot.get_file(voice.file_id)

        with tempfile.TemporaryDirectory() as tmpdir:
            ogg_path = Path(tmpdir) / "voice.ogg"
            mp3_path = Path(tmpdir) / "voice.mp3"

            await file.download_to_drive(str(ogg_path))

            # Convert ogg to mp3 for Whisper
            os.system(f"ffmpeg -i {ogg_path} -q:a 0 {mp3_path} -y -loglevel quiet")
            audio_file = mp3_path if mp3_path.exists() else ogg_path

            await processing_msg.edit_text("📝 Транскрибирую речь...")
            transcript = transcribe_audio(str(audio_file))

            if not transcript or len(transcript.strip()) < 10:
                await processing_msg.edit_text("❌ Не удалось распознать речь. Попробуй ещё раз.")
                return

            await processing_msg.edit_text("✍️ Форматирую пост...")
            post = format_as_post(transcript)

            await processing_msg.delete()
            await message.reply_text(post, parse_mode="HTML")

    except Exception as e:
        logger.error(f"Error processing voice: {e}", exc_info=True)
        await processing_msg.edit_text(
            f"❌ Что-то пошло не так. Попробуй ещё раз.\n\n<code>{str(e)[:200]}</code>",
            parse_mode="HTML"
        )


async def raw_transcript(update: Update, context: ContextTypes.DEFAULT_TYPE):
    transcript = context.user_data.get("last_transcript")
    if not transcript:
        await update.message.reply_text("Нет сохранённой транскрипции. Отправь голосовое сначала.")
        return
    await update.message.reply_text(
        post,
    )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Also support text input for testing"""
    text = update.message.text
    if len(text) < 20:
        await update.message.reply_text("Слишком короткий текст. Попробуй подлиннее или отправь голосовое.")
        return

    processing_msg = await update.message.reply_text("✍️ Форматирую пост...")
    try:
        post = format_as_post(text)
        await processing_msg.delete()
        await update.message.reply_text(post, parse_mode="HTML")
    except Exception as e:
        await processing_msg.edit_text(f"❌ Ошибка: {str(e)[:200]}")


def main():
    if not BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN not set in .env")

    # Python 3.14 may not create a default event loop automatically.
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("raw", raw_transcript))
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Bot started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
