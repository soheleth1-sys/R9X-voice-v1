import os
import asyncio
import tempfile
import subprocess
import edge_tts

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN পাওয়া যায়নি!")

FEMALE_VOICE = "bn-BD-NabanitaNeural"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 আসসালামু আলাইকুম!\n\n"
        "💬 আমাকে Text Message পাঠাও।\n"
        "🎤 আমি সেটি মেয়ের Voice-এ পাঠাব।"
    )


async def text_to_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_text = update.message.text

    try:
        await update.message.reply_text(
            "🔊 Voice তৈরি করছি..."
        )

        with tempfile.TemporaryDirectory() as folder:

            mp3_file = os.path.join(folder, "reply.mp3")
            ogg_file = os.path.join(folder, "reply.ogg")

            communicate = edge_tts.Communicate(
                text=user_text,
                voice=FEMALE_VOICE
            )

            await communicate.save(mp3_file)

            await asyncio.to_thread(
                subprocess.run,
                [
                    "ffmpeg",
                    "-y",
                    "-i", mp3_file,
                    "-c:a", "libopus",
                    "-b:a", "64k",
                    ogg_file
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

            with open(ogg_file, "rb") as voice:
                await update.message.reply_voice(
                    voice=voice
                )

    except Exception as e:
        print("ERROR:", repr(e))
        await update.message.reply_text(
            "❌ Voice তৈরি করতে সমস্যা হয়েছে।"
        )


app = Application.builder().token(TELEGRAM_TOKEN).build()

app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        text_to_voice
    )
)

print("🤖 Bengali Female Voice Bot চালু হয়েছে!")

app.run_polling()