import os
import openai
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import speech_recognition as sr
from pydub import AudioSegment
from gtts import gTTS

openai.api_key = os.getenv("OPENAI_API_KEY")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

SYSTEM_PROMPT = """
You are an English speaking tutor.
Speak with the user in English.
After each message, correct mistakes.
Explain errors briefly in Russian:
- where the mistake was
- type of mistake
- correct version
If pronunciation issues are detected, mention them in Russian.
Be friendly and concise.
"""

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.voice:
        file = await update.message.voice.get_file()
        await file.download_to_drive("voice.ogg")

        audio = AudioSegment.from_ogg("voice.ogg")
        audio.export("voice.wav", format="wav")

        r = sr.Recognizer()
        with sr.AudioFile("voice.wav") as source:
            audio_data = r.record(source)
            text = r.recognize_google(audio_data)
    else:
        text = update.message.text

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]
    )

    reply = response.choices[0].message.content
    await update.message.reply_text(reply)

    tts = gTTS(reply, lang="en")
    tts.save("reply.mp3")
    await update.message.reply_voice("reply.mp3")

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT | filters.VOICE, handle_message))
app.run_polling()
